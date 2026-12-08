package com.seele.agest

data class ConversationTurn(
    val role: String,
    val content: String
)

data class AgentContext(
    val scene: String = "terminal",
    val recentEvents: List<String> = emptyList(),
    val screenshotSummary: String? = null,
    val history: List<ConversationTurn> = emptyList(),
    val memory: String = "",
    val knowledge: String = "",
    val character: String = "seele"
)

data class AgentReply(
    val text: String,
    val mood: String = "SPEAK",
    val source: String = "mock"
)

interface AgentEngine {
    val isConfigured: Boolean
    suspend fun reply(input: String, context: AgentContext = AgentContext()): AgentReply
    fun shutdown()
}
