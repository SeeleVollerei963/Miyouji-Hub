package com.seele.agest

data class SpineSkin(
    val index: Int,
    val name: String,
    val assetBase: String,
    val fitFactor: Float = 1f,
    val voicePitch: Float = 1f,
    val voiceSpeed: Float = 1f,
    val character: String = "seele"
)

object SpineSkins {
    val all = listOf(
        SpineSkin(0, "愈生佑翎", "SeeleSpine01", voicePitch = 1.08f, voiceSpeed = 1.03f),
        SpineSkin(1, "彼岸双生·白希", "SeeleSpine02", fitFactor = 1f, voicePitch = 1.00f, voiceSpeed = 0.98f),
        SpineSkin(2, "彼岸双生·黑希", "SeeleSpine03", fitFactor = 1f, voicePitch = 0.92f, voiceSpeed = 0.97f),
        SpineSkin(3, "死生之律者", "SeeleSpine04", fitFactor = 1f, voicePitch = 0.97f, voiceSpeed = 0.94f),
        SpineSkin(4, "粉色妖精小姐♪", "elvisa_6", fitFactor = 0.80f, voicePitch = 1.10f, voiceSpeed = 1.00f, character = "elysia"),
        SpineSkin(5, "嗨♪爱愿妖精♥", "elvisa_1", fitFactor = 0.75f, voicePitch = 1.12f, voiceSpeed = 1.02f, character = "elysia"),
        SpineSkin(6, "爱莉希雅校园风", "elvisa_5", fitFactor = 0.80f, voicePitch = 1.08f, voiceSpeed = 1.00f, character = "elysia"),
        SpineSkin(7, "粉色妖精小姐♪·战斗衍生", "elvisa_4", fitFactor = 0.80f, voicePitch = 1.10f, voiceSpeed = 1.02f, character = "elysia"),
        SpineSkin(8, "夏日休闲套装", "elvisa_3", fitFactor = 0.80f, voicePitch = 1.10f, voiceSpeed = 1.00f, character = "elysia"),
        SpineSkin(9, "女仆皮肤", "elvisa_2", fitFactor = 0.80f, voicePitch = 1.08f, voiceSpeed = 0.98f, character = "elysia")
    )

    fun byIndex(index: Int): SpineSkin = all.getOrElse(index) { all[0] }

    fun currentCharacter(prefs: Prefs): String = byIndex(prefs.skinIndex).character

    fun characterName(prefs: Prefs): String =
        if (currentCharacter(prefs) == "elysia") "爱莉希雅" else "希儿"
}
