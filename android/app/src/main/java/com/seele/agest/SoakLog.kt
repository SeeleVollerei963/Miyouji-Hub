package com.seele.agest

import android.content.Context
import android.content.Intent
import android.content.IntentFilter
import android.os.BatteryManager
import android.util.Log
import java.io.File
import java.text.SimpleDateFormat
import java.util.Date
import java.util.Locale

/**
 * 24h soak 日志：所有关键状态落到外部私有目录，PC 关机/重启后仍可 adb pull。
 * 路径：/sdcard/Android/data/com.seele.agest/files/soak.log
 */
object SoakLog {
    private const val TAG = "SeeleAgest"
    private const val MAX_BYTES = 2L * 1024 * 1024
    private val lock = Any()
    private val stamp = SimpleDateFormat("yyyy-MM-dd HH:mm:ss.SSS", Locale.US)

    fun log(event: String, detail: String = "") {
        val line = "${stamp.format(Date())} $event ${detail.trim()}"
        runCatching { Log.i(TAG, "soak $line") }
        synchronized(lock) {
            runCatching {
                val f = file()
                if (f.length() > MAX_BYTES) {
                    val old = File(f.parentFile, "soak.log.1")
                    if (old.exists()) old.delete()
                    f.renameTo(old)
                }
                f.appendText(line + "\n")
            }
        }
    }

    fun snapshot(context: Context, note: String = "") {
        runCatching {
            val bm = context.getSystemService(Context.BATTERY_SERVICE) as? BatteryManager
            val level = bm?.getIntProperty(BatteryManager.BATTERY_PROPERTY_CAPACITY) ?: -1
            val charging = context.registerReceiver(
                null,
                IntentFilter(Intent.ACTION_BATTERY_CHANGED)
            )?.getIntExtra(BatteryManager.EXTRA_STATUS, -1)
                ?.let { it == BatteryManager.BATTERY_STATUS_CHARGING || it == BatteryManager.BATTERY_STATUS_FULL }
                ?: false
            val rt = Runtime.getRuntime()
            val usedMb = (rt.totalMemory() - rt.freeMemory()) / (1024 * 1024)
            log(
                "snapshot",
                "battery=$level charging=$charging heapUsedMb=$usedMb " +
                    "bridge=${if (BridgeLink.online) "online" else "offline"} " +
                    "known=${BridgeLink.known} failures=${BridgeLink.failures} $note"
            )
        }.onFailure { log("snapshot_failed", it.javaClass.simpleName + ": " + it.message) }
    }

    fun file(): File {
        val ext = AppContextHolder.get()?.getExternalFilesDir(null)
        return if (ext != null) File(ext, "soak.log") else File("/sdcard/soak.log")
    }
}

/** 轻量全局 Context，供 SoakLog 使用；在 Application/首个 Activity 初始化。 */
object AppContextHolder {
    @Volatile private var app: Context? = null
    fun init(context: Context) { app = context.applicationContext }
    fun get(): Context? = app
}

/** 桥在线状态与指数退避。PC 关机时快速失败、降低轮询与唤醒。 */
object BridgeLink {
    @Volatile var online: Boolean = false
    @Volatile var known: Boolean = false
    @Volatile var failures: Int = 0
    @Volatile var lastOkAt: Long = 0L
    @Volatile var lastFailAt: Long = 0L
    @Volatile var lastError: String = ""

    fun note(ok: Boolean, error: String = "") {
        val before = online
        if (ok) {
            online = true
            known = true
            failures = 0
            lastOkAt = System.currentTimeMillis()
            if (!before) SoakLog.log("bridge", "online")
        } else {
            online = false
            known = true
            failures = (failures + 1).coerceAtMost(8)
            lastFailAt = System.currentTimeMillis()
            lastError = error.take(160)
            if (before || failures == 1) {
                SoakLog.log("bridge", "offline failures=$failures error=$lastError")
            }
        }
    }
}
