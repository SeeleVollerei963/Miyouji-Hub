package com.seele.agest

import android.content.Context
import org.json.JSONArray
import org.json.JSONObject

/**
 * 本机多轮会话记忆：
 * - 最近 6 轮（12 条 user/assistant 消息）
 * - 存 SharedPreferences，重启后还在
 */
class ConversationMemory(context: Context) {

    private val sp = context.applicationContext.getSharedPreferences("seele", Context.MODE_PRIVATE)
    private val key = "agent_history_v1"
    private val maxMessages = 12
    private val ttlMs = 30 * 60 * 1000L

    @Synchronized
    fun snapshot(): List<ConversationTurn> {
        val raw = sp.getString(key, "") ?: return emptyList()
        if (raw.isBlank()) return emptyList()
        return runCatching {
            val arr = JSONArray(raw)
            val out = ArrayList<ConversationTurn>(arr.length())
            val now = System.currentTimeMillis()
            for (i in 0 until arr.length()) {
                val o = arr.getJSONObject(i)
                val role = o.optString("role")
                val content = o.optString("content")
                val at = o.optLong("at", 0L)
                if (at > 0L && now - at > ttlMs) continue
                if ((role == "user" || role == "assistant") && content.isNotBlank()) {
                    out.add(ConversationTurn(role, content))
                }
            }
            out
        }.getOrDefault(emptyList())
    }

    @Synchronized
    fun addUser(text: String) = append("user", text)

    @Synchronized
    fun addAssistant(text: String) = append("assistant", text)

    @Synchronized
    fun clear() {
        sp.edit().remove(key).apply()
    }

    private fun append(role: String, text: String) {
        val clean = text.trim()
        if (clean.isBlank()) return
        val list = snapshot().toMutableList()
        list.add(ConversationTurn(role, clean))
        while (list.size > maxMessages) list.removeAt(0)
        val arr = JSONArray()
        for (t in list) {
            arr.put(
                JSONObject()
                    .put("role", t.role)
                    .put("content", t.content)
                    .put("at", System.currentTimeMillis())
            )
        }
        sp.edit().putString(key, arr.toString()).apply()
    }
}
