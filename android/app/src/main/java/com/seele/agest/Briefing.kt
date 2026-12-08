package com.seele.agest

import android.content.Context
import java.text.SimpleDateFormat
import java.util.Date
import java.util.Locale

/** 晨间/晚间一句话简报。只在对应时段首次显示，不重复打扰。 */
object Briefing {

    data class Period(val key: String, val label: String, val morning: Boolean)

    fun due(context: Context, prefs: Prefs = Prefs(context), now: Date = Date()): Period? {
        val hour = SimpleDateFormat("H", Locale.getDefault()).format(now).toIntOrNull() ?: return null
        val day = SimpleDateFormat("yyyyMMdd", Locale.getDefault()).format(now)
        return when {
            hour in 6..11 && prefs.briefingMorningDate != day ->
                Period("morning", "早上好", true)
            hour in 21..23 && prefs.briefingEveningDate != day ->
                Period("evening", "晚上好", false)
            else -> null
        }
    }

    fun mark(prefs: Prefs, period: Period) {
        val day = SimpleDateFormat("yyyyMMdd", Locale.getDefault()).format(Date())
        if (period.morning) prefs.briefingMorningDate = day else prefs.briefingEveningDate = day
    }

    fun build(context: Context, prefs: Prefs = Prefs(context), period: Period): String {
        val snap = DeviceStatus.snapshot(context)
        val weather = prefs.weatherSummary.ifBlank { prefs.weatherCity }
        val next = ReminderCenter.next(context)
        val reminder = if (next == null) "今天没有待办提醒" else {
            "${ReminderCenter.format(next.at)} 提醒你${next.text}"
        }
        val battery = if (snap.battery >= 0) "电量 ${snap.battery}%" else "电量读不到"
        val net = if (!snap.online) "现在断网" else snap.network
        val resin = prefs.mihoyoNote.takeIf { it.isNotBlank() }?.let { "；$it" } ?: ""
        return if (period.morning) {
            "${period.label}。$weather，$reminder；$battery，$net$resin。"
        } else {
            "${period.label}。今天辛苦了，$reminder；$battery，$net。"
        }
    }
}
