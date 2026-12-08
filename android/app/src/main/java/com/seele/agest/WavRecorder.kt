package com.seele.agest

import android.annotation.SuppressLint
import android.media.AudioFormat
import android.media.AudioRecord
import android.media.MediaRecorder
import android.util.Log
import java.io.ByteArrayOutputStream
import kotlin.math.abs
import kotlin.math.sqrt

/** 16 kHz / 16-bit / mono WAV，支持固定时长和按住说话。 */
object WavRecorder {
    private const val SAMPLE_RATE = 16000

    @Volatile
    private var stopRequested = false

    fun reset() {
        stopRequested = false
    }

    fun requestStop() {
        stopRequested = true
    }

    fun record(seconds: Int): ByteArray? = recordInternal(seconds, false)

    fun recordUntilStop(maxSeconds: Int): ByteArray? = recordInternal(maxSeconds, true)

    /** 录到检测到说话，再在 800ms 静音后结束，避免固定 5 秒切掉半句。 */
    fun recordSmart(maxSeconds: Int = 8): ByteArray? {
        val min = AudioRecord.getMinBufferSize(
            SAMPLE_RATE,
            AudioFormat.CHANNEL_IN_MONO,
            AudioFormat.ENCODING_PCM_16BIT
        )
        if (min <= 0) return null
        val bufferSize = maxOf(min * 2, 3200)
        val record = AudioRecord(
            MediaRecorder.AudioSource.VOICE_RECOGNITION,
            SAMPLE_RATE,
            AudioFormat.CHANNEL_IN_MONO,
            AudioFormat.ENCODING_PCM_16BIT,
            bufferSize
        )
        if (record.state != AudioRecord.STATE_INITIALIZED) {
            record.release()
            return null
        }
        val pcm = ByteArrayOutputStream()
        val buf = ByteArray(3200)
        val pre = ArrayDeque<ByteArray>()
        var speechStarted = false
        var voicedRun = 0
        var lastVoiceAt = 0L
        val startedAt = System.currentTimeMillis()
        try {
            record.startRecording()
            while (System.currentTimeMillis() - startedAt < maxSeconds * 1000L) {
                val n = record.read(buf, 0, buf.size)
                if (n <= 0) continue
                val chunk = buf.copyOf(n)
                var peak = 0
                var sumSq = 0.0
                var samples = 0
                var i = 0
                while (i + 1 < chunk.size) {
                    val v = ((chunk[i + 1].toInt() shl 8) or (chunk[i].toInt() and 0xff)).toShort().toInt()
                    peak = maxOf(peak, abs(v))
                    sumSq += (v.toDouble() * v)
                    samples++
                    i += 2
                }
                val rms = if (samples > 0) sqrt(sumSq / samples) else 0.0
                val voice = rms > 450.0 && peak > 1400
                if (!speechStarted) {
                    pre.addLast(chunk)
                    while (pre.size > 3) pre.removeFirst() // 300ms 预录
                    voicedRun = if (voice) voicedRun + 1 else 0
                    if (voicedRun >= 3) {
                        speechStarted = true
                        while (pre.isNotEmpty()) pcm.write(pre.removeFirst())
                        lastVoiceAt = System.currentTimeMillis()
                    }
                } else {
                    pcm.write(chunk)
                    if (voice) lastVoiceAt = System.currentTimeMillis()
                    if (System.currentTimeMillis() - lastVoiceAt > 800L) break
                }
            }
        } finally {
            try { record.stop() } catch (_: Exception) {}
            record.release()
        }
        val data = if (speechStarted) pcm.toByteArray() else ByteArray(0)
        Log.d("SeeleAgest", "recordSmart bytes=${data.size} speech=$speechStarted")
        if (data.size < 3000) return null
        return wav(normalize(data))
    }

