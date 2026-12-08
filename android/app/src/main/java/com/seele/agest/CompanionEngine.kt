package com.seele.agest

import android.content.Context
import java.text.SimpleDateFormat
import java.util.Date
import java.util.Locale
import kotlin.math.min

/**
 * 主动陪伴：用现有语音包，按时间/场景主动说一句，不新增菜单卡片。
 *
 * - 夜间（22:00–06:00）只播助眠类台词，间隔 75 分钟、每日最多 2 次；
 * - 白天按本地时段权重在「安静/低落/忙碌/俏皮」四池中选一池，再抽一句；
 * - 本地统计：用户在某池台词后 120 秒内主动互动，则该池 `learn_` 计数 +1（上限 20），
 *   权重 = 时段基础权重 × (1 + 0.12 × 计数)，让常被回应的语气逐渐多说一点。
 */
object CompanionEngine {
    private const val PREFS = "companion"
    private const val KEY_LAST = "last_ms"
    private const val KEY_DAY = "day"
    private const val KEY_COUNT = "count"
    private const val KEY_GREET_DAY = "greet_day"
    private const val KEY_LAST_POOL = "last_pool"
    private const val KEY_LAST_SPOKEN = "last_spoken"
    private const val NIGHT_GAP_MS = 75 * 60 * 1000L
    private const val DAY_GAP_MS = 35 * 60 * 1000L
    private const val ENGAGE_WINDOW_MS = 120 * 1000L

    private const val POOL_NIGHT = "night"
    private const val POOL_QUIET = "quiet"
    private const val POOL_LOW = "low"
    private const val POOL_BUSY = "busy"
    private const val POOL_PLAYFUL = "playful"
    private val POOLS = listOf(POOL_QUIET, POOL_LOW, POOL_BUSY, POOL_PLAYFUL)

    private val NIGHT_RX = Regex("睡|晚安|夜|困|休息|安静|梦|被窝|早点|星星|月亮")
    private val LOW_RX = Regex("累|难过|撑|压力|烦|哭|委屈|不顺|不想|叹气|心累|难受")
    private val BUSY_RX = Regex("忙|等你|不打扰|专注|工作|加油|进度|休息一下|去忙")
    private val PLAYFUL_RX = Regex("数绵羊|猜|比一比|冷笑话|唱歌|发呆|忘|表情|不理我|题|玩")

    private var lastPool: String? = null

    /** 用户主动互动（点击唤醒 / 开始说话）时调用，用于学习“哪种语气更有回应”。 */
    fun noteInteraction(context: Context) {
        val sp = context.getSharedPreferences(PREFS, Context.MODE_PRIVATE)
        val last = sp.getString(KEY_LAST_POOL, null) ?: return
        val spokenAt = sp.getLong(KEY_LAST_SPOKEN, 0L)
        if (System.currentTimeMillis() - spokenAt > ENGAGE_WINDOW_MS) return
        val key = "learn_$last"
        val score = sp.getInt(key, 0)
        val now = System.currentTimeMillis()
        sp.edit()
            .putInt(key, if (score >= 20) score else score + 1)
            .putLong("${key}_last", now)
            .apply()
        if (score < 20) SoakLog.log("companion", "learn pool=$last score=${score + 1}")
    }

    /** 连续 3 天不增长，就每 3 天空闲回落 1 点；升级后首次运行不会突然掉分。 */
    private fun decayLearned(context: Context) {
        val sp = context.getSharedPreferences(PREFS, Context.MODE_PRIVATE)
        val now = System.currentTimeMillis()
        val day = 24 * 60 * 60 * 1000L
        val pools = POOLS + POOL_NIGHT
        for (pool in pools.distinct()) {
            val key = "learn_$pool"
            val score = sp.getInt(key, 0)
            if (score <= 0) continue
            val last = sp.getLong("${key}_last", 0L)
            if (last == 0L) {
                sp.edit().putLong("${key}_last", now).apply()
                continue
            }
            val quietDays = (now - last) / day
            val steps = (quietDays / 3).toInt()
            if (steps <= 0) continue
            // 每日最多掉 1 点：同一天内同一池只扣一次，剩余积压次日继续。
            val today = dayKey()
            val lastDecayDay = sp.getString("decay_day_$pool", "")
            if (lastDecayDay == today) {
                SoakLog.log("companion", "decay skip pool=$pool daily cap quietDays=$quietDays")
                continue
            }
            val next = (score - 1).coerceAtLeast(0)
            sp.edit()
                .putInt(key, next)
                .putLong("${key}_last", last + 3 * day)
                .putString("decay_day_$pool", today)
                .apply()
            SoakLog.log("companion", "decay pool=$pool score=$score -> $next quietDays=$quietDays applied=1 backlog=${steps - 1}")
        }
    }

