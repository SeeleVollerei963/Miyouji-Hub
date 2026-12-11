package com.seele.agest

import android.content.Context
import android.content.Intent
import android.content.IntentFilter
import android.net.ConnectivityManager
import android.net.NetworkCapabilities
import android.net.TrafficStats
import android.os.BatteryManager
import java.util.Locale

/** 本机状态：电量、电池温度、网络。异常只提示，不打断正在进行的对话。 */
object DeviceStatus {

    data class Snapshot(
        val battery: Int,
        val charging: Boolean,
        val full: Boolean,
        val tempC: Float,
        val network: String,
        val online: Boolean
    )

    private const val COOLDOWN_MS = 30 * 60 * 1000L

    fun snapshot(context: Context): Snapshot {
        var level = -1
        var scale = 100
        var status = -1
        var temp = 0
        runCatching {
            val filter = IntentFilter(Intent.ACTION_BATTERY_CHANGED)
            @Suppress("DEPRECATION")
            val intent = context.registerReceiver(null, filter)
            if (intent != null) {
                level = intent.getIntExtra(BatteryManager.EXTRA_LEVEL, -1)
                scale = intent.getIntExtra(BatteryManager.EXTRA_SCALE, 100)
                status = intent.getIntExtra(BatteryManager.EXTRA_STATUS, -1)
                temp = intent.getIntExtra(BatteryManager.EXTRA_TEMPERATURE, 0)
            }
        }
        val pct = if (level >= 0 && scale > 0) level * 100 / scale else -1
        val charging = status == BatteryManager.BATTERY_STATUS_CHARGING ||
            status == BatteryManager.BATTERY_STATUS_FULL

        var online = false
        var network = "离线"
        runCatching {
            val cm = context.getSystemService(ConnectivityManager::class.java)
            val caps = cm?.activeNetwork?.let { cm.getNetworkCapabilities(it) }
            online = caps?.hasCapability(NetworkCapabilities.NET_CAPABILITY_INTERNET) == true
            network = when {
                caps == null -> "离线"
                caps.hasTransport(NetworkCapabilities.TRANSPORT_WIFI) -> "Wi-Fi"
                caps.hasTransport(NetworkCapabilities.TRANSPORT_CELLULAR) -> "移动网络"
                caps.hasTransport(NetworkCapabilities.TRANSPORT_ETHERNET) -> "以太网"
                online -> "已联网"
                else -> "离线"
            }
        }
        val full = status == BatteryManager.BATTERY_STATUS_FULL
        return Snapshot(pct, charging, full, temp / 10f, network, online)
    }

    fun summary(context: Context): String {
        val s = snapshot(context)
        val battery = if (s.battery >= 0) "${s.battery}%" else "未知"
        val temp = if (s.tempC > 0f) String.format(Locale.US, "%.0f°C", s.tempC) else "--"
        val net = if (!s.online) "断网" else s.network
        return "电量 $battery · 电池 $temp · $net"
    }

    /** 菜单一行放得下的短版本。 */
    fun speakable(context: Context): String {
        val s = snapshot(context)
        val battery = if (s.battery >= 0) "电量 ${s.battery}%" else "电量读不到"
        val temp = if (s.tempC > 0f) {
            String.format(Locale.US, "电池温度 %.0f 度", s.tempC)
        } else {
            "温度读不到"
        }
        val net = if (s.online) "网络是${s.network}" else "现在没有网络"
        return "$battery，$temp，$net。"
    }

    data class Speed(val down: String, val up: String)

    private var lastRx = -1L
    private var lastTx = -1L
    private var lastSpeedAt = 0L

    @Synchronized
    fun speed(): Speed {
        val rx = TrafficStats.getTotalRxBytes()
        val tx = TrafficStats.getTotalTxBytes()
        val now = System.currentTimeMillis()
        if (rx < 0 || tx < 0) return Speed("--", "--")
        if (lastRx < 0 || lastSpeedAt == 0L) {
            lastRx = rx
            lastTx = tx
            lastSpeedAt = now
            return Speed("--", "--")
        }
        val dt = (now - lastSpeedAt).coerceAtLeast(1L)
        val down = (rx - lastRx).coerceAtLeast(0L) * 1000L / dt
        val up = (tx - lastTx).coerceAtLeast(0L) * 1000L / dt
        lastRx = rx
        lastTx = tx
        lastSpeedAt = now
        return Speed(rate(down), rate(up))
    }

    private fun rate(bytesPerSecond: Long): String = when {
        bytesPerSecond >= 1024 * 1024 -> String.format(Locale.US, "%.1fM/s", bytesPerSecond / 1048576.0)
        bytesPerSecond >= 1024 -> String.format(Locale.US, "%.0fK/s", bytesPerSecond / 1024.0)
        else -> "${bytesPerSecond}B/s"
    }

    /** 返回本轮新产生的异常提示，同时写入事件流并推送通知。 */
    fun check(context: Context, prefs: Prefs): List<String> {
        val s = snapshot(context)
        val now = System.currentTimeMillis()
        val alerts = mutableListOf<String>()

        if (s.battery in 0..20 && !s.charging && now - prefs.deviceAlertBatteryAt > COOLDOWN_MS) {
            prefs.deviceAlertBatteryAt = now
            alerts += "电量不足啦，快去插上充电器！（剩 ${s.battery}%）"
        }
        if (s.tempC >= 45f && now - prefs.deviceAlertTempAt > COOLDOWN_MS) {
            prefs.deviceAlertTempAt = now
            alerts += String.format(Locale.US, "机身有点热（%.0f°C），先歇一会儿吧。", s.tempC)
        }
        if (!s.online && now - prefs.deviceAlertNetAt > COOLDOWN_MS) {
            prefs.deviceAlertNetAt = now
            alerts += "网络断开了，暂时连不上电脑中枢和米游社。"
        }
        if (s.online && prefs.deviceAlertNetAt != 0L) prefs.deviceAlertNetAt = 0L
        return alerts
    }

    fun publish(context: Context, alerts: List<String>) {
        alerts.forEachIndexed { index, text ->
            val kind = when {
                text.contains("电量") -> "device.battery"
                text.contains("热") -> "device.temp"
                else -> "device.network"
            }
            val event = SeeleEvent(
                id = -(System.currentTimeMillis() / 1000).toInt() - index,
                event = kind,
                message = text,
                receivedAt = java.text.SimpleDateFormat(
                    "yyyy-MM-dd HH:mm:ss",
                    Locale.getDefault()
                ).format(java.util.Date()),
                screenshotUrl = null,
                screenshotQuality = null,
                priority = "normal"
            )
            EventRepository.add(listOf(event))
            NotificationHelper.showEvent(context, event)
        }
    }
}

/** 进程内可见的前台状态，供 AssistantService 决定要不要弹通知。 */
object AppState {
    @Volatile
    var foreground: Boolean = false

    /** 主界面注册的"强制解锁"回调；中枢下发 unlock_phone 时调用。 */
    @Volatile
    var kioskUnlockRequest: (() -> Unit)? = null
}
