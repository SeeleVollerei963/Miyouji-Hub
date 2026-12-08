package com.seele.agest

import android.app.AlarmManager
import android.app.PendingIntent
import android.content.BroadcastReceiver
import android.content.Context
import android.content.Intent
import org.json.JSONArray
import org.json.JSONObject
import java.text.SimpleDateFormat
import java.util.Date
import java.util.Locale

/** 本地日程提醒：AlarmManager 精确闹钟 + 通知 + 事件流，重启后自动恢复。 */
object ReminderCenter {

    data class Item(val id: Int, val at: Long, val text: String)

    private const val SP = "seele_reminders"
    private const val KEY = "items"
    private const val ACTION = "com.seele.agest.REMINDER"

    fun list(context: Context): List<Item> {
        val raw = context.getSharedPreferences(SP, Context.MODE_PRIVATE)
            .getString(KEY, "[]") ?: "[]"
        return runCatching {
            val arr = JSONArray(raw)
            (0 until arr.length()).mapNotNull { i ->
                val o = arr.optJSONObject(i) ?: return@mapNotNull null
                Item(o.optInt("id"), o.optLong("at"), o.optString("text"))
            }.sortedBy { it.at }
        }.getOrDefault(emptyList())
    }

    fun next(context: Context): Item? =
        list(context).firstOrNull { it.at > System.currentTimeMillis() }

    fun add(context: Context, atMillis: Long, text: String): Item {
        val id = (System.currentTimeMillis() % 100_000_000).toInt()
        val item = Item(id, atMillis, text)
        save(context, list(context) + item)
        schedule(context, item)
        return item
    }

    fun remove(context: Context, id: Int) {
        save(context, list(context).filterNot { it.id == id })
        runCatching {
            val am = context.getSystemService(AlarmManager::class.java) ?: return
            am.cancel(pending(context, Item(id, 0L, "")))
        }
    }

    fun rescheduleAll(context: Context) {
        val now = System.currentTimeMillis()
        val items = list(context).filter { it.at > now }
        save(context, items)
        items.forEach { schedule(context, it) }
    }

    fun format(at: Long): String =
        SimpleDateFormat("MM-dd HH:mm", Locale.getDefault()).format(Date(at))

    private fun save(context: Context, items: List<Item>) {
        val arr = JSONArray()
        items.forEach { item ->
            arr.put(
                JSONObject()
                    .put("id", item.id)
                    .put("at", item.at)
                    .put("text", item.text)
            )
        }
        context.getSharedPreferences(SP, Context.MODE_PRIVATE)
            .edit()
            .putString(KEY, arr.toString())
            .apply()
    }

    private fun pending(context: Context, item: Item): PendingIntent {
        val intent = Intent(context, ReminderReceiver::class.java).apply {
            action = ACTION
            putExtra("id", item.id)
            putExtra("text", item.text)
        }
        return PendingIntent.getBroadcast(
            context,
            item.id,
            intent,
            PendingIntent.FLAG_UPDATE_CURRENT or PendingIntent.FLAG_IMMUTABLE
        )
    }

    private fun schedule(context: Context, item: Item) {
        if (item.at <= System.currentTimeMillis()) return
        runCatching {
            val am = context.getSystemService(AlarmManager::class.java) ?: return
            am.setExactAndAllowWhileIdle(
                AlarmManager.RTC_WAKEUP,
                item.at,
                pending(context, item)
            )
        }
    }
}

class ReminderReceiver : BroadcastReceiver() {
    override fun onReceive(context: Context, intent: Intent) {
        val text = intent.getStringExtra("text").orEmpty().ifBlank { "到点了" }
        val id = intent.getIntExtra("id", 0)
        NotificationHelper.showReminder(context, text)
        val event = SeeleEvent(
            id = -(System.currentTimeMillis() / 1000).toInt(),
            event = "reminder",
            message = text,
            receivedAt = java.text.SimpleDateFormat(
                "yyyy-MM-dd HH:mm:ss",
                java.util.Locale.getDefault()
            ).format(java.util.Date()),
            screenshotUrl = null,
            screenshotQuality = null,
            priority = "high"
        )
        EventRepository.add(listOf(event))
        if (id != 0) ReminderCenter.remove(context, id)
    }
}
