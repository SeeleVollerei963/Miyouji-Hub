package com.seele.agest

import android.app.Service
import android.content.Context
import android.content.Intent
import android.os.Bundle
import android.os.Handler
import android.os.IBinder
import android.os.Looper
import android.os.ResultReceiver
import android.util.Log
import kotlinx.coroutines.runBlocking
import kotlinx.coroutines.suspendCancellableCoroutine
import kotlinx.coroutines.withTimeoutOrNull
import kotlin.coroutines.resume

/**
 * 本地 ASR 独立进程。
 *
 * Vosk 是原生库，模型加载/识别在少数机型上会触发 Kaldi 内部断言
 * （SIGABRT，日志为 SymPosSemiDefEig():sp-matrix.cc:62），Java 层无法捕获。
 * 放进 `:asr` 进程后，即使原生库崩溃也只会杀掉识别进程，主界面和应用不会退出；
 * 主进程等不到结果时按“没听清”处理。
 */
class AsrService : Service() {

    override fun onBind(intent: Intent?): IBinder? = null

    override fun onStartCommand(intent: Intent?, flags: Int, startId: Int): Int {
        val wav = intent?.getByteArrayExtra(AsrIpc.EXTRA_WAV)
        @Suppress("DEPRECATION")
        val receiver = intent?.getParcelableExtra(AsrIpc.EXTRA_RECEIVER) as? ResultReceiver
        if (wav == null || receiver == null) {
            stopSelf(startId)
            return START_NOT_STICKY
        }
        Thread({
            val text = runCatching {
                runBlocking {
                    SherpaAsrEngine.transcribe(this@AsrService, wav)
                        ?: VoskAsrEngine.transcribe(this@AsrService, wav)
                }
            }.onFailure {
                Log.e("SeeleAgest", "asr process: ${it.message}", it)
            }.getOrNull()
            val data = Bundle().apply { putString(AsrIpc.EXTRA_TEXT, text) }
            runCatching {
                receiver.send(if (text.isNullOrBlank()) AsrIpc.RESULT_EMPTY else AsrIpc.RESULT_TEXT, data)
            }
            stopSelf(startId)
        }, "asr-worker").start()
        return START_NOT_STICKY
    }
}

/** 主进程与 `:asr` 进程之间的一次性识别调用。 */
object AsrIpc {
    const val EXTRA_WAV = "asr_wav"
    const val EXTRA_RECEIVER = "asr_receiver"
    const val EXTRA_TEXT = "asr_text"
    const val RESULT_EMPTY = 0
    const val RESULT_TEXT = 1

    /** 等不到结果（识别进程崩溃/被杀）时返回 null，由调用方提示“没听清”。 */
    suspend fun transcribe(context: Context, wav: ByteArray, timeoutMs: Long = 12_000L): String? =
        withTimeoutOrNull(timeoutMs) {
            suspendCancellableCoroutine { cont ->
                val receiver = object : ResultReceiver(Handler(Looper.getMainLooper())) {
                    override fun onReceiveResult(resultCode: Int, resultData: Bundle?) {
                        if (!cont.isActive) return
                        val text = if (resultCode == RESULT_TEXT) {
                            resultData?.getString(EXTRA_TEXT)
                        } else {
                            null
                        }
                        cont.resume(text)
                    }
                }
                val intent = Intent(context, AsrService::class.java).apply {
                    putExtra(EXTRA_WAV, wav)
                    putExtra(EXTRA_RECEIVER, receiver)
                }
                val started = runCatching { context.startService(intent) }.isSuccess
                if (!started && cont.isActive) cont.resume(null)
            }
        }
}
