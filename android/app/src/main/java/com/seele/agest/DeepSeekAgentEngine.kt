package com.seele.agest

import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.withContext
import okhttp3.MediaType.Companion.toMediaType
import okhttp3.OkHttpClient
import okhttp3.Request
import okhttp3.RequestBody.Companion.toRequestBody
import org.json.JSONArray
import org.json.JSONObject
import java.util.concurrent.TimeUnit

/**
 * DeepSeek OpenAI-compatible function calling.
 * Model tool_calls -> AgentTools.execute -> tool result back to model -> final text.
 */
class DeepSeekAgentEngine(
    private val apiKey: String,
    private val model: String = Prefs.DEFAULT_AGENT_MODEL,
    private val baseUrl: String = Prefs.DEFAULT_AGENT_BASE,
    private val fallback: AgentEngine = MockAgentEngine()
) : AgentEngine {

    override val isConfigured: Boolean = apiKey.isNotBlank()

    private val client = OkHttpClient.Builder()
        .connectTimeout(8, TimeUnit.SECONDS)
        .readTimeout(45, TimeUnit.SECONDS)
        .writeTimeout(20, TimeUnit.SECONDS)
        .build()

    override suspend fun reply(input: String, context: AgentContext): AgentReply {
        if (!isConfigured) return fallback.reply(input, context).copy(source = "mock-no-key")
        return withContext(Dispatchers.IO) {
            runCatching { replyWithTools(input, context) }.getOrElse {
                runCatching { replyWithTools(input, context) }.getOrElse { e ->
                    AgentReply(
                        text = "刚才没连上，再说一次好吗？",
                        mood = "THINK",
                        source = "error:${e.message ?: "unknown"}"
                    )
                }
            }
        }
    }

    suspend fun replyStream(
        input: String,
        context: AgentContext,
        onDelta: (String) -> Unit
    ): AgentReply {
        val reply = reply(input, context)
        onDelta(reply.text)
        return reply
    }

    private suspend fun replyWithTools(input: String, context: AgentContext): AgentReply {
        val messages = JSONArray()
            .put(JSONObject().put("role", "system").put("content", buildSystemPrompt(context)))
        context.history.takeLast(16).forEach { turn ->
            if (turn.content.isNotBlank()) {
                messages.put(JSONObject().put("role", turn.role).put("content", turn.content))
            }
        }
        messages.put(JSONObject().put("role", "user").put("content", input))

        var lastText = ""
        repeat(4) {
            val body = JSONObject()
                .put("model", model)
                .put("messages", messages)
                .put("tools", AgentTools.definitions())
                .put("tool_choice", "auto")
                .put("temperature", 0.5)
                .put("max_tokens", 800)
                .put("stream", false)
                .toString()
            val req = Request.Builder()
                .url("${baseUrl.trimEnd('/')}/chat/completions")
                .header("Authorization", "Bearer ${apiKey.trim()}")
                .post(body.toRequestBody("application/json; charset=utf-8".toMediaType()))
                .build()
            val root = client.newCall(req).execute().use { resp ->
                if (!resp.isSuccessful) throw IllegalStateException("HTTP ${resp.code}")
                JSONObject(resp.body?.string() ?: throw IllegalStateException("empty"))
            }
            val message = root.optJSONArray("choices")
                ?.optJSONObject(0)
                ?.optJSONObject("message")
                ?: throw IllegalStateException("no message")
            val content = message.optString("content").trim()
            val calls = message.optJSONArray("tool_calls")
            if (calls == null || calls.length() == 0) {
                if (content.isBlank()) throw IllegalStateException("empty reply")
                lastText = content
                return AgentReply(text = content, mood = moodFor(content), source = "deepseek:$model")
            }
            val assistant = JSONObject()
                .put("role", "assistant")
                .put("content", if (content.isBlank()) JSONObject.NULL else content)
                .put("tool_calls", calls)
            messages.put(assistant)
            for (i in 0 until calls.length()) {
                val call = calls.optJSONObject(i) ?: continue
                val id = call.optString("id")
                val fn = call.optJSONObject("function") ?: continue
                val name = fn.optString("name")
                val args = runCatching { JSONObject(fn.optString("arguments")) }
                    .getOrDefault(JSONObject())
                val result = AgentTools.execute(name, args)
                messages.put(
                    JSONObject()
                        .put("role", "tool")
                        .put("tool_call_id", id)
                        .put("content", result)
                )
                if (name == "set_reminder" || name == "set_scene") {
                    // 工具已完成用户二次确认；让模型基于结果继续总结。
                    lastText = content
                }
            }
        }
        return AgentReply(
            text = lastText.ifBlank { "工具调用次数过多，先停在这里。" },
            mood = "SPEAK",
            source = "deepseek:$model"
        )
    }

    private fun buildSystemPrompt(context: AgentContext): String {
        val events = context.recentEvents
            .take(5)
            .joinToString("\n") { "- $it" }
            .ifBlank { "- 暂无" }
        val base = if (context.character == "elysia") {
            ElysiaPersona.systemPrompt(context.scene, events)
        } else {
            SeelePersona.systemPrompt(context.scene, events)
        }
        val memory = if (context.memory.isNotBlank()) "\n\n${context.memory}" else ""
        val knowledge = if (context.knowledge.isNotBlank()) "\n\n${context.knowledge}" else ""
        return base + memory + knowledge + """

你现在可以使用工具。规则：
- 用户问时间、设备、天气、事件、游戏资料时，先调用对应查询工具，不要凭记忆回答。
- 用户要提醒、切场景/专注、记忆、推送通知时，调用对应工具；危险工具会自动让用户确认。
- 用户问原神角色/武器/圣遗物/配队时，优先用下面注入的本地资料库；资料没覆盖再调用 search_game_kb，不要凭空编造数值。
- 记忆里没有的偏好不要假装知道；不确定就说不记得，并可以问一句。
- 工具返回后，用角色口吻简短总结结果。
"""
    }

    private fun moodFor(text: String): String = when {
        text.contains("完成") || text.contains("辛苦") -> "HAPPY"
        text.contains("出错") || text.contains("失败") -> "ANNOYED"
        text.contains("等一下") || text.contains("想想") -> "THINK"
        else -> "SPEAK"
    }

    override fun shutdown() {
        runCatching { client.dispatcher.executorService.shutdown() }
        Thread {
            runCatching { client.connectionPool.evictAll() }
        }.apply { isDaemon = true }.start()
        runCatching { fallback.shutdown() }
    }
}
