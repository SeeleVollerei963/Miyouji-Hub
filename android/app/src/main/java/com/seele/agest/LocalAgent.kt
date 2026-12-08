package com.seele.agest

/** P0 阶段的本地意图回复；DeepSeek Agent 接入后替换成模型回复。 */
object LocalAgent {
    fun reply(text: String): String {
        val t = text.trim()
        return when {
            t.contains("一条龙") || t.contains("开始") ->
                "收到，一条龙。BetterGI 控制接口还没接，我先记下。"
            t.contains("停") || t.contains("取消") ->
                "好，先停下。"
            t.contains("累") || t.contains("休息") ->
                "那就休息一下吧，我守着你。"
            t.contains("做哪件事") || t.contains("做什么") ->
                "先挑一件最想做的，我陪你。"
            t.contains("树脂") ->
                "树脂我记着，等你想清体力的时候提醒你。"
            t.contains("希儿") ->
                "我在。"
            t.contains("你好") ->
                "你好呀。"
            t.isBlank() ->
                "我没听清，再说一次？"
            else ->
                "我听到了：$t"
        }
    }
}