    fun onForeground(context: Context, character: String, onMood: (String) -> Unit): Boolean {
        decayLearned(context)
        if (!Prefs(context).standbyVoice) return false
        val hour = hour()
        val sp = context.getSharedPreferences(PREFS, Context.MODE_PRIVATE)
        val day = dayKey()
        if (sp.getString(KEY_GREET_DAY, "") == day) return false
        val count = if (sp.getString(KEY_DAY, "") == day) sp.getInt(KEY_COUNT, 0) else 0
        if (count >= 4) return false
        val ok = speak(
            context, character, onMood, categoryFor(hour),
            if (isNight(hour)) "foreground-night" else "foreground",
            count, isNight(hour)
        )
        if (ok) sp.edit().putString(KEY_GREET_DAY, day).apply()
        return ok
    }
    fun maybeIdle(context: Context, character: String, onMood: (String) -> Unit): Boolean {
        if (!Prefs(context).standbyVoice) return false
        decayLearned(context)
        val hour = hour()
        val night = isNight(hour)
        val sp = context.getSharedPreferences(PREFS, Context.MODE_PRIVATE)
        val now = System.currentTimeMillis()
        val low = sp.getInt("learn_low", 0)
        val gap = (if (night) NIGHT_GAP_MS else DAY_GAP_MS) + (min(low, 20) / 5) * 15 * 60 * 1000L
        val day = dayKey()
        val count = if (sp.getString(KEY_DAY, "") == day) sp.getInt(KEY_COUNT, 0) else 0
        val cap = ((if (night) 2 else 4) - (if (low >= 5) 1 else 0) - (if (low >= 10) 1 else 0)).coerceAtLeast(1)
        SoakLog.log("companion", "idle gate night=$night low=$low gapMin=${gap / 60000} cap=$cap")
        if (now - sp.getLong(KEY_LAST, 0L) < gap) return false
        if (count >= cap) return false
        return speak(context, character, onMood, categoryFor(hour), if (night) "idle-night" else "idle", count, night)
    }

    private fun speak(
        context: Context,
        character: String,
        onMood: (String) -> Unit,
        category: String,
        reason: String,
        count: Int,
        night: Boolean = false
    ): Boolean {
        val categories = when {
            night -> setOf("evening", "idle")
            category == "day" -> setOf("day", "idle")
            else -> setOf(category, "idle")
        }
        val pool = if (night) POOL_NIGHT else pickPool(context)
        val filter: (StandbyVoiceBank.Line) -> Boolean = { line ->
            if (night) NIGHT_RX.containsMatchIn(line.text) else poolOf(line.text) == pool
        }
        var played = StandbyVoiceBank.playCategory(context, character, categories, onMood, filter)
        if (!played && !night) {
            played = StandbyVoiceBank.playCategory(context, character, categories, onMood, null)
        }
        if (!played) return false
        val sp = context.getSharedPreferences(PREFS, Context.MODE_PRIVATE)
        val day = dayKey()
        val newCount = count + 1
        val now = System.currentTimeMillis()
        sp.edit()
            .putLong(KEY_LAST, now)
            .putString(KEY_DAY, day)
            .putInt(KEY_COUNT, newCount)
            .putString(KEY_LAST_POOL, if (night) POOL_NIGHT else pool)
            .putLong(KEY_LAST_SPOKEN, now)
            .apply()
        SoakLog.log("companion", "spoken reason=$reason category=$category pool=$pool count=$newCount")
        return true
    }

    /** 时段基础权重 × 本地学习系数；夜间不参与。 */
    private fun pickPool(context: Context): String {
        val h = hour()
        val base = mutableMapOf(
            POOL_QUIET to 2.0,
            POOL_LOW to 1.0,
            POOL_BUSY to 1.0,
            POOL_PLAYFUL to 1.0
        )
        if (h in 9..18) base[POOL_BUSY] = 3.0
        if (h in 19..23) base[POOL_QUIET] = 3.0
        if (h in 11..17) base[POOL_PLAYFUL] = 1.5
        val sp = context.getSharedPreferences(PREFS, Context.MODE_PRIVATE)
        if (sp.getInt("learn_low", 0) >= 5) base[POOL_PLAYFUL] = (base[POOL_PLAYFUL] ?: 1.0) * 0.5
        val weighted = base.mapValues { (pool, w) ->
            val learned = sp.getInt("learn_$pool", 0)
            w * (1.0 + 0.12 * min(learned, 20))
        }
        val total = weighted.values.sum()
        var r = Math.random() * total
        var chosen = POOL_QUIET
        for ((pool, w) in weighted) {
            r -= w
            if (r <= 0) { chosen = pool; break }
        }
        if (chosen == lastPool && POOLS.size > 1) {
            val next = POOLS[(POOLS.indexOf(chosen) + 1) % POOLS.size]
            SoakLog.log("companion", "pool repeat avoided $chosen -> $next")
            lastPool = next
            return next
        }
        lastPool = chosen
        SoakLog.log("companion", "pool picked $chosen weights=$weighted")
        return chosen
    }

    private fun poolOf(text: String): String = when {
        NIGHT_RX.containsMatchIn(text) -> POOL_NIGHT
        LOW_RX.containsMatchIn(text) -> POOL_LOW
        BUSY_RX.containsMatchIn(text) -> POOL_BUSY
        PLAYFUL_RX.containsMatchIn(text) -> POOL_PLAYFUL
        else -> POOL_QUIET
    }

    private fun isNight(hour: Int): Boolean = hour >= 22 || hour <= 5

    private fun categoryFor(hour: Int): String = when (hour) {
        in 5..10 -> "morning"
        in 11..17 -> "day"
        in 18..23 -> "evening"
        else -> "idle"
    }

    private fun hour(): Int = SimpleDateFormat("H", Locale.US).format(Date()).toIntOrNull() ?: 12

    private fun dayKey(): String = SimpleDateFormat("yyyyMMdd", Locale.US).format(Date())
}
