package com.seele.agest

import android.annotation.SuppressLint
import android.app.Notification
import android.app.NotificationChannel
import android.app.NotificationManager
import android.app.PendingIntent
import android.content.Context
import android.content.Intent
import android.os.Build
import androidx.core.app.NotificationCompat
import androidx.core.app.NotificationManagerCompat

object NotificationHelper {
    const val CHANNEL_SERVICE = "seele_service"
    const val CHANNEL_NORMAL = "seele_normal"
    const val CHANNEL_HIGH = "seele_high"
    const val CHANNEL_REMINDER = "seele_reminder"

    fun createChannels(context: Context) {
        if (Build.VERSION.SDK_INT < Build.VERSION_CODES.O) return
        val nm = context.getSystemService(NotificationManager::class.java)
        nm.createNotificationChannel(
            NotificationChannel(CHANNEL_SERVICE, "希儿在线", NotificationManager.IMPORTANCE_LOW).apply {
                description = "前台服务常驻通知"
                setShowBadge(false)
            }
        )
        nm.createNotificationChannel(
            NotificationChannel(CHANNEL_NORMAL, "游戏事件", NotificationManager.IMPORTANCE_DEFAULT).apply {
                description = "秘境完成、奖励领取等"
            }
        )
        nm.createNotificationChannel(
            NotificationChannel(CHANNEL_HIGH, "需要处理", NotificationManager.IMPORTANCE_HIGH).apply {
                description = "任务错误、手动取消等"
                enableVibration(true)
            }
        )
        nm.createNotificationChannel(
            NotificationChannel(CHANNEL_REMINDER, "日程提醒", NotificationManager.IMPORTANCE_HIGH).apply {
                description = "到点提醒、备忘"
                enableVibration(true)
            }
        )
    }

    @SuppressLint("MissingPermission")
    fun showReminder(context: Context, text: String) {
        val intent = Intent(context, MainActivity::class.java)
        val pi = PendingIntent.getActivity(
            context, 30001, intent,
            PendingIntent.FLAG_UPDATE_CURRENT or PendingIntent.FLAG_IMMUTABLE
        )
        val builder = NotificationCompat.Builder(context, CHANNEL_REMINDER)
            .setSmallIcon(R.drawable.ic_notification)
            .setContentTitle("希儿提醒你")
            .setContentText(text)
            .setStyle(NotificationCompat.BigTextStyle().bigText(text))
            .setContentIntent(pi)
            .setAutoCancel(true)
            .setSilent(WakeBus.quiet)
            .setVibrate(longArrayOf(150, 100, 150))
            .setPriority(NotificationCompat.PRIORITY_HIGH)
        NotificationManagerCompat.from(context).notify(30001, builder.build())
    }

    @SuppressLint("MissingPermission")
    fun showUpdate(context: Context, minName: String, url: String) {
        val intent = Intent(Intent.ACTION_VIEW, android.net.Uri.parse(url))
        val pi = PendingIntent.getActivity(
            context, 30002, intent,
            PendingIntent.FLAG_UPDATE_CURRENT or PendingIntent.FLAG_IMMUTABLE
        )
        val text = "中枢协议已升级，请更新手机端至 " + minName + "（点此打开下载页）"
        val builder = NotificationCompat.Builder(context, CHANNEL_REMINDER)
            .setSmallIcon(R.drawable.ic_notification)
            .setContentTitle("米游姬中枢需要更新")
            .setContentText(text)
            .setStyle(NotificationCompat.BigTextStyle().bigText(text))
            .setContentIntent(pi)
            .setAutoCancel(true)
            .setVibrate(longArrayOf(150, 100, 150))
            .setPriority(NotificationCompat.PRIORITY_HIGH)
        NotificationManagerCompat.from(context).notify(30002, builder.build())
    }

