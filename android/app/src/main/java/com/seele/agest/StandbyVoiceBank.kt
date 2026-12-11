package com.seele.agest

import android.content.Context
import android.content.SharedPreferences
import android.media.MediaPlayer
import android.util.Log
import org.json.JSONObject
import kotlin.random.Random

/**
 * 离线角色语音包：只播放 assets/voice/<character>/ 里的预生成片段，不调用任何 TTS。
 *
 * manifest 结构见 docs/希儿Agest_实体原神助手方案.md 15.5。
 */
object StandbyVoiceBank {
    private const val TAG = "SeeleAgest"
    private const val PREFS = "standby_voice"
    private const val KEY_SKIP = "skip_cooldown_total"
    private const val KEY_RECENT = "recent_ids"
    private const val RECENT_MAX = 8

    data class Line(
        val id: String,
        val character: String,
        val category: String,
        val text: String,
        val trigger: String,
        val file: String,
        val durationMs: Int,
        val priority: Int,
        val cooldownMin: Int,
        val mood: String
    )

    /** 最近播过的 id，用于防连发（同一句在最近 8 条内不再抽到）。 */
    private fun recentIds(prefs: SharedPreferences): List<String> =
        prefs.getString(KEY_RECENT, "")
            ?.split(',')
            ?.filter { it.isNotBlank() }
            ?: emptyList()

    private fun pushRecent(prefs: SharedPreferences, id: String) {
        val list = (recentIds(prefs) + id)
        val trimmed = if (list.size > RECENT_MAX) list.subList(list.size - RECENT_MAX, list.size) else list
        prefs.edit().putString(KEY_RECENT, trimmed.joinToString(",")).apply()
    }

    private val cache = mutableMapOf<String, List<Line>>()
    private val missingLogged = mutableSetOf<String>()
    private var activePlayer: MediaPlayer? = null
    private val pending = java.util.ArrayDeque<Pending>()

    private data class Pending(
        val context: Context,
        val character: String,
        val line: Line,
        val onDone: (() -> Unit)?,
        val usage: Int = android.media.AudioAttributes.USAGE_ASSISTANT
    )

    /**
     * @return true 表示已经播放；false 表示没有可用语音（包缺失/全部冷却/播放失败）。
     */
    fun play(
        context: Context,
        character: String,
        categories: Set<String>? = null,
        onMood: (String) -> Unit
    ): Boolean {
        val lines = load(context, character)
        if (lines.isEmpty()) {
            if (missingLogged.add(character)) {
                DiagLog.log("standby", "pack missing character=$character")
                Log.i(TAG, "standby pack missing character=$character")
            }
            return false
        }

        val prefs = context.getSharedPreferences(PREFS, Context.MODE_PRIVATE)
        val now = System.currentTimeMillis()
        val standby = lines.filter {
            it.trigger != "fixed" && (categories == null || it.category in categories)
        }
        val ready = standby.filter { line ->
            val last = prefs.getLong("last_${line.id}", 0L)
            now - last >= line.cooldownMin * 60_000L
        }
        if (ready.isEmpty()) {
            val total = prefs.getInt(KEY_SKIP, 0) + standby.size
            prefs.edit().putInt(KEY_SKIP, total).apply()
            DiagLog.log(
                "standby",
                "skip cooldown count=$total ready=0/${standby.size} character=$character"
            )
            Log.i(TAG, "standby skip cooldown total=$total character=$character")
            return false
        }

        val recent = recentIds(prefs)
        val fresh = ready.filter { it.id !in recent }.ifEmpty { ready }
        val line = fresh.random(Random(System.nanoTime().toInt()))
        val ok = runCatching { playAsset(context, character, line, null) }.getOrElse {
            Log.w(TAG, "standby play failed ${line.id}: ${it.message}")
            false
        }
        if (!ok) return false

        prefs.edit().putLong("last_${line.id}", now).apply()
        pushRecent(prefs, line.id)
        DiagLog.log(
            "standby",
            "play id=${line.id} category=${line.category} char=$character " +
                "dur=${line.durationMs}ms skipped=${standby.size - ready.size}"
        )
        onMood(line.mood)
        return true
    }

