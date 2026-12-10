package com.seele.agest

/**
 * 主控角色调色板：希儿=冰蓝（默认），爱莉希雅=粉梦。
 * Theme.character 在 Activity 启动时按当前皮肤设置，切换角色后重建界面生效。
 */
object Theme {
    var dark: Boolean = true
    var character: String = "seele"
    var star: Boolean = false
    var starTheme: String = "march"

    val elysia: Boolean get() = character == "elysia"

    val ink: Int get() = if (dark) 0xFFF3F7FF.toInt() else 0xFF1B2534.toInt()
    val muted: Int get() = if (dark) 0xFF8795B0.toInt() else 0xFF5C6B80.toInt()
    // 皮肤优先：爱莉希雅皮肤下即使处于星铁模式，按钮也跟粉色皮肤走，不再变绿。
    val accent: Int get() = when {
        elysia && dark -> 0xFFFFA6C8.toInt()
        elysia -> 0xFFC4497E.toInt()
        star && starTheme == "firefly" && dark -> 0xFF7DE3A0.toInt()
        star && starTheme == "firefly" -> 0xFF2E7D4F.toInt()
        star && dark -> 0xFFFF9ECF.toInt()
        star -> 0xFFC2477F.toInt()
        dark -> 0xFF7FD8F0.toInt()
        else -> 0xFF2C7A96.toInt()
    }
    val accentSoft: Int get() = if (elysia) 0xFFF3C7D8.toInt() else if (star) (if (starTheme == "firefly") (if (dark) 0xFFA8EFC4.toInt() else 0xFF4C9A6B.toInt()) else (if (dark) 0xFFFFC2DE.toInt() else 0xFF8A4A6A.toInt())) else if (dark) 0xFFB9C7E0.toInt() else 0xFF44576E.toInt()
    val accentDeep: Int get() = if (elysia) 0xFFB85C86.toInt() else if (star) (if (starTheme == "firefly") 0xFF2E7D4F.toInt() else 0xFFB0356E.toInt()) else 0xFF3C8FA8.toInt()
    val solidInk: Int get() = if (dark) 0xFF061018.toInt() else 0xFFFFFFFF.toInt()
    val inputBg: Int get() = if (dark) 0xFF070C14.toInt() else 0xFFFFFFFF.toInt()
    val inputStroke: Int get() = if (dark) 0xFF22304A.toInt() else 0xFFC9D6E4.toInt()
    val navSel: Int get() = if (elysia) 0x33FFA6C8 else if (dark) 0x2EA9C3E6 else 0x262C7A96
    val soft: Int get() = if (elysia) 0x33FFA6C8 else if (dark) 0x33A9C3E6 else 0x332C7A96
    val divider: Int get() = if (elysia) 0x66FFA6C8 else if (dark) 0x66A9C3E6.toInt() else 0x552C7A96
    val cardBg: Int get() = if (dark) 0xCC0E1826.toInt() else 0xFFEDF2F7.toInt()
    val cardStroke: Int get() = if (elysia) 0xFF5CE8A6C8.toInt() else if (dark) 0xFF2EA9C3E6.toInt() else 0xFFC9D8E6.toInt()
    val body: Int get() = if (dark) 0xFFCBD6E5.toInt() else 0xFF39485C.toInt()
    val fade: Int get() = if (dark) 0xE60A1018.toInt() else 0xE6F6FAFF.toInt()
    val warn: Int get() = 0xFFFFA36C.toInt()
    val good: Int get() = if (elysia) 0xFFFFA6C8.toInt() else if (dark) 0xFF7FD8F0.toInt() else 0xFF1F7A4D.toInt()

    // ---- 面板底板与光效（HoloMemoryPanelDrawable 使用） ----
    val holoFill: IntArray get() = if (elysia) intArrayOf(0xE0150C16.toInt(), 0xE4120A13.toInt(), 0xE6140C17.toInt())
    else if (dark) intArrayOf(0xE00C1424.toInt(), 0xE4091120.toInt(), 0xE60B1326.toInt())
    else intArrayOf(0xE0FFFFFF.toInt(), 0xE4F3F8FD.toInt(), 0xE6F7FAFE.toInt())

    val holoGlow: IntArray get() = if (elysia) intArrayOf(0x33FF8FB8.toInt(), 0x12FF9EC4, 0x00000000)
    else if (dark) intArrayOf(0x334C7FD0.toInt(), 0x0F5C8FD6.toInt(), 0x00000000)
    else intArrayOf(0x222C7A96, 0x101F5F7A, 0x00000000)

    val gridCol: Int get() = if (elysia) 0x18FFB8D2 else if (dark) 0x0D7FA8C6 else 0x1A466E96
    val gridStrongCol: Int get() = if (elysia) 0x2CFFB8D2 else if (dark) 0x1A7FA8C6 else 0x30466E96
    val streakCol: Int get() = if (elysia) 0x18FFC8DC else if (dark) 0x0E9CCBFF else 0x0A2C7A96

    val haloBorder: Int get() = if (elysia) 0xCCFFA6C8.toInt() else 0xCC8FE3FF.toInt()
    val haloFill: Int get() = if (elysia) 0x33FFA6C8.toInt() else 0x227FE0FF.toInt()
}
