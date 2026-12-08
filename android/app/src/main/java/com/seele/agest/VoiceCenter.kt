package com.seele.agest

import android.content.Context
import android.media.AudioAttributes
import android.media.SoundPool
import org.json.JSONArray

/**
 * 语音规则引擎：Event -> 台词池（JSON），带冷却、轮换索引、短音效兜底。
 * 只负责“播什么”；是否允许发声（勿扰/录音/语音剧场/聆听中）由 MainActivity 判定。
 */
object VoiceCenter {
    private const val TAG = "SeeleVoice"
    private const val ASSET = "voice/rules.json"
    private const val SP = "voice_rules"
    private const val DUP_WINDOW_MS = 5_000L

    private data class Rule(
        val id: String,
        val match: List<String>,
        val lines: List<String>,
        val cooldownMin: Int,
        val beep: Boolean,
        val mode: String,
        val gesture: String?,
        val vibrate: Boolean
    )

    data class Action(
        val ruleId: String,
        val line: String?,
        val mode: String,
        val gesture: String?,
        val vibrate: Boolean,
        val beep: Boolean
    )

    private var rules: List<Rule>? = null
    private var normalized: List<Pair<Rule, List<String>>>? = null

    /** 终端静音/勿扰：只点亮 UI，不出声。 */
    @Volatile
    var dnd: Boolean = false

    /** 语音剧场播放中：普通通知只入队/点亮，不打断。 */
    @Volatile
    var theaterActive: Boolean = false
    private var lastEventKey: String = ""
    private var lastEventAt: Long = 0L
    private var pool: SoundPool? = null
    private val soundIds = HashMap<String, Int>()

    private fun prefs(ctx: Context) = ctx.getSharedPreferences(SP, Context.MODE_PRIVATE)

    fun ensureLoaded(ctx: Context) {
        if (rules != null) return
        val text = runCatching {
            ctx.assets.open(ASSET).bufferedReader().use { it.readText() }
        }.getOrNull() ?: return
        val arr = runCatching { JSONArray(text) }.getOrNull() ?: return
        val out = ArrayList<Rule>()
        for (i in 0 until arr.length()) {
            val o = arr.optJSONObject(i) ?: continue
            val id = o.optString("id", "")
            val m = o.optJSONArray("match")
            val lines = o.optJSONArray("lines")
            if (id.isBlank() || m == null || lines == null) continue
            out.add(
                Rule(
                    id = id,
                    match = (0 until m.length()).map { m.optString(it).lowercase() }.filter { it.isNotBlank() },
                    lines = (0 until lines.length()).map { lines.optString(it) }.filter { it.isNotBlank() },
                    cooldownMin = o.optInt("cooldown_min", 0),
                    beep = o.optBoolean("beep", false),
                    mode = o.optString("mode", "speak"),
                    gesture = if (o.has("gesture")) o.optString("gesture") else null,
                    vibrate = o.optBoolean("vibrate", false)
                )
            )
        }
        rules = out
        SoakLog.log("voice", "rules loaded n=" + out.size)
        normalized = out.map { r -> r to r.match }
    }

    /** 5 秒内同 event+同 message 视为重复，直接丢弃。 */
    fun isDuplicate(event: String, message: String): Boolean {
        val key = event + "|" + message.take(48)
        val now = System.currentTimeMillis()
        if (key == lastEventKey && now - lastEventAt < DUP_WINDOW_MS) return true
        lastEventKey = key
        lastEventAt = now
        return false
    }

    /** 匹配规则并取一句（轮换 + 冷却）；命中即记账。 */
    fun take(ctx: Context, event: String, message: String): String? =
        takeAction(ctx, event, message)?.line

    /** 匹配规则，返回完整动作（含模式/手势/震动），供通知/动作层使用。 */
    fun takeAction(ctx: Context, event: String, message: String): Action? {
        ensureLoaded(ctx)
        val list = rules ?: return null
        SoakLog.log("voice", "take ev=" + event.take(20) + " msg=" + message.take(12))
        val hay = (event + " " + message).lowercase()
        var matched: Rule? = null
        for (r in list) {
            if (r.match.any { hay.contains(it) }) {
                matched = r
                break
            }
        }
        val rule = matched ?: return null
        val sp = prefs(ctx)
        val now = System.currentTimeMillis()
        if (rule.cooldownMin > 0) {
            val last = sp.getLong("at_" + rule.id, 0L)
            if (now - last < rule.cooldownMin * 60_000L) return null
        }
        sp.edit().putLong("at_" + rule.id, now).apply()
        if (rule.mode == "silent" || rule.lines.isEmpty()) {
            SoakLog.log("voice", "rule=" + rule.id + " mode=" + rule.mode)
            return Action(rule.id, null, rule.mode, rule.gesture, rule.vibrate, rule.beep)
        }
        val idx = sp.getInt("idx_" + rule.id, 0)
        val line = rule.lines[idx % rule.lines.size]
        val text = if (line.contains("%s")) line.replace("%s", message) else line
        sp.edit().putInt("idx_" + rule.id, (idx + 1) % rule.lines.size).apply()
        SoakLog.log("voice", "rule=" + rule.id + " line=" + text.take(24) + " mode=" + rule.mode)
        return Action(rule.id, text.ifBlank { null }, rule.mode, rule.gesture, rule.vibrate, rule.beep)
    }
    /** 短音效：高频提示用 SoundPool，长语音仍走 MediaPlayer（StandbyVoiceBank）。 */
    fun beep(ctx: Context, kind: String) {
        val p = pool ?: SoundPool.Builder()
            .setMaxStreams(4)
            .setAudioAttributes(
                AudioAttributes.Builder()
                    .setUsage(AudioAttributes.USAGE_NOTIFICATION_EVENT)
                    .setContentType(AudioAttributes.CONTENT_TYPE_SONIFICATION)
                    .build()
            )
            .build()
            .also { pool = it }
        if (!soundIds.containsKey(kind)) {
            val res = when (kind) {
                "ok" -> R.raw.beep_ok
                "warn" -> R.raw.beep_warn
                else -> R.raw.beep_ding
            }
            soundIds[kind] = runCatching { p.load(ctx, res, 1) }.getOrDefault(0)
        }
        val id = soundIds[kind] ?: 0
        if (id != 0) runCatching { p.play(id, 0.7f, 0.7f, 1, 0, 1f) }
    }

    fun release() {
        runCatching { pool?.release() }
        pool = null
        soundIds.clear()
    }
}
