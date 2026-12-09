package com.seele.agest

import android.app.NotificationChannel
import android.app.NotificationManager
import android.app.PendingIntent
import android.content.Context
import android.content.Intent
import android.media.AudioAttributes
import android.media.AudioManager
import android.os.Build
import android.os.Handler
import android.os.Looper
import android.speech.tts.TextToSpeech
import java.util.Locale

/**
 * 充电播报：优先系统 TTS（不依赖角色语音包），失败则发高优先级通知提示音。
 */
object ChargeVoice {
    private const val TAG = "ChargeVoice"
    private const val CHANNEL = "seele_charge_alert"
    private var tts: TextToSpeech? = null
    private var ready = false
    private var speaking = false
    private var pendingText: String? = null
    private val handler = Handler(Looper.getMainLooper())

    fun announce(context: Context, text: String) {
        val app = context.applicationContext
        ensureChannel(app)
        ensureTts(app)
        pendingText = text
        val t = tts
        if (ready && t != null) {
            speakNow(app, text)
        } else {
            DiagLog.log("charge", "tts warming up, will speak when ready")
            handler.postDelayed({
                if (!speaking) {
                    DiagLog.log("charge", "tts still not ready, fallback")
                    fallback(app, text)
                }
            }, 2200L)
        }
    }

    private fun speakNow(app: Context, text: String) {
        val t = tts ?: return
        runCatching {
            t.setSpeechRate(0.98f)
            t.setPitch(1.04f)
            t.speak(text, TextToSpeech.QUEUE_FLUSH, null, "seele-charge")
        }
        DiagLog.log("charge", "tts speak=$text")
        speaking = true
        handler.postDelayed({
            val ok = runCatching { t.isSpeaking }.getOrDefault(false)
            speaking = ok
            DiagLog.log("charge", "tts speaking=$ok")
            if (!ok) fallback(app, text)
        }, 1800L)
    }

    private fun ensureTts(app: Context) {
        if (tts != null) return
        tts = TextToSpeech(app) { status ->
            if (status == TextToSpeech.SUCCESS) {
                val r = runCatching { tts?.setLanguage(Locale.SIMPLIFIED_CHINESE) }.getOrDefault(-1)
                ready = r != TextToSpeech.LANG_MISSING_DATA && r != TextToSpeech.LANG_NOT_SUPPORTED
                DiagLog.log("charge", "tts init status=$status ready=$ready lang=$r")
                pendingText?.let { if (ready) speakNow(app, it) }
            } else {
                ready = false
                DiagLog.log("charge", "tts init failed status=$status")
            }
        }
    }

    private fun ensureChannel(app: Context) {
        if (Build.VERSION.SDK_INT < 26) return
        val nm = app.getSystemService(NotificationManager::class.java) ?: return
        if (nm.getNotificationChannel(CHANNEL) != null) return
        val ch = NotificationChannel(CHANNEL, "充电提醒", NotificationManager.IMPORTANCE_HIGH).apply {
            description = "充电器插拔提醒"
            enableVibration(true)
            setSound(
                android.provider.Settings.System.DEFAULT_NOTIFICATION_URI,
                AudioAttributes.Builder()
                    .setUsage(AudioAttributes.USAGE_NOTIFICATION_EVENT)
                    .setContentType(AudioAttributes.CONTENT_TYPE_SONIFICATION)
                    .build()
            )
        }
        nm.createNotificationChannel(ch)
    }

    fun fallback(app: Context, text: String) {
        DiagLog.log("charge", "fallback notification")
        val nm = app.getSystemService(NotificationManager::class.java) ?: return
        val pi = PendingIntent.getActivity(
            app, 0, Intent(app, MainActivity::class.java),
            PendingIntent.FLAG_UPDATE_CURRENT or PendingIntent.FLAG_IMMUTABLE
        )
        val n = if (Build.VERSION.SDK_INT >= 26) {
            android.app.Notification.Builder(app, CHANNEL)
                .setSmallIcon(R.drawable.ic_launcher)
                .setContentTitle("希儿")
                .setContentText(text)
                .setAutoCancel(true)
                .setContentIntent(pi)
                .build()
        } else {
            @Suppress("DEPRECATION")
            android.app.Notification.Builder(app)
                .setSmallIcon(R.drawable.ic_launcher)
                .setContentTitle("希儿")
                .setContentText(text)
                .setSound(android.provider.Settings.System.DEFAULT_NOTIFICATION_URI)
                .setAutoCancel(true)
                .setContentIntent(pi)
                .build()
        }
        runCatching { nm.notify(7101, n) }
    }
}
