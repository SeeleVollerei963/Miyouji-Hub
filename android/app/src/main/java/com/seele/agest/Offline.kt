package com.seele.agest

/** 全局离线标记：连接状态非 ONLINE 时为 true，供卡片置灰/能力开关使用。 */
object Offline {
    @Volatile
    var active: Boolean = false
}
