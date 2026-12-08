package com.seele.agest

import android.content.BroadcastReceiver
import android.content.Context
import android.content.Intent
import androidx.core.content.ContextCompat

class BootReceiver : BroadcastReceiver() {
    override fun onReceive(context: Context, intent: Intent) {
        if (intent.action == Intent.ACTION_BOOT_COMPLETED) {
            ReminderCenter.rescheduleAll(context)
            // 音量跟随系统，不再强制覆盖
            ContextCompat.startForegroundService(
                context,
                Intent(context, AssistantService::class.java)
            )
        }
    }
}
