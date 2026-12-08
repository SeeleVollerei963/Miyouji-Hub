package com.seele.agest

import android.content.Context
import android.media.AudioAttributes
import android.media.MediaPlayer
import android.media.PlaybackParams
import android.os.Handler
import android.os.Looper
import android.util.Log
import okhttp3.MediaType.Companion.toMediaType
import okhttp3.OkHttpClient
import okhttp3.Request
import okhttp3.RequestBody.Companion.toRequestBody
import org.json.JSONObject
import java.io.File
import java.net.URLEncoder
import java.util.concurrent.Executors
import java.util.concurrent.TimeUnit
import java.util.concurrent.atomic.AtomicInteger
import java.util.concurrent.atomic.AtomicLong

/**
 * PC/云端 GPT-SoVITS 通过 P0 桥的 /tts 代理；失败或桥离线时回退系统 TTS。
 */
class GptSoVitsEngine(
    private val context: Context,
    baseUrl: String,
    private val token: String,
    private val fallback: VoiceEngine,
    private val offline: Boolean = false,
    private val pitch: Float = 1f,
    private val speed: Float = 1f,
    private val useCache: Boolean = true
) : VoiceEngine {

    private val base = baseUrl.trimEnd('/')
    private val client = OkHttpClient.Builder()
        .connectTimeout(3, TimeUnit.SECONDS)
        .readTimeout(45, TimeUnit.SECONDS)
        .writeTimeout(10, TimeUnit.SECONDS)
        .callTimeout(50, TimeUnit.SECONDS)
        .build()
    private val executor = Executors.newSingleThreadExecutor()
    private val handler = Handler(Looper.getMainLooper())
    private val generation = AtomicInteger(0)
    private val ttsDownUntil = AtomicLong(0L)
    private var player: MediaPlayer? = null
    private var onStartCb: (() -> Unit)? = null
    private var onDoneCb: (() -> Unit)? = null

    private val cachedLines = mapOf(
        "我在。今天想先做哪件事？" to "voice/line_greet.wav",
        "完成了，辛苦了。" to "voice/line_done.wav",
        "出错了，要看看吗？" to "voice/line_error.wav",
        "没听清，再说一次？" to "voice/line_repeat.wav",
        "好，先停下。" to "voice/line_stop.wav",
        "那就休息一下吧，我守着你。" to "voice/line_rest.wav",
        "先挑一件最想做的，我陪你。" to "voice/line_choose.wav",
        "收到，一条龙。BetterGI 控制接口还没接，我先记下。" to "voice/line_dragon.wav",
        "我在这里，慢慢来。" to "voice/line_here.wav",
        "今天也要照顾好自己。" to "voice/line_care.wav",
        "要不要先休息一会儿？" to "voice/line_break.wav",
        "我会一直陪着你的。" to "voice/line_stay.wav",
        "别怕，有我在。" to "voice/line_safe.wav",
        "辛苦了，真的很努力了。" to "voice/line_effort.wav",
        "昙花一现，生死有序。" to "voice/line_flower.wav",
        "布洛妮娅姐姐……啊，没什么。" to "voice/line_bronya.wav",
        "再试一次吧，我等你。" to "voice/line_retry.wav",
        "无论多远，我都会回来。" to "voice/line_return.wav",
        "开始了，我陪你看。" to "voice/line_start.wav",
        "有新的动静。" to "voice/line_notice.wav",
        "看到了。" to "voice/line_seen.wav",
        "别慌，我在。" to "voice/line_calm.wav"
    )

    private val cachedPrefixes = listOf(
        "完成了" to "voice/line_done.wav",
        "出错了" to "voice/line_error.wav",
        "没听清" to "voice/line_repeat.wav",
        "好，先停下" to "voice/line_stop.wav",
        "那就休息" to "voice/line_rest.wav",
        "先挑一件" to "voice/line_choose.wav",
        "收到，一条龙" to "voice/line_dragon.wav",
        "我在" to "voice/line_greet.wav"
    )

    override fun speak(text: String, onStart: () -> Unit, onDone: () -> Unit) {
        val gen = generation.incrementAndGet()
        onStartCb = onStart
        onDoneCb = onDone
        releasePlayer()
        val clean = text.trim()
        val cached = if (useCache) {
            cachedLines[clean]
                ?: cachedPrefixes.firstOrNull { clean.startsWith(it.first) }?.second
        } else null
        if (cached != null && playAsset(cached, gen)) {
            Log.d(TAG, "tts cache hit -> $cached")
            return
        }
        if (offline || (BridgeLink.known && !BridgeLink.online)) {
            SoakLog.log("tts", "fallback offline=$offline bridgeKnown=${BridgeLink.known}")
            fallback.speak(text, onStart, onDone)
            return
        }
        if (System.currentTimeMillis() < ttsDownUntil.get()) {
            SoakLog.log("tts", "cooldown fallback")
            fallback.speak(text, onStart, onDone)
            return
        }
        executor.execute {
            try {
                val body = JSONObject().put("text", text)
                    .toString()
                    .toRequestBody("application/json; charset=utf-8".toMediaType())
                val url = "$base/tts?token=${URLEncoder.encode(token, "UTF-8")}"
                val req = Request.Builder().url(url).post(body).build()
                client.newCall(req).execute().use { resp ->
                    if (!resp.isSuccessful) throw IllegalStateException("HTTP ${resp.code}")
                    val bytes = resp.body?.bytes() ?: throw IllegalStateException("empty audio")
                    if (bytes.size < 1000) throw IllegalStateException("audio too small")
                    ttsDownUntil.set(0L)
                    val file = File(context.cacheDir, "seele_tts_$gen.wav")
                    file.writeBytes(bytes)
                    handler.post {
                        if (generation.get() == gen) play(file, gen)
                    }
                }
            } catch (e: Exception) {
                Log.w(TAG, "tts failed, fallback: ${e.javaClass.simpleName}: ${e.message}")
                ttsDownUntil.set(System.currentTimeMillis() + 5 * 60 * 1000L)
                handler.post {
                    if (generation.get() == gen) {
                        SoakLog.log("tts", "http failed fallback: ${e.javaClass.simpleName}")
                        fallback.speak(text, onStart, onDone)
                    }
                }
            }
        }
    }

    private fun playAsset(asset: String, gen: Int): Boolean {
        return try {
            val file = File(context.cacheDir, "seele_cache_$gen.wav")
            context.assets.open(asset).use { input ->
                file.outputStream().use { output -> input.copyTo(output) }
            }
            play(file, gen)
            true
        } catch (e: Exception) {
            false
        }
    }

    private fun play(file: File, gen: Int) {
        releasePlayer()
        val mp = MediaPlayer()
        player = mp
        try {
            mp.setAudioAttributes(
                AudioAttributes.Builder()
                    .setUsage(AudioAttributes.USAGE_ASSISTANT)
                    .setContentType(AudioAttributes.CONTENT_TYPE_SPEECH)
                    .build()
            )
            mp.setDataSource(file.absolutePath)
            mp.setOnPreparedListener {
                if (generation.get() != gen) return@setOnPreparedListener
                try {
                    mp.playbackParams = PlaybackParams().setPitch(pitch).setSpeed(speed)
                } catch (_: Exception) {
                }
                onStartCb?.invoke()
                it.start()
            }
            mp.setOnCompletionListener {
                if (generation.get() == gen) onDoneCb?.invoke()
                releasePlayer()
                file.delete()
            }
            mp.setOnErrorListener { _, _, _ ->
                if (generation.get() == gen) onDoneCb?.invoke()
                releasePlayer()
                file.delete()
                true
            }
            mp.prepareAsync()
        } catch (e: Exception) {
            onDoneCb?.invoke()
            releasePlayer()
            file.delete()
        }
    }

    override fun stop() {
        generation.incrementAndGet()
        releasePlayer()
        fallback.stop()
    }

    override fun shutdown() {
        generation.incrementAndGet()
        releasePlayer()
        runCatching { fallback.shutdown() }
        runCatching { executor.shutdownNow() }
        runCatching { client.dispatcher.executorService.shutdown() }
        Thread {
            runCatching { client.connectionPool.evictAll() }
        }.apply { isDaemon = true }.start()
    }

    private fun releasePlayer() {
        player?.let {
            try {
                if (it.isPlaying) it.stop()
            } catch (_: Exception) {
            }
            it.release()
        }
        player = null
    }

    companion object {
        private const val TAG = "SeeleAgest"
    }
}
