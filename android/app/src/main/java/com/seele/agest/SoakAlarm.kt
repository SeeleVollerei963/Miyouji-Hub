package com.seele.agest

import android.app.AlarmManager
import android.app.PendingIntent
import android.content.BroadcastReceiver
import android.content.Context
import android.content.Intent
import android.os.Build
import androidx.core.content.ContextCompat

/**
 * 每 15 分钟一次的精确定时心跳。
 *
 * 华为/EMUI 在深度待机时会冻结普通协程，即使前台服务持有 wake lock。
 * setExactAndAllowWhileIdle 能让进程在 Doze 中被短暂唤醒，至少把
 * soak 心跳写下来，并在进程被回收时把 AssistantService 拉起来。
 */
object SoakAlarm {
    const val ACTION = "com.seele.agest.SOAK_ALARM"
    private const val REQUEST = 8801
    private const val INTERVAL_MS = 15 * 60 * 1000L

    fun schedule(context: Context) {
        val am = context.getSystemService(AlarmManager::class.java) ?: return
        val at = System.currentTimeMillis() + INTERVAL_MS
        runCatching {
            val pi = pending(context)
            if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.LOLLIPOP) {
                // AlarmClock is never deferred by Doze/OEM idle; needed for 24h heartbeat.
                am.setAlarmClock(AlarmManager.AlarmClockInfo(at, pi), pi)
            } else if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.M) {
                am.setExactAndAllowWhileIdle(AlarmManager.RTC_WAKEUP, at, pi)
            } else {
                am.setExact(AlarmManager.RTC_WAKEUP, at, pi)
            }
        }.onFailure {
            SoakLog.log("alarm", "schedule failed: ${it.javaClass.simpleName}")
        }
    }

    private fun pending(context: Context): PendingIntent {
        val intent = Intent(context, SoakAlarmReceiver::class.java).setAction(ACTION)
        return PendingIntent.getBroadcast(
            context,
            REQUEST,
            intent,
            PendingIntent.FLAG_UPDATE_CURRENT or PendingIntent.FLAG_IMMUTABLE
        )
    }
}

class SoakAlarmReceiver : BroadcastReceiver() {
    override fun onReceive(context: Context, intent: Intent?) {
        AppContextHolder.init(context)
        SoakLog.log("alarm", "wake")
        SoakAlarm.schedule(context)
        runCatching {
            ContextCompat.startForegroundService(
                context,
                Intent(context, AssistantService::class.java)
            )
        }.onFailure {
            SoakLog.log("alarm", "service start failed: ${it.javaClass.simpleName}")
        }
    }
}
