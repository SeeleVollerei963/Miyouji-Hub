package com.seele.agest

/**
 * 甘肃天水方言的轻量归一化。
 *
 * Whisper 对带天水口音的普通话，常把方言词直接写成同音字，或者写成普通话的近音词。
 * 这里只处理“高价值、低歧义”的词，把方言词换成标准说法，方便后面的意图解析和知识库检索。
 * 不做音系级替换（例如把所有 zh/ch/sh 改成 z/c/s），避免把正常普通话改坏。
 */
object TianshuiDialect {

    private val PHRASES = listOf(
        // 方位/疑问
        "阿达" to "哪里",
        "阿答" to "哪里",
        "啊达" to "哪里",
        "制达" to "这里",
        "之达" to "这里",
        "务达" to "那里",
        "雾达" to "那里",
        "兀达" to "那里",
        "组啥" to "做什么",
        "咋么" to "怎么",
        "咋个" to "怎么",
        // 动作/状态
        "咥" to "吃",
        "嫑" to "不要",
        "谝闲传" to "聊天",
        "谝传" to "聊天",
        "尕" to "小",
        "攒劲" to "厉害",
        "攒净" to "厉害",
        "撩咂" to "好",
        "聊咋" to "好",
        "么麻达" to "没问题",
        "没麻达" to "没问题",
        // 时间
        "夜来" to "昨天",
        "夜里个" to "昨天",
        "今个" to "今天",
        "明个" to "明天",
        "后个" to "后天",
        "前个" to "前天",
        // 天水地名/吃食的常见误写
        "天谁" to "天水",
        "麦积三" to "麦积山",
        "伏西庙" to "伏羲庙",
        "南郭四" to "南郭寺",
        "瓜瓜" to "呱呱",
        "猪油合" to "猪油盒"
    )

    fun fix(raw: String): String {
        if (raw.isBlank()) return raw
        var s = raw
        PHRASES.forEach { (wrong, right) -> s = s.replace(wrong, right) }
        return s
    }
}
