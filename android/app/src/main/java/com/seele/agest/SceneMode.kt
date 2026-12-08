package com.seele.agest

/** 场景模式只改变界面/亮度/提示，不改变游戏客户端，也不自动操作。 */
enum class SceneMode(val id: String, val label: String, val hint: String) {
    DAILY("daily", "日常", "正常亮度、正常提醒"),
    WORK("work", "工作", "减少打扰，适合专注"),
    GAME("game", "游戏", "保留中枢和事件提示"),
    SLEEP("sleep", "睡眠", "低亮度、安静通知");

    companion object {
        fun byId(id: String): SceneMode = entries.firstOrNull { it.id == id } ?: DAILY
    }
}
