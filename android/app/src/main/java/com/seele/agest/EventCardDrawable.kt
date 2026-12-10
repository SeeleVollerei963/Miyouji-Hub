package com.seele.agest

import android.graphics.Canvas
import android.graphics.Color
import android.graphics.LinearGradient
import android.graphics.Paint
import android.graphics.Path
import android.graphics.RectF
import android.graphics.Shader
import android.graphics.drawable.Drawable

/**
 * 事件卡“毛玻璃”底：半透明深紫/深蓝填充 + 顶部高光 + 1dp 角色配色描边 + 外层柔光。
 *
 * 颜色跟随角色皮肤：希儿＝蓝青微光，爱莉希雅＝粉色微光。
 * Android 8.1（API 27）没有 RenderEffect，这里用多层描边 + 半透明渐变近似“高斯模糊玻璃”的观感，
 * 背景图透过来仍可见，不会像纯黑卡片那样变成“黑膏药”。
 */
class EventCardDrawable private constructor(private val character: String) : Drawable() {

    // 必须最先求值：下面的 Paint 初始化要用它；若声明在 Paint 之后，属性初始化顺序会让它恒为 false。
    private val elysia = character == "elysia"

    private val w = 16f * DENSITY
    private val stroke = 1f * DENSITY
    private val glow = 3.4f * DENSITY

    private val radius = 16f
    private val border = RectF()
    private val inner = RectF()

    private val fillPaint = Paint(Paint.ANTI_ALIAS_FLAG).apply { style = Paint.Style.FILL }
    private val strokePaint = Paint(Paint.ANTI_ALIAS_FLAG).apply {
        style = Paint.Style.STROKE
        strokeWidth = stroke
        color = if (elysia) 0x8CFFB8D2.toInt() else 0x8C8FD6FF.toInt()
    }
    private val glowPaint = Paint(Paint.ANTI_ALIAS_FLAG).apply {
        style = Paint.Style.STROKE
        strokeWidth = glow
        color = if (elysia) 0x2EFF9EC4 else 0x2E7CC8FF
    }
    // 顶部只留一层渐隐柔光；旧的 26dp 矩形描边就是「上半部分的小框」。
    private val topGlowPaint = Paint(Paint.ANTI_ALIAS_FLAG).apply {
        style = Paint.Style.FILL
        shader = LinearGradient(
            0f, 0f, 0f, 46f * DENSITY,
            intArrayOf(if (elysia) 0x33FFE3EE else 0x33CBE8FF, 0x00000000),
            null,
            Shader.TileMode.CLAMP
        )
    }
    private val path = Path()
    private val highlightPath = Path()


    init {
        // 深紫（爱莉希雅）/ 深蓝（希儿），整体 0.62 透明，透出背景立绘。
        val top = if (elysia) 0xB3473A5C.toInt() else 0xB32B3B5E.toInt()
        val bottom = if (elysia) 0x9E2A2036.toInt() else 0x9E22304D.toInt()
        fillPaint.shader = LinearGradient(
            0f, 0f, 0f, 120f * DENSITY,
            intArrayOf(top, bottom),
            null,
            Shader.TileMode.CLAMP
        )
    }

    override fun draw(canvas: Canvas) {
        val b = bounds
        if (b.isEmpty) return
        border.set(b.left + glow / 2, b.top + glow / 2, b.right - glow / 2, b.bottom - glow / 2)
        inner.set(b.left + stroke, b.top + stroke, b.right - stroke, b.bottom - stroke)

        // 外层柔光
        path.reset()
        path.addRoundRect(border, w, w, Path.Direction.CW)
        canvas.drawPath(path, glowPaint)
        // 主体（半透明渐变）
        canvas.drawRoundRect(inner, w, w, fillPaint)
        // 顶部渐隐柔光（裁剪进圆角，没有可见边线）
        canvas.save()
        path.reset()
        path.addRoundRect(inner, w, w, Path.Direction.CW)
        canvas.clipPath(path)
        canvas.drawRect(inner.left, inner.top, inner.right, inner.top + 46f * DENSITY, topGlowPaint)
        canvas.restore()
        // 1dp 角色配色描边
        path.reset()
        path.addRoundRect(border, w, w, Path.Direction.CW)
        canvas.drawPath(path, strokePaint)
    }

    override fun setAlpha(alpha: Int) {
        fillPaint.alpha = alpha
        strokePaint.alpha = (alpha * 0.55f).toInt()
        glowPaint.alpha = (alpha * 0.18f).toInt()
        topGlowPaint.alpha = (alpha * 0.55f).toInt()
    }

    override fun setColorFilter(colorFilter: android.graphics.ColorFilter?) {
        fillPaint.colorFilter = colorFilter
        strokePaint.colorFilter = colorFilter
        glowPaint.colorFilter = colorFilter
        topGlowPaint.colorFilter = colorFilter
    }

    @Deprecated("Deprecated in Java")
    override fun getOpacity(): Int = android.graphics.PixelFormat.TRANSLUCENT

    companion object {
        private const val DENSITY = 2.75f
        private val cache = HashMap<String, EventCardDrawable>()

        /** 按当前角色取事件卡底；同一角色复用同一实例，避免列表滚动时反复分配。 */
        fun of(character: String): EventCardDrawable =
            cache.getOrPut(if (character == "elysia") "elysia" else "seele") {
                EventCardDrawable(if (character == "elysia") "elysia" else "seele")
            }

        fun clearCache() = cache.clear()
    }
}
