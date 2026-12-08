package com.seele.agest

import android.Manifest
import android.content.Context
import android.content.pm.PackageManager
import android.net.wifi.WifiManager
import androidx.core.content.ContextCompat

/** 只读取当前 Wi-Fi 名称，用于判断是否在家里网络；不扫描附近网络。 */
object WifiInfo {

    fun currentSsid(context: Context): String? {
        if (ContextCompat.checkSelfPermission(context, Manifest.permission.ACCESS_FINE_LOCATION) !=
            PackageManager.PERMISSION_GRANTED
        ) return null
        return runCatching {
            val wm = context.applicationContext.getSystemService(WifiManager::class.java) ?: return null
            @Suppress("DEPRECATION")
            val raw = wm.connectionInfo?.ssid ?: return null
            val ssid = raw.trim().trim('"')
            if (ssid.isBlank() || ssid == "<unknown ssid>") null else ssid
        }.getOrNull()
    }
}