    fun serviceNotification(context: Context): Notification {
        val intent = Intent(context, MainActivity::class.java)
        val pi = PendingIntent.getActivity(
            context, 0, intent,
            PendingIntent.FLAG_UPDATE_CURRENT or PendingIntent.FLAG_IMMUTABLE
        )
        val listen = PendingIntent.getActivity(
            context, 1, Intent(context, MainActivity::class.java).putExtra("listen", true),
            PendingIntent.FLAG_UPDATE_CURRENT or PendingIntent.FLAG_IMMUTABLE
        )
        val status = PendingIntent.getActivity(
            context, 2, Intent(context, MainActivity::class.java).putExtra("status", true),
            PendingIntent.FLAG_UPDATE_CURRENT or PendingIntent.FLAG_IMMUTABLE
        )
        return NotificationCompat.Builder(context, CHANNEL_SERVICE)
            .setSmallIcon(R.drawable.ic_notification)
            .setContentTitle("希儿")
            .setContentText("正在监听 BetterGI 事件")
            .setContentIntent(pi)
            .setOngoing(true)
            .setPriority(NotificationCompat.PRIORITY_LOW)
            .addAction(0, "听我说", listen)
            .addAction(0, "状态", status)
            .build()
    }

    @SuppressLint("MissingPermission")
    private val lastNotified = java.util.concurrent.ConcurrentHashMap<String, Long>()

    private fun prefsQuietOn(context: Context) = context.getSharedPreferences("seele", Context.MODE_PRIVATE).getBoolean("quiet_enabled", true)
    private fun prefsQuietStart(context: Context) = context.getSharedPreferences("seele", Context.MODE_PRIVATE).getString("quiet_start", "23:00") ?: "23:00"
    private fun prefsQuietEnd(context: Context) = context.getSharedPreferences("seele", Context.MODE_PRIVATE).getString("quiet_end", "08:00") ?: "08:00"
    private fun inQuiet(start: String, end: String): Boolean {
        return runCatching {
            val f = java.text.SimpleDateFormat("HH:mm", java.util.Locale.US)
            val n = f.format(java.util.Date())
            if (start <= end) n >= start && n < end else (n >= start || n < end)
        }.getOrDefault(false)
    }

    fun showEvent(context: Context, event: SeeleEvent) {
        val high = event.priority == "high" ||
            event.event.contains("error", true) ||
            event.event.contains("cancel", true)
        val channel = if (high) CHANNEL_HIGH else CHANNEL_NORMAL
        val now = System.currentTimeMillis()
        if (!high && now - (lastNotified[event.event] ?: 0L) < 10 * 60 * 1000L) return
        lastNotified[event.event] = now
        val intent = Intent(context, MainActivity::class.java)
            .putExtra("focusEventId", event.id)
            .putExtra("focusEvent", event.event)
        val pi = PendingIntent.getActivity(
            context, 10000 + event.id, intent,
            PendingIntent.FLAG_UPDATE_CURRENT or PendingIntent.FLAG_IMMUTABLE
        )
        val builder = NotificationCompat.Builder(context, channel)
            .setSmallIcon(R.drawable.ic_notification)
            .setContentTitle(event.event)
            .setContentText(event.message)
            .setStyle(NotificationCompat.BigTextStyle().bigText(event.message))
            .setContentIntent(pi)
            .setAutoCancel(true)
            .setSilent(WakeBus.quiet)
            .setPriority(if (high) NotificationCompat.PRIORITY_HIGH else NotificationCompat.PRIORITY_DEFAULT)
        if (high) builder.setVibrate(longArrayOf(120, 80, 120))
        val qStart = prefsQuietStart(context); val qEnd = prefsQuietEnd(context)
        if (prefsQuietOn(context) && inQuiet(qStart, qEnd)) builder.setSilent(true)
        NotificationManagerCompat.from(context).notify(10000 + event.id, builder.build())
    }

    @SuppressLint("MissingPermission")
    fun showMihoyoExpired(context: Context) {
        val intent = Intent(context, MainActivity::class.java)
        val pi = PendingIntent.getActivity(
            context, 20001, intent,
            PendingIntent.FLAG_UPDATE_CURRENT or PendingIntent.FLAG_IMMUTABLE
        )
        val builder = NotificationCompat.Builder(context, CHANNEL_HIGH)
            .setSmallIcon(R.drawable.ic_notification)
            .setContentTitle("米游社登录已失效")
            .setContentText("树脂/委托便笺无法读取，点开重新扫码")
            .setStyle(
                NotificationCompat.BigTextStyle()
                    .bigText("米游社登录已失效，树脂/委托便笺无法读取。点开设置重新扫码。")
            )
            .setContentIntent(pi)
            .setAutoCancel(true)
            .setSilent(WakeBus.quiet)
            .setVibrate(longArrayOf(120, 80, 120))
            .setPriority(NotificationCompat.PRIORITY_HIGH)
        NotificationManagerCompat.from(context).notify(20001, builder.build())
    }
}
