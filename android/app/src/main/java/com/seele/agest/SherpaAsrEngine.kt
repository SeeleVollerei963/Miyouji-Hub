package com.seele.agest

import android.content.Context
import android.util.Log
import com.k2fsa.sherpa.onnx.FeatureConfig
import com.k2fsa.sherpa.onnx.OfflineModelConfig
import com.k2fsa.sherpa.onnx.OfflineParaformerModelConfig
import com.k2fsa.sherpa.onnx.OfflineRecognizer
import com.k2fsa.sherpa.onnx.OfflineRecognizerConfig
import java.io.File

/**
 * Sherpa-ONNX 离线中文 ASR（Paraformer int8）。
 *
 * 模型不打包进 APK：放在 App 外部目录
 *   /sdcard/Android/data/com.seele.agest/files/sherpa-paraformer-zh/
 *     model.int8.onnx、tokens.txt
 * 由电脑端 push_sherpa_model.ps1 推送。缺模型时返回 null，调用方回退 Vosk。
 */
object SherpaAsrEngine {
    private const val TAG = "SeeleAsr"
    private const val DIR = "sherpa-paraformer-zh"

    @Volatile
    private var recognizer: OfflineRecognizer? = null

    private fun modelDir(context: Context): File =
        File(context.getExternalFilesDir(null), DIR)

    fun isAvailable(context: Context): Boolean {
        val d = modelDir(context)
        return File(d, "model.int8.onnx").isFile && File(d, "tokens.txt").isFile
    }

    @Synchronized
    private fun ensure(context: Context): OfflineRecognizer? {
        recognizer?.let { return it }
        if (!isAvailable(context)) return null
        return try {
            val d = modelDir(context)
            val cfg = OfflineRecognizerConfig(
                featConfig = FeatureConfig(16000, 80, 0f),
                modelConfig = OfflineModelConfig(
                    paraformer = OfflineParaformerModelConfig(
                        model = File(d, "model.int8.onnx").absolutePath
                    ),
                    tokens = File(d, "tokens.txt").absolutePath,
                    numThreads = 2,
                    debug = false,
                    provider = "cpu",
                    modelType = "paraformer"
                ),
                decodingMethod = "greedy_search",
                maxActivePaths = 4
            )
            OfflineRecognizer(null, cfg).also {
                recognizer = it
                Log.i(TAG, "sherpa paraformer ready")
            }
        } catch (e: Throwable) {
            Log.e(TAG, "sherpa init failed: ${e.message}", e)
            null
        }
    }

    /** wav 为 16k/16bit/mono，允许 44 字节 RIFF 头。 */
    fun transcribe(context: Context, wav: ByteArray): String? {
        val r = ensure(context) ?: return null
        if (wav.size <= 44) return null
        val pcm = wav.copyOfRange(44, wav.size)
        val n = pcm.size / 2
        if (n <= 0) return null
        val samples = FloatArray(n)
        for (i in 0 until n) {
            val lo = pcm[2 * i].toInt() and 0xFF
            val hi = pcm[2 * i + 1].toInt()
            samples[i] = (((hi shl 8) or lo).toShort()).toInt() / 32768f
        }
        val stream = r.createStream()
        return try {
            stream.acceptWaveform(samples, 16000)
            r.decode(stream)
            val text = r.getResult(stream).text
            Log.d(TAG, "sherpa asr: $text")
            text.replace(Regex("\\s+"), "").ifBlank { null }
        } catch (e: Throwable) {
            Log.e(TAG, "sherpa decode failed: ${e.message}", e)
            null
        } finally {
            runCatching { stream.release() }
        }
    }
}
