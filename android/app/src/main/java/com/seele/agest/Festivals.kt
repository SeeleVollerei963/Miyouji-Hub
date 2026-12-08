package com.seele.agest

import java.util.Calendar

/** 节日/纪念日（公历近似；春节、中秋按 2026 年日期）。 */
object Festivals {
    data class Fest(val id: String, val title: String, val greeting: String, val wantElysia: Boolean)

    fun today(now: Calendar = Calendar.getInstance()): Fest? {
        val md = String.format("%02d-%02d", now.get(Calendar.MONTH) + 1, now.get(Calendar.DAY_OF_MONTH))
        return when (md) {
            "10-18" -> Fest("seele_birthday", "希儿生日", "今天是希儿的生日。\n「谢谢你一直记得这一天……今晚，可以多陪我一会儿吗？」", false)
            "11-11" -> Fest("elysia_birthday", "爱莉希雅的生日", "今天是爱莉希雅的生日。\n「粉色妖精小姐登场！今天也要一起闪闪发光呀～」", true)
            "02-17" -> Fest("spring", "春节", "新春快乐。\n「新的一年，也请让我继续陪在你身边。」", false)
            "09-25" -> Fest("midautumn", "中秋", "中秋快乐。\n「月亮很圆，要是你也在看就好了。」", false)
            else -> null
        }
    }
}
