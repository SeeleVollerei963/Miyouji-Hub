package com.seele.agest

import android.content.Context
import android.util.Log
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.withContext
import org.json.JSONObject
import org.vosk.Model
import org.vosk.Recognizer
import java.io.File
import java.util.zip.ZipInputStream

/**
 * 手机本地中文 ASR。复用唤醒用的 Vosk 小模型，桥未连接时也能识别长句。
 */
object VoskAsrEngine {
    private const val ROOT = "vosk"
    private const val MODEL_DIR = "vosk-model-small-cn-0.22"
    private const val ASSET = "vosk-cn.zip"

    @Volatile
    private var model: Model? = null

    private fun ensureModel(context: Context): Model? {
        model?.let { return it }
        synchronized(this) {
            model?.let { return it }
            val root = File(context.filesDir, ROOT)
            val dir = File(root, MODEL_DIR)
            if (!File(dir, "am/final.mdl").exists()) {
                root.mkdirs()
                context.assets.open(ASSET).use { input ->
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
            if (!File(dir, "am/final.mdl").exists()) return null
            val m = Model(dir.absolutePath)
            model = m
            Log.i("SeeleAgest", "vosk asr model ready")
            return m
        }
    }

    suspend fun transcribe(context: Context, wav: ByteArray): String? = withContext(Dispatchers.IO) {
        val m = ensureModel(context) ?: return@withContext null
        if (wav.size <= 44) return@withContext null
        val pcm = wav.copyOfRange(44, wav.size)
        val recognizer = Recognizer(m, 16000.0f)
        return@withContext try {
            recognizer.acceptWaveForm(pcm, pcm.size)
            val result = recognizer.finalResult
            val text = runCatching {
                JSONObject(result).optString("text", "")
            }.getOrDefault("")
            Log.d("SeeleAgest", "vosk asr: $text")
            text.replace(Regex("\\s+"), "").ifBlank { null }
        } catch (e: Throwable) {
            Log.e("SeeleAgest", "vosk asr: ${e.message}", e)
            null
        } finally {
            runCatching { recognizer.close() }
        }
    }
}
