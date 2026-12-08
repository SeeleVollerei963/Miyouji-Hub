package com.seele.agest

import android.content.BroadcastReceiver
import android.content.Context
import android.content.Intent

/** 静态插电接收器：进程被杀也能播充电提示；去重在 ChargeNotifier 内按插电事件处理。 */
class ChargeReceiver : BroadcastReceiver() {
    override fun onReceive(context: Context, intent: Intent) {
        when (intent.action) {
            Intent.ACTION_POWER_CONNECTED -> ChargeNotifier.handlePower(context, true)
            Intent.ACTION_POWER_DISCONNECTED -> ChargeNotifier.handlePower(context, false)
        }
    }
}