    /**
     * 按场景分类播放一条待机台词（主动陪伴用）：morning/day/evening/idle。
     * 与随机待机池共享 last_<id> 冷却，避免同一句刚说过又重复。
     */
    fun playCategory(
        context: Context,
        character: String,
        categories: Set<String>,
        onMood: (String) -> Unit,
        filter: ((Line) -> Boolean)? = null
    ): Boolean {
        val lines = load(context, character)
        if (lines.isEmpty()) return false
        val prefs = context.getSharedPreferences(PREFS, Context.MODE_PRIVATE)
        val now = System.currentTimeMillis()
        val candidates = lines.filter {
            it.trigger != "fixed" && it.category in categories && (filter == null || filter(it))
        }
        val ready = candidates.filter { line ->
            val last = prefs.getLong("last_${line.id}", 0L)
            now - last >= line.cooldownMin * 60_000L
        }
        if (ready.isEmpty()) return false
        val recent = recentIds(prefs)
        val fresh = ready.filter { it.id !in recent }.ifEmpty { ready }
        val line = fresh.random(Random(System.nanoTime().toInt()))
        val ok = runCatching { playAsset(context, character, line, null) }.getOrElse {
            Log.w(TAG, "companion play failed ${line.id}: ${it.message}")
            false
        }
        if (!ok) return false
        prefs.edit().putLong("last_${line.id}", now).apply()
        pushRecent(prefs, line.id)
        DiagLog.log(
            "companion",
            "play id=${line.id} category=${line.category} char=$character dur=${line.durationMs}ms"
        )
        onMood(line.mood)
        return true
    }

    /**
     * 按精确文本播放固定台词（唤醒确认/事件/宠物互动等）。
     * 不与待机随机池共享冷却；找不到文本返回 false，调用方不得回退 TTS。
     */
    fun playText(
        context: Context,
        character: String,
        text: String,
        onMood: ((String) -> Unit)? = null,
        onDone: (() -> Unit)? = null,
        usage: Int = android.media.AudioAttributes.USAGE_ASSISTANT
    ): Boolean {
        val lines = load(context, character)
        val key = normalizeText(text)
        DiagLog.log("voice", "lookup char=$character key=${key.take(24)}")
        val line = lines.firstOrNull { normalizeText(it.text) == key }
            ?: lines.firstOrNull { key.length >= 6 && normalizeText(it.text).startsWith(key) }
            ?: run {
                // 语音缺口留痕：便于对照“哪些台词没有音频”补齐。
                DiagLog.log("voice", "missing text char=$character text=${text.take(40)}")
                return false
            }
        val ok = runCatching {
            playAsset(context, character, line, onDone, usage)
        }.getOrElse {
            Log.w(TAG, "fixed play failed ${line.id}: ${it.message}")
            false
        }
        if (ok) {
            DiagLog.log(
                "voice",
                "play fixed id=${line.id} category=${line.category} char=$character " +
                    "dur=${line.durationMs}ms text=${text.take(20)}"
            )
            onMood?.invoke(line.mood)
        }
        return ok
    }

    /**
     * 按候选文本依次尝试：前一条台词资源缺失时回退到通用句，避免自动化事件静默。
     * 只播已有录音，不回退系统 TTS。
     */
    fun playAny(
        context: Context,
        character: String,
        texts: List<String>,
        onMood: ((String) -> Unit)? = null,
        onDone: (() -> Unit)? = null,
        usage: Int = android.media.AudioAttributes.USAGE_ASSISTANT
    ): Boolean {
        for (t in texts) {
            if (t.isBlank()) continue
            if (playText(context, character, t, onMood, onDone, usage)) return true
        }
        DiagLog.log("voice", "playAny miss char=$character candidates=${texts.size}")
        return false
    }

    /** 独立播放器：充电等急件不走队列、不抢 activePlayer。 */
    private var urgentPlayer: MediaPlayer? = null
    private fun normalizeText(s: String): String =
        s.replace(Regex("[\\s，。！？、；：,.!?;:~～…\"'“”‘’（）()「」『』《》【】〔〕—－·♪]"), "")

    /** 只用于诊断/日志，返回累计“因冷却跳过”的候选条数。 */
    fun skipCount(context: Context): Int =
        context.getSharedPreferences(PREFS, Context.MODE_PRIVATE).getInt(KEY_SKIP, 0)

    private fun load(context: Context, character: String): List<Line> {
        cache[character]?.let { return it }
        val path = "voice/$character/manifest.json"
        val text = runCatching {
            context.assets.open(path).bufferedReader(Charsets.UTF_8).use { it.readText() }
        }.getOrNull() ?: return emptyList()

        val lines = runCatching {
            val root = JSONObject(text)
            val arr = root.optJSONArray("lines") ?: return emptyList()
            buildList {
                for (i in 0 until arr.length()) {
                    val o = arr.getJSONObject(i)
                    add(
                        Line(
                            id = o.optString("id"),
                            character = o.optString("character", character),
                            category = o.optString("category", "idle"),
                            text = o.optString("text"),
                            trigger = o.optString("trigger", "standby"),
                            file = o.optString("file"),
                            durationMs = o.optInt("duration_ms", 0),
                            priority = o.optInt("priority", 50),
                            cooldownMin = o.optInt("cooldown_min", 240),
                            mood = o.optString("mood", "SPEAK")
                        )
                    )
                }
            }
        }.getOrElse {
            Log.w(TAG, "standby manifest bad $path: ${it.message}")
            emptyList()
        }
        cache[character] = lines
        return lines
    }

