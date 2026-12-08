package com.seele.agest

/** 未填 DeepSeek Key 时的本地兜底，不联网。 */
class MockAgentEngine : AgentEngine {
    override val isConfigured: Boolean = false

    override suspend fun reply(input: String, context: AgentContext): AgentReply {
        val previous = context.history.lastOrNull { it.role == "assistant" }?.content
        if (previous != null && (input.contains("刚才") || input.contains("上一句"))) {
            return AgentReply(
                text = "你刚才听到的是：$previous",
                mood = "SPEAK",
                source = "mock-memory"
            )
        }
        val text = LocalAgent.reply(input)
        val mood = when {
            text.contains("完成了") -> "HAPPY"
            text.contains("出错") -> "ANNOYED"
            text.contains("休息") -> "THINK"
            else -> "SPEAK"
        }
        return AgentReply(text = text, mood = mood, source = "mock")
    }

    override fun shutdown() = Unit
}
