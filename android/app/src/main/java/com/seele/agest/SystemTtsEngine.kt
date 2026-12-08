package com.seele.agest

import android.content.Context
import android.speech.tts.TextToSpeech
import android.speech.tts.UtteranceProgressListener
import java.util.Locale

/** C 档兜底：系统 TTS。 */
class SystemTtsEngine(
    context: Context,
    private val pitch: Float = 1f,
    private val speed: Float = 1f
) : VoiceEngine {

    private var tts: TextToSpeech? = null
    private var ready = false
    private var onStartCb: (() -> Unit)? = null
    private var onDoneCb: (() -> Unit)? = null

    init {
        tts = TextToSpeech(context) { status ->
            ready = status == TextToSpeech.SUCCESS
            if (ready) {
                tts?.language = Locale.SIMPLIFIED_CHINESE
                tts?.setPitch(pitch.coerceIn(0.5f, 2f))
                tts?.setSpeechRate(speed.coerceIn(0.5f, 2f))
                tts?.setOnUtteranceProgressListener(object : UtteranceProgressListener() {
                    override fun onStart(utteranceId: String?) {
                        onStartCb?.invoke()
                    }

                    override fun onDone(utteranceId: String?) {
                        onDoneCb?.invoke()
                    }

                    @Deprecated("Deprecated in Java")
                    override fun onError(utteranceId: String?) {
                        onDoneCb?.invoke()
                    }
                })
            }
        }
    }

    override fun speak(text: String, onStart: () -> Unit, onDone: () -> Unit) {
        if (!ready) {
            onDone()
            return
        }
        onStartCb = onStart
        onDoneCb = onDone
        tts?.speak(text, TextToSpeech.QUEUE_FLUSH, null, "seele-system")
    }

    override fun stop() {
        tts?.stop()
    }

    override fun shutdown() {
        tts?.stop()
        tts?.shutdown()
        tts = null
        ready = false
    }
}