    /**
     * 同一时刻只允许一个语音播放器；后续请求排队，避免新台词把上一句从中间截断。
     * 这正是“有时只听到前半句/后半句”的根因：旧实现直接 release 正在播放的 MediaPlayer。
     */
    private fun playAsset(context: Context, character: String, line: Line, onDone: (() -> Unit)?, usage: Int = android.media.AudioAttributes.USAGE_ASSISTANT): Boolean {
        if (activePlayer != null) {
            val playing = runCatching { activePlayer?.isPlaying }.getOrDefault(false) == true
            if (!playing) {
                Log.w(TAG, "standby stuck player released before ${line.id}")
                runCatching { activePlayer?.release() }
                activePlayer = null
            }
        }
        if (activePlayer != null) {
            if (pending.size >= 2) {
                Log.w(TAG, "standby queue full, drop ${line.id}")
                return false
            }
            pending.addLast(Pending(context, character, line, onDone, usage))
            Log.d(TAG, "standby queued ${line.id} size=${pending.size}")
            return true
        }
        return startAsset(context, character, line, onDone, usage)
    }

    private fun startAsset(context: Context, character: String, line: Line, onDone: (() -> Unit)?, usage: Int = android.media.AudioAttributes.USAGE_ASSISTANT): Boolean {
        val assetPath = "voice/$character/${line.file}"
        val cached = runCatching {
            val dir = java.io.File(context.cacheDir, "voice_cache_v15")
            if (!dir.exists()) dir.mkdirs()
            val f = java.io.File(dir, "${character}_${line.file}")
            if (!f.exists() || f.length() == 0L) {
                context.assets.open(assetPath).use { input ->
                    java.io.FileOutputStream(f).use { output -> input.copyTo(output) }
                }
            }
            f
        }.getOrNull()
        val player = MediaPlayer()
        val prepared = runCatching {
            player.setAudioAttributes(
                android.media.AudioAttributes.Builder()
                    .setUsage(usage)
                    .setContentType(android.media.AudioAttributes.CONTENT_TYPE_SPEECH)
                    .build()
            )
            if (cached != null) {
                player.setDataSource(cached.absolutePath)
            } else {
                val afd = context.assets.openFd(assetPath)
                player.setDataSource(afd.fileDescriptor, afd.startOffset, afd.length)
                afd.close()
            }
            player.setAudioStreamType(android.media.AudioManager.STREAM_MUSIC)
            runCatching {
                val am = context.getSystemService(android.media.AudioManager::class.java)
                am?.requestAudioFocus(
                    null,
                    android.media.AudioManager.STREAM_MUSIC,
                    android.media.AudioManager.AUDIOFOCUS_GAIN_TRANSIENT_MAY_DUCK
                )
            }
            player.prepare()
            true
        }.getOrElse {
            Log.w(TAG, "standby prepare failed ${line.id}: ${it.message}")
            false
        }
        if (!prepared) {
            player.release()
            return false
        }
        activePlayer = player
        Log.d(TAG, "standby start ${line.id} duration=${player.duration}ms")
        player.setOnCompletionListener { mp ->
            Log.d(TAG, "standby complete ${line.id}")
            finish(mp)
            onDone?.invoke()
        }
        player.setOnErrorListener { mp, what, extra ->
            Log.w(TAG, "standby player error ${line.id} $what/$extra")
            finish(mp)
            onDone?.invoke()
            true
        }
        player.start()
        android.os.Handler(android.os.Looper.getMainLooper()).postDelayed({
            Log.d(TAG, "standby playing ${line.id} isPlaying=${runCatching { player.isPlaying }.getOrDefault(false)}")
        }, 400L)
        return true
    }

    private fun finish(mp: MediaPlayer) {
        runCatching { mp.release() }
        if (activePlayer === mp) activePlayer = null
        val next = pending.pollFirst() ?: return
        startAsset(next.context, next.character, next.line, next.onDone, next.usage)
    }

    fun stop() {
        pending.clear()
        runCatching {
            activePlayer?.stop()
            activePlayer?.release()
        }
        activePlayer = null
    }
}

/** 供调试/设置页显示语音包文件是否存在。 */
fun standbyPackInfo(context: Context, character: String): String {
    val dir = "voice/$character"
    val exists = runCatching {
        context.assets.open("$dir/manifest.json").close()
        true
    }.getOrDefault(false)
    if (!exists) return "未安装"
    return runCatching {
        val manifest = context.assets.open("$dir/manifest.json")
            .bufferedReader(Charsets.UTF_8).use { it.readText() }
        val count = JSONObject(manifest).optJSONArray("lines")?.length() ?: 0
        "$count 条"
    }.getOrDefault("已安装")
}
