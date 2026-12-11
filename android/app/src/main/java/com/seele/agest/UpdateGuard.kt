package com.seele.agest

import android.app.Activity
import android.app.AlertDialog
import android.content.Intent
import android.net.Uri
import android.util.Log
import org.json.JSONObject
import java.net.HttpURLConnection
import java.net.URL
import java.text.SimpleDateFormat
import java.util.Date
import java.util.Locale

/**
 * 版本闸门：拉 version.json，和本机 versionName 比较。
 * - current < minVersion  → 强制弹窗（不可取消），必须升级。
 * - current < latestVersion → 软提示（可稍后），一天最多一次。
 * 拉不到（离线/被墙）时静默跳过，绝不阻塞主界面。
 */
object UpdateGuard {
    private const val TAG = "SeeleAgest"
    private const val VERSION_URL =
        "https://raw.githubusercontent.com/SeeleVollerei963/Miyouji-Hub/main/pc-hub/version.json"
    private const val RELEASES_URL = "https://github.com/SeeleVollerei963/Miyouji-Hub/releases/latest"
    private const val CHECK_GAP_MS = 6 * 60 * 60 * 1000L

    /** 检查结果，供页内状态条使用。 */
    data class Result(
        val kind: Kind,
        val current: String,
        val min: String,
        val latest: String,
        val fromHub: Boolean = false
    )

    enum class Kind { UP_TO_DATE, OPTIONAL, FORCED, OFFLINE }

    /** 用户点「检查更新」时用：无视 6h 节流；给了 onResult 就只回页面，不弹系统框（强制更新仍弹）。 */
    fun checkNow(activity: Activity, onResult: ((Result) -> Unit)? = null) {
        activity.getSharedPreferences("seele", 0).edit().putLong("update_checked_at", 0L).apply()
        checkInternal(activity, onResult)
    }

    /** 打开 Releases 下载页（更新页的「下载最新版」用）。 */
    fun openDownloads(activity: Activity) {
        runCatching { activity.startActivity(Intent(Intent.ACTION_VIEW, Uri.parse(RELEASES_URL))) }
    }

    fun check(activity: Activity) = checkInternal(activity, null)

    private fun checkInternal(activity: Activity, onResult: ((Result) -> Unit)?) {
        val sp = activity.getSharedPreferences("seele", 0)
        val last = sp.getLong("update_checked_at", 0L)
        if (onResult == null && System.currentTimeMillis() - last < CHECK_GAP_MS) return
        Thread {
            val json = runCatching { fetch() }.getOrNull()
            val current = runCatching {
                activity.packageManager.getPackageInfo(activity.packageName, 0).versionName
            }.getOrNull() ?: ""
            if (json == null) {
                // GitHub 不通时用中枢在 hello 里下发的版本（中枢能上网）。
                val hubLatest = activity.getSharedPreferences("seele", 0)
                    .getString("hub_app_latest", "") ?: ""
                val hubMin = activity.getSharedPreferences("seele", 0)
                    .getString("hub_app_min", "") ?: ""
                if (hubLatest.isNotBlank() || hubMin.isNotBlank()) {
                    val needMin = hubMin.isNotBlank() && versionLess(current, hubMin)
                    val needNew = !needMin && hubLatest.isNotBlank() && versionLess(current, hubLatest)
                    val kind = when {
                        needMin -> Kind.FORCED
                        needNew -> Kind.OPTIONAL
                        else -> Kind.UP_TO_DATE
                    }
                    Log.i(TAG, "update check via hub current=$current min=$hubMin latest=$hubLatest kind=$kind")
                    activity.runOnUiThread {
                        if (activity.isFinishing) return@runOnUiThread
                        onResult?.invoke(Result(kind, current, hubMin, hubLatest, fromHub = true))
                        if (kind == Kind.FORCED) {
                            showDialog(activity, current, hubMin, hubLatest, true)
                        }
                    }
                    return@Thread
                }
                activity.runOnUiThread { onResult?.invoke(Result(Kind.OFFLINE, current, "", "")) }
                return@Thread
            }
            sp.edit().putLong("update_checked_at", System.currentTimeMillis()).apply()
            // appMin/appLatest 是「手机端」的策略；minVersion/latestVersion 是中枢自身的，避免把两者混用。
            val minVersion = json.optString("appMinVersion", json.optString("minVersion"))
            val latestVersion = json.optString("appLatestVersion", json.optString("latestVersion"))
            val needMin = versionLess(current, minVersion)
            val needNew = !needMin && versionLess(current, latestVersion)
            Log.i(TAG, "update check current=$current min=$minVersion latest=$latestVersion needMin=$needMin needNew=$needNew")
            val kind = when {
                needMin -> Kind.FORCED
                needNew -> Kind.OPTIONAL
                else -> Kind.UP_TO_DATE
            }
            activity.runOnUiThread {
                if (activity.isFinishing) return@runOnUiThread
                onResult?.invoke(Result(kind, current, minVersion, latestVersion))
                // 强制更新始终弹系统框；可选更新只在「非页内」场景弹。
                if (kind == Kind.FORCED) {
                    showDialog(activity, current, minVersion, latestVersion, true)
                    return@runOnUiThread
                }
                if (kind != Kind.OPTIONAL || onResult != null) return@runOnUiThread
                val lastSoftDay = sp.getString("update_soft_day", "")
                val today = SimpleDateFormat("yyyy-MM-dd", Locale.US).format(Date())
                if (lastSoftDay == today) return@runOnUiThread
                showDialog(activity, current, minVersion, latestVersion, false)
                sp.edit().putString("update_soft_day", today).apply()
            }
        }.start()
    }

