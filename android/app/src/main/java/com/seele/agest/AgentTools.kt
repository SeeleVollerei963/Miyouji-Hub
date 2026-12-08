package com.seele.agest

import android.app.Activity
import android.app.AlertDialog
import android.util.Log
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.suspendCancellableCoroutine
import kotlinx.coroutines.withContext
import org.json.JSONArray
import org.json.JSONObject
import java.lang.ref.WeakReference
import java.text.SimpleDateFormat
import java.util.Date
import java.util.Locale
import kotlin.coroutines.resume

/**
 * DeepSeek OpenAI-compatible tools.
 * Tool calls are executed on the real app state; dangerous ones ask first.
 */
object AgentTools {
    private var activityRef: WeakReference<MainActivity>? = null

    fun attach(activity: MainActivity) {
        activityRef = WeakReference(activity)
    }

    fun detach(activity: MainActivity) {
        if (activityRef?.get() === activity) activityRef = null
    }

    private fun activity(): MainActivity? = activityRef?.get()

    fun definitions(): JSONArray = JSONArray()
        .put(fn("get_time", "获取当前本地日期、时间和星期。", JSONObject()))
        .put(
            fn(
                "get_device_status",
                "读取手机电量、充电状态、电池温度、网络类型和实时网速。",
                JSONObject()
            )
        )
        .put(
            fn(
                "get_weather",
                "查询城市实时天气；不传城市则用当前设置的城市。",
                JSONObject().put(
                    "properties",
                    JSONObject().put("city", JSONObject().put("type", "string"))
                )
            )
        )
        .put(
            fn(
                "get_events",
                "读取最近事件，例如 BetterGI 一条龙、米游社状态。",
                JSONObject().put(
                    "properties",
                    JSONObject().put("limit", JSONObject().put("type", "integer"))
                )
            )
        )
        .put(fn("get_game_profile", "读取本地缓存的米游社账号、树脂、委托、派遣信息。", JSONObject()))
        .put(
            fn(
                "set_reminder",
                "创建提醒。危险操作，会先向用户二次确认。",
                JSONObject()
                    .put("properties", JSONObject()
                        .put("minutes", JSONObject().put("type", "integer"))
                        .put("text", JSONObject().put("type", "string")))
                    .put("required", JSONArray().put("minutes").put("text"))
            )
        )
        .put(
            fn(
                "set_scene",
                "切换场景或专注模式。scene 可为 daily/work/game/sleep/focus；focus 可带 minutes。危险操作，会先确认。",
                JSONObject()
                    .put("properties", JSONObject()
                        .put("scene", JSONObject().put("type", "string"))
                        .put("minutes", JSONObject().put("type", "integer")))
                    .put("required", JSONArray().put("scene"))
            )
        )
        .put(
            fn(
                "remember",
                "把用户明确要求记住的信息写入本地记忆。",
                JSONObject()
                    .put("properties", JSONObject().put("text", JSONObject().put("type", "string")))
                    .put("required", JSONArray().put("text"))
            )
        )
        .put(
            fn(
                "search_memory",
                "按关键词检索本地长期记忆和用户画像，返回最相关的摘要。",
                JSONObject()
                    .put("properties", JSONObject().put("query", JSONObject().put("type", "string")))
                    .put("required", JSONArray().put("query"))
            )
        )
        .put(
            fn(
                "search_game_kb",
                "检索本地原神小型知识库（角色、武器、圣遗物、配队规则）。",
                JSONObject()
                    .put("properties", JSONObject().put("query", JSONObject().put("type", "string")))
                    .put("required", JSONArray().put("query"))
            )
        )

    private fun fn(name: String, description: String, parameters: JSONObject): JSONObject =
        JSONObject()
            .put("type", "function")
            .put(
                "function",
                JSONObject()
                    .put("name", name)
                    .put("description", description)
                    .put("parameters", parameters.put("type", "object"))
            )

