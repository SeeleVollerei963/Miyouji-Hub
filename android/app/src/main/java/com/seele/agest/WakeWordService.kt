package com.seele.agest

import android.app.Notification
import android.app.NotificationChannel
import android.app.NotificationManager
import android.app.Service
import android.content.Intent
import android.media.AudioFormat
import android.media.AudioRecord
import android.media.MediaRecorder
import android.os.Build
import android.os.IBinder
import android.util.Log
import kotlinx.coroutines.runBlocking
import org.json.JSONObject
import org.vosk.Model
import org.vosk.Recognizer
import java.io.File
import java.util.zip.ZipInputStream
import kotlin.math.abs

/**
 * 离线唤醒：Vosk 中文小模型本地识别“希儿”。
 * 没有模型或初始化失败时，回退到旧的 PC ASR 唤醒。
 */
class WakeWordService : Service() {

    companion object {
        @Volatile
        var isRunning = false

        /** Vosk 的 AudioRecord 是否已经释放；录音前必须等待它为 true。 */
        @Volatile
        var micReleased = true
        private const val WAKE_COOLDOWN_MS = 30_000L
    }

    private var thread: Thread? = null
    @Volatile private var running = false
    private lateinit var prefs: Prefs

    override fun onCreate() {
        super.onCreate()
        prefs = Prefs(this)
        isRunning = true
        startForeground(7, notification())
        running = true
        thread = Thread { runWake() }.also { it.start() }
    }

    private fun runWake() {
        val model = try {
            ensureModel()
        } catch (e: Throwable) {
            Log.e("SeeleAgest", "vosk model: ${e.message}", e)
            null
        }
        if (model != null) {
            try {
                if (running) voskLoop(model)
                return
            } catch (e: Throwable) {
                Log.e("SeeleAgest", "vosk loop: ${e.message}", e)
            } finally {
                try { model.close() } catch (_: Throwable) {}
            }
        }
        pcLoop()
    }

    private fun voskLoop(model: Model) {
        if (!running) return
        val recognizer = Recognizer(model, 16000.0f)
        val min = AudioRecord.getMinBufferSize(
            16000, AudioFormat.CHANNEL_IN_MONO, AudioFormat.ENCODING_PCM_16BIT
        )
        val bufSize = maxOf(min, 6400)
        val record = AudioRecord(
            MediaRecorder.AudioSource.VOICE_RECOGNITION,
            16000,
            AudioFormat.CHANNEL_IN_MONO,
            AudioFormat.ENCODING_PCM_16BIT,
            bufSize
        )
        if (record.state != AudioRecord.STATE_INITIALIZED) {
            record.release()
            pcLoop()
            return
        }
        val buffer = ByteArray(3200)
        if (!running) {
            record.release()
            recognizer.close()
            return
        }
        micReleased = false
        record.startRecording()
        try {
            while (running) {
                if (System.currentTimeMillis() - prefs.lastWakeAt < WAKE_COOLDOWN_MS || WakeBus.muted) {
                    Thread.sleep(300)
                    continue
                }
                val n = record.read(buffer, 0, buffer.size)
                if (n <= 0) {
                    Thread.sleep(50)
                    continue
                }
                // 数字静音会让 Kaldi 的 ivector 协方差退化，触发
                // SymPosSemiDefEig():sp-matrix.cc:62 原生断言（主进程直接 SIGABRT）。
                // 静音块不喂给 Vosk，既省算力也避开这个崩溃。
                if (chunkRms(buffer, n) < 60.0) {
                    Thread.sleep(20)
                    continue
                }
                recognizer.acceptWaveForm(buffer, n)
                val partial = try {
                    JSONObject(recognizer.partialResult).optString("partial", "")
                } catch (_: Throwable) {
                    ""
                }
                if (isWake(partial)) {
                    if (WakeBus.bargeIn && System.currentTimeMillis() - WakeBus.speakStartAt < 1200L) {
                        Thread.sleep(200)
                        continue
                    }
                    Log.d("SeeleAgest", "vosk wake: $partial")
                    prefs.lastWakeAt = System.currentTimeMillis()
                    trigger()
                    try { recognizer.reset() } catch (_: Throwable) {}
                    Thread.sleep(6000)
                }
            }
        } finally {
            try { record.stop() } catch (_: Throwable) {}
            record.release()
            micReleased = true
            try { recognizer.close() } catch (_: Throwable) {}
        }
    }