    /** 仅调试用：直接弹「必须更新」框，验证 UI 与跳转。 */
    fun showForced(activity: Activity, current: String, target: String) {
        showDialog(activity, current, target, target, true)
    }

    private fun showDialog(activity: Activity, current: String, min: String, latest: String, force: Boolean) {
        val target = if (force) { if (min.isBlank()) latest else min } else latest
        val title = if (force) "需要更新才能继续" else "有新版本可更新"
        val msg = if (force) {
            "当前 $current 已低于最低支持版本 $target，部分功能会不可用。请先安装新版。"
        } else {
            "当前 $current，最新 $target。建议更新以获得修复。"
        }
        val builder = AlertDialog.Builder(activity)
            .setTitle(title)
            .setMessage(msg)
            .setPositiveButton("去下载") { _, _ ->
                runCatching {
                    activity.startActivity(Intent(Intent.ACTION_VIEW, Uri.parse(RELEASES_URL)))
                }
            }
        if (!force) builder.setNegativeButton("稍后", null) else builder.setCancelable(false)
        runCatching { builder.show() }
    }

    private fun fetch(): JSONObject {
        val conn = (URL(VERSION_URL).openConnection() as HttpURLConnection).apply {
            connectTimeout = 8000
            readTimeout = 8000
            requestMethod = "GET"
            setRequestProperty("User-Agent", "SeeleAgest-UpdateCheck")
        }
        try {
            if (conn.responseCode !in 200..299) error("http ${conn.responseCode}")
            return JSONObject(conn.inputStream.bufferedReader().use { it.readText() })
        } finally {
            runCatching { conn.disconnect() }
        }
    }

    /** "1.12.52" < "1.13.0"；缺位按 0 处理，非数字段忽略。 */
    private fun versionLess(a: String, b: String): Boolean {
        if (b.isBlank()) return false
        val pa = a.split('-')[0].split('.').map { it.toIntOrNull() ?: 0 }
        val pb = b.split('-')[0].split('.').map { it.toIntOrNull() ?: 0 }
        for (i in 0 until maxOf(pa.size, pb.size)) {
            val x = pa.getOrElse(i) { 0 }
            val y = pb.getOrElse(i) { 0 }
            if (x != y) return x < y
        }
        return false
    }
}