    private fun normalize(data: ByteArray): ByteArray {
        var maxAmp = 0
        var i = 0
        while (i + 1 < data.size) {
            val v = ((data[i + 1].toInt() shl 8) or (data[i].toInt() and 0xff)).toShort().toInt()
            maxAmp = maxOf(maxAmp, abs(v))
            i += 2
        }
        if (maxAmp in 1..4000) {
            val gain = minOf(20f, 20000f / maxAmp)
            var j = 0
            while (j + 1 < data.size) {
                val v = ((data[j + 1].toInt() shl 8) or (data[j].toInt() and 0xff)).toShort().toInt()
                val scaled = (v * gain).toInt().coerceIn(-32768, 32767)
                data[j] = (scaled and 0xff).toByte()
                data[j + 1] = ((scaled shr 8) and 0xff).toByte()
                j += 2
            }
        }
        return data
    }

    @SuppressLint("MissingPermission")
    private fun recordInternal(maxSeconds: Int, stopOnRequest: Boolean): ByteArray? {
        val min = AudioRecord.getMinBufferSize(
            SAMPLE_RATE,
            AudioFormat.CHANNEL_IN_MONO,
            AudioFormat.ENCODING_PCM_16BIT
        )
        if (min <= 0) return null
        val bufferSize = min * 2
        val record = AudioRecord(
            MediaRecorder.AudioSource.VOICE_RECOGNITION,
            SAMPLE_RATE,
            AudioFormat.CHANNEL_IN_MONO,
            AudioFormat.ENCODING_PCM_16BIT,
            bufferSize
        )
        if (record.state != AudioRecord.STATE_INITIALIZED) {
            record.release()
            return null
        }
        val pcm = ByteArrayOutputStream()
        val buf = ByteArray(bufferSize)
        try {
            record.startRecording()
            val end = System.currentTimeMillis() + maxSeconds * 1000L
            while (System.currentTimeMillis() < end && (!stopOnRequest || !stopRequested)) {
                val n = record.read(buf, 0, buf.size)
                if (n > 0) pcm.write(buf, 0, n)
            }
        } finally {
            try {
                record.stop()
            } catch (_: Exception) {
            }
            record.release()
        }
        val data = pcm.toByteArray()
        var maxAmp = 0
        var i = 0
        while (i + 1 < data.size) {
            val v = ((data[i + 1].toInt() shl 8) or (data[i].toInt() and 0xff)).toShort().toInt()
            maxAmp = maxOf(maxAmp, abs(v))
            i += 2
        }
        Log.d("SeeleAgest", "recorded ${data.size} bytes, maxAmp=$maxAmp")
        if (maxAmp in 1..4000) {
            val gain = minOf(20f, 20000f / maxAmp)
            var j = 0
            while (j + 1 < data.size) {
                val v = ((data[j + 1].toInt() shl 8) or (data[j].toInt() and 0xff)).toShort().toInt()
                val scaled = (v * gain).toInt().coerceIn(-32768, 32767)
                data[j] = (scaled and 0xff).toByte()
                data[j + 1] = ((scaled shr 8) and 0xff).toByte()
                j += 2
            }
            Log.d("SeeleAgest", "normalized quiet audio gain=$gain")
        }
        return if (data.size < 2000) null else wav(data)
    }

    private fun wav(pcm: ByteArray): ByteArray {
        val out = ByteArrayOutputStream(44 + pcm.size)
        val dataLen = pcm.size
        val byteRate = SAMPLE_RATE * 2
        fun le32(v: Int) {
            out.write(v and 0xff)
            out.write((v shr 8) and 0xff)
            out.write((v shr 16) and 0xff)
            out.write((v shr 24) and 0xff)
        }
        fun le16(v: Int) {
            out.write(v and 0xff)
            out.write((v shr 8) and 0xff)
        }
        out.write("RIFF".toByteArray())
        le32(36 + dataLen)
        out.write("WAVE".toByteArray())
        out.write("fmt ".toByteArray())
        le32(16)
        le16(1)
        le16(1)
        le32(SAMPLE_RATE)
        le32(byteRate)
        le16(2)
        le16(16)
        out.write("data".toByteArray())
        le32(dataLen)
        out.write(pcm)
        return out.toByteArray()
    }
}