    suspend fun execute(name: String, args: JSONObject): String {
        val a = activity() ?: return err("App 不在前台")
        val prefs = Prefs(a)
        return try {
            when (name) {
                "get_time" -> JSONObject()
                    .put("ok", true)
                    .put(
                        "now",
                        SimpleDateFormat("yyyy-MM-dd HH:mm:ss EEEE", Locale.CHINA).format(Date())
                    )
                    .toString()

                "get_device_status" -> {
                    val s = DeviceStatus.snapshot(a)
                    JSONObject()
                        .put("ok", true)
                        .put("battery", s.battery)
                        .put("charging", s.charging)
                        .put("temp_c", s.tempC)
                        .put("network", s.network)
                        .toString()
                }

                "get_weather" -> {
                    val city = args.optString("city").ifBlank { prefs.weatherCity }
                    val r = Weather.fetch(city).getOrNull()
                    if (r == null) err("天气查询失败") else JSONObject()
                        .put("ok", true)
                        .put("city", r.city)
                        .put("desc", r.desc)
                        .put("temp", r.temp)
                        .put("feels", r.feels)
                        .put("high", r.high)
                        .put("low", r.low)
                        .put("humidity", r.humidity)
                        .toString()
                }

                "get_events" -> {
                    val limit = args.optInt("limit", 5).coerceIn(1, 20)
                    val arr = JSONArray()
                    EventRepository.events.value.take(limit).forEach { e ->
                        arr.put(JSONObject().put("event", e.event).put("message", e.message).put("priority", e.priority))
                    }
                    JSONObject().put("ok", true).put("events", arr).toString()
                }

                "get_game_profile" -> {
                    val cache = JSONObject()
                        .put("uid", prefs.mihoyoUid)
                        .put("server", prefs.mihoyoServer)
                        .put("note", prefs.mihoyoNote)
                        .put("roster", prefs.mihoyoRoster)
                    val cookie = prefs.mihoyoCookie.trim()
                    if (cookie.isBlank()) {
                        return cache.put("ok", true).put("source", "cache")
                            .put("warning", "未登录米游社，只能读缓存").toString()
                    }
                    val deviceId = prefs.mihoyoDeviceId.ifBlank {
                        java.util.UUID.randomUUID().toString().also { prefs.mihoyoDeviceId = it }
                    }
                    val live = MihoyoClient().fetchDailyNote(
                        cookie,
                        prefs.mihoyoUid,
                        MihoyoClient.normalizeServer(prefs.mihoyoServer, prefs.mihoyoUid),
                        deviceId
                    )
                    live.fold(
                        onSuccess = { n ->
                            val text = "树脂 ${n.resin}/${n.maxResin}，委托 ${n.taskDone}/${n.taskTotal}，派遣 ${n.expeditionDone}/${n.expeditionTotal}"
                            prefs.mihoyoNote = text
                            prefs.mihoyoCookieExpired = false
                            JSONObject()
                                .put("ok", true)
                                .put("source", "live")
                                .put("resin", n.resin)
                                .put("max_resin", n.maxResin)
                                .put("task_done", n.taskDone)
                                .put("task_total", n.taskTotal)
                                .put("expedition_done", n.expeditionDone)
                                .put("expedition_total", n.expeditionTotal)
                                .put("uid", prefs.mihoyoUid)
                                .put("note", text)
                                .toString()
                        },
                        onFailure = { e ->
                            cache.put("ok", true).put("source", "cache")
                                .put("warning", e.message ?: "实时读取失败").toString()
                        }
                    )
                }

                "set_reminder" -> {
                    val minutes = args.optInt("minutes", 0).coerceIn(1, 24 * 60)
                    val text = args.optString("text").ifBlank { "提醒" }
                    if (!confirm("创建提醒", "${minutes} 分钟后：$text")) return denied()
                    ReminderCenter.add(a, System.currentTimeMillis() + minutes * 60_000L, text)
                    JSONObject().put("ok", true).put("message", "已创建提醒").toString()
                }

                "set_scene" -> {
                    val scene = args.optString("scene").lowercase(Locale.US)
                    val minutes = args.optInt("minutes", 25).coerceIn(1, 180)
                    if (!confirm("切换场景", if (scene == "focus") "专注 $minutes 分钟" else "切换到 $scene")) {
                        return denied()
                    }
                    withContext(Dispatchers.Main) { a.applyAgentScene(scene, minutes) }
                    JSONObject().put("ok", true).put("message", "已切换到 $scene").toString()
                }

                "remember" -> {
                    val text = args.optString("text").trim()
                    if (text.isBlank()) return err("内容为空")
                    val id = MemoryStore.get(a).remember(text, "explicit", "")
                    if (id > 0L) JSONObject().put("ok", true).put("message", "已记住").toString()
                    else err("记忆写入失败")
                }

                "search_memory" -> JSONObject()
                    .put("ok", true)
                    .put("memory", LocalMemory.prompt(a, args.optString("query")))
                    .toString()

                "search_game_kb" -> {
                    val query = args.optString("query").ifBlank { args.optString("text") }
                    val hits = GenshinKnowledge.search(query, 5)
                    val arr = JSONArray()
                    hits.forEach { e ->
                        arr.put(
                            JSONObject()
                                .put("category", e.category)
                                .put("title", e.title)
                                .put("content", e.body)
                        )
                    }
                    JSONObject().put("ok", true).put("results", arr).toString()
                }

                else -> err("未知工具：$name")
            }
        } catch (e: Throwable) {
            Log.e("SeeleAgest", "tool $name failed: ${e.message}", e)
            err(e.message ?: "工具执行失败")
        }
    }

    private fun err(msg: String): String = JSONObject().put("ok", false).put("error", msg).toString()

    private fun denied(): String = JSONObject().put("ok", false).put("error", "用户取消").toString()

    private suspend fun confirm(title: String, detail: String): Boolean = withContext(Dispatchers.Main) {
        val a = activity() ?: return@withContext false
        suspendCancellableCoroutine { cont ->
            val dialog = AlertDialog.Builder(a)
                .setTitle("需要确认")
                .setMessage("$title\n$detail")
                .setPositiveButton("允许") { _, _ -> if (cont.isActive) cont.resume(true) }
                .setNegativeButton("取消") { _, _ -> if (cont.isActive) cont.resume(false) }
                .setOnCancelListener { if (cont.isActive) cont.resume(false) }
                .create()
            dialog.show()
            cont.invokeOnCancellation { runCatching { dialog.dismiss() } }
        }
    }
}
