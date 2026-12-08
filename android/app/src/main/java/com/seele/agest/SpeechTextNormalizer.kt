package com.seele.agest

/**
 * ASR 后的轻量纠错。
 *
 * 手机端 Vosk / PC 端 Whisper 都会把口音重的“主玩”听成“祝完、煮完、主人、主丸”，
 * 把“星超导”听成“行超导、新超导”。这些错字会直接改变意图，甚至被写进长期记忆，
 * 所以在进入意图解析和 MemoryStore 之前先做一次确定性替换。
 *
 * 只处理“我 + 错词 + 游戏名”这种高置信结构，避免误改正常句子里的“主人”。
 */
object SpeechTextNormalizer {

    private const val GAMES = "原神|星超导|星穹铁道|星穹轨道|崩坏|绝区零|鸣潮|游戏|队伍"

    private val WRONG_MAIN = Regex(
        "我(?:祝完|煮完|主人|主完|主丸|朱完|住完|驻完)(?=$GAMES)"
    )
    private val WRONG_MAIN_SHORT = Regex("(?:^|[，。！？!?；;\\s])主(?:完|丸)(?=$GAMES)")

    /** “可莉的圣遗物”常被听成“可厉害的圣遗物”；只在后面跟角色养成词时纠正。 */
    private val WRONG_KLEE = Regex("可厉害(?=的?(?:圣遗物|遗物|配队|武器|命座|词条|天赋))")

    /** 常见同音/近音错词；只做不会改变正常语义的替换。 */
    private val PHRASES = listOf(
        "行超导" to "星超导",
        "新超导" to "星超导",
        "心超导" to "星超导",
        "星超倒" to "星超导",
        "星超到" to "星超导",
        "星穷铁道" to "星穹铁道",
        "星穹轨道" to "星穹铁道",
        "元神" to "原神",
        "原伸" to "原神",
        "原审" to "原神",
        "原身" to "原神",
        "希尔" to "希儿",
        "牙医" to "芽衣",
        "雷电牙医" to "雷电芽衣",
        "西尔" to "希儿",
        "爱莉希亚" to "爱莉希雅",
        "西儿" to "希儿",
        "喜儿" to "希儿",
        "可丽" to "可莉",
        "剩余物" to "圣遗物",
        "配对" to "配队",
        "名座" to "命座",
        "砖武" to "专武",
        "狄罗克" to "迪卢克",
        "迪洛克" to "迪卢克",
        "迪鲁克" to "迪卢克",
        "狄卢克" to "迪卢克",
        "芙妮娜" to "芙宁娜",
        "芙尼娜" to "芙宁娜",
        "芙宁那" to "芙宁娜",
        "芙琳娜" to "芙宁娜"
    )

    fun fix(raw: String): String {
        if (raw.isBlank()) return raw
        var s = TianshuiDialect.fix(raw.trim())
        PHRASES.forEach { (wrong, right) -> s = s.replace(wrong, right) }
        s = Regex("(?:艾|爱)(?:丽|莉)(?:西|希)(?:亚|雅)").replace(s, "爱莉希雅")
        s = WRONG_KLEE.replace(s, "可莉")
        s = WRONG_MAIN.replace(s, "我主玩")
        s = WRONG_MAIN_SHORT.replace(s) { m ->
            val prefix = m.value.firstOrNull()?.takeIf { it in "，。！？!?；; \t\n" }?.toString() ?: ""
            prefix + "主玩"
        }
        return s
    }

    /** Whisper 在静音/回声上常把提示词或字幕模板当成人声，直接丢弃。 */
    fun isHallucination(text: String): Boolean {
        val t = text.trim()
        if (t.length < 4) return false
        val promptEcho = listOf(
            "以下是希儿和原神", "用户是甘肃天水人", "玩家常说", "口音带天水方言",
            "请不吝点赞", "订阅", "转发", "打赏", "字幕", "谢谢观看", "明镜与点点"
        )
        if (promptEcho.any { t.contains(it) }) return true
        if (t.startsWith("圣遗物词条")) return true
        if (t.contains("暴击力") && t.contains("充能效率") && t.contains("火伤杯")) return true
        return false
    }
}
