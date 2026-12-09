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
        SpineSkin(0, "\u6108\u751f\u4f51\u7fce", "SeeleSpine01", voicePitch = 1.08f, voiceSpeed = 1.03f),
        SpineSkin(1, "\u5f7c\u5cb8\u53cc\u751f\u00b7\u767d\u5e0c", "SeeleSpine02", voicePitch = 1.00f, voiceSpeed = 0.98f),
        SpineSkin(2, "\u5f7c\u5cb8\u53cc\u751f\u00b7\u9ed1\u5e0c", "SeeleSpine03", voicePitch = 0.92f, voiceSpeed = 0.97f),
        SpineSkin(3, "\u6b7b\u751f\u4e4b\u5f8b\u8005", "SeeleSpine04", voicePitch = 0.97f, voiceSpeed = 0.94f),
        SpineSkin(4, "\u7c89\u8272\u5996\u7cbe\u5c0f\u59d0\u266a", "elvisa_6", fitFactor = 0.80f, voicePitch = 1.10f, voiceSpeed = 1.00f, character = "elysia"),
        SpineSkin(5, "\u55e8\u266a\u7231\u613f\u5996\u7cbe\u2665", "elvisa_1", fitFactor = 0.75f, voicePitch = 1.12f, voiceSpeed = 1.02f, character = "elysia"),
        SpineSkin(6, "\u7231\u8389\u5e0c\u96c5\u6821\u56ed\u98ce", "elvisa_5", fitFactor = 0.80f, voicePitch = 1.08f, voiceSpeed = 1.00f, character = "elysia"),
        SpineSkin(7, "\u6b7b\u751f\u4e4b\u5f8b\u8005", "elvisa_4", fitFactor = 0.80f, voicePitch = 1.10f, voiceSpeed = 1.02f, character = "elysia"),
        SpineSkin(8, "\u590f\u65e5\u4f11\u95f2\u5957\u88c5", "elvisa_3", fitFactor = 0.80f, voicePitch = 1.10f, voiceSpeed = 1.00f, character = "elysia"),
        SpineSkin(9, "\u5973\u4ec6\u76ae\u80a4", "elvisa_2", fitFactor = 0.80f, voicePitch = 1.08f, voiceSpeed = 0.98f, character = "elysia"),
        SpineSkin(10, "\u4e09\u6708\u4e03", "star_march", fitFactor = 1.0f, voicePitch = 1.05f, voiceSpeed = 1.02f),
        SpineSkin(11, "\u6d41\u8424", "star_firefly", fitFactor = 1.0f, voicePitch = 1.02f, voiceSpeed = 1.0f)
    )

    fun byIndex(index: Int): SpineSkin = all.getOrElse(index) { all[0] }

    fun currentCharacter(prefs: Prefs): String = byIndex(prefs.skinIndex).character

    fun characterName(prefs: Prefs): String = when (currentCharacter(prefs)) {
        "elysia" -> "\u7231\u8389\u5e0c\u96c5"
        "march" -> "\u4e09\u6708\u4e03"
        "firefly" -> "\u6d41\u8424"
        else -> "\u5e0c\u513f"
    }
}