    /** 旧路径：3 秒录音 + PC ASR，作为 Vosk 失败兜底。 */
    private fun pcLoop() {
        while (running) {
            try {
                if (System.currentTimeMillis() - prefs.lastWakeAt < WAKE_COOLDOWN_MS) {
                    Thread.sleep(1000)
                    continue
                }
                val wav = WavRecorder.record(3)
                if (wav == null) {
                    Thread.sleep(800)
                    continue
                }
                if (maxAmp(wav) < 700 || rms(wav) < 260 || WakeBus.muted) {
                    Thread.sleep(300)
                    continue
                }
                val text = runCatching { SherpaAsrEngine.transcribe(this, wav) }.getOrNull() ?: continue
                Log.d("SeeleAgest", "wake heard: $text")
                if (isWake(text) &&
                    !(WakeBus.bargeIn && System.currentTimeMillis() - WakeBus.speakStartAt < 1200L)
                ) {
                    prefs.lastWakeAt = System.currentTimeMillis()
                    trigger()
                    Thread.sleep(6000)
                }
                Thread.sleep(150)
            } catch (_: InterruptedException) {
                break
            } catch (e: Exception) {
                Log.d("SeeleAgest", "wake loop: ${e.message}")
            }
        }
    }

    private fun ensureModel(): Model? {
        val root = File(filesDir, "vosk")
        val modelDir = File(root, "vosk-model-small-cn-0.22")
        if (!File(modelDir, "am/final.mdl").exists()) {
            root.mkdirs()
            assets.open("vosk-cn.zip").use { input ->
                ZipInputStream(input).use { zip ->
                    while (true) {
                        val entry = zip.nextEntry ?: break
                        val out = File(root, entry.name)
                        if (entry.isDirectory) {
                            out.mkdirs()
                        } else {
                            out.parentFile?.mkdirs()
                            out.outputStream().use { o -> zip.copyTo(o) }
                        }
                        zip.closeEntry()
                    }
                }
            }
        }
        if (!File(modelDir, "am/final.mdl").exists()) return null
        return Model(modelDir.absolutePath)
    }

    private fun isWake(text: String): Boolean {
        val t = text.replace(Regex("[\\s，。！？、,.!?]"), "")
        if (t.isEmpty() || t.length > 18) return false
        val keys = listOf("希儿", "希尔", "西儿", "seele")
        return keys.any { t.startsWith(it, ignoreCase = true) } ||
            (t.length <= 8 && keys.any { t.contains(it, ignoreCase = true) })
    }

    private fun trigger() {
        val i = Intent(this, MainActivity::class.java).apply {
            addFlags(Intent.FLAG_ACTIVITY_NEW_TASK or Intent.FLAG_ACTIVITY_SINGLE_TOP)
            putExtra("wake", true)
        }
        startActivity(i)
    }

    private fun maxAmp(wav: ByteArray): Int {
        var max = 0
        var i = 44
        while (i + 1 < wav.size) {
            val v = ((wav[i + 1].toInt() shl 8) or (wav[i].toInt() and 0xff)).toShort().toInt()
            max = maxOf(max, abs(v))
            i += 2
        }
        return max
    }

    private fun chunkRms(buf: ByteArray, n: Int): Double {
        var sum = 0.0
        var count = 0
        var i = 0
        while (i + 1 < n) {
            val v = ((buf[i + 1].toInt() shl 8) or (buf[i].toInt() and 0xff)).toShort().toInt()
            sum += v.toDouble() * v
            count++
            i += 2
        }
        if (count == 0) return 0.0
        return kotlin.math.sqrt(sum / count)
    }

    private fun rms(wav: ByteArray): Double {
        var sum = 0.0
        var count = 0
        var i = 44
        while (i + 1 < wav.size) {
            val v = ((wav[i + 1].toInt() shl 8) or (wav[i].toInt() and 0xff)).toShort().toInt()
            sum += v.toDouble() * v
            count++
            i += 2
        }
        if (count == 0) return 0.0
        return kotlin.math.sqrt(sum / count)
    }

    override fun onStartCommand(intent: Intent?, flags: Int, startId: Int): Int = START_STICKY

    override fun onDestroy() {
        running = false
        WavRecorder.requestStop()
        thread?.interrupt()
        thread = null
        isRunning = false
        super.onDestroy()
    }

    override fun onBind(intent: Intent?): IBinder? = null

    private fun notification(): Notification {
        val nm = getSystemService(NOTIFICATION_SERVICE) as NotificationManager
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O) {
            nm.createNotificationChannel(
                NotificationChannel("seele_wake", "希儿唤醒", NotificationManager.IMPORTANCE_LOW)
            )
        }
        val builder = if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O) {
            Notification.Builder(this, "seele_wake")
        } else {
            @Suppress("DEPRECATION")
            Notification.Builder(this)
        }
        return builder
            .setContentTitle("希儿在听")
            .setContentText("说“希儿”唤醒")
            .setSmallIcon(R.drawable.ic_notification)
            .setOngoing(true)
            .build()
    }
}
