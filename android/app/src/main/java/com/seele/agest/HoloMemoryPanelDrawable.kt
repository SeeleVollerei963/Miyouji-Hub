package com.seele.agest

import android.content.Context
import android.graphics.Canvas
import android.graphics.ColorFilter
import android.graphics.LinearGradient
import android.graphics.Paint
import android.graphics.Path
import android.graphics.PixelFormat
import android.graphics.RadialGradient
import android.graphics.Rect
import android.graphics.RectF
import android.graphics.Shader
import android.graphics.drawable.Drawable

/** 全息网格底板：深色玻璃 + 极淡网格 + 斜向数据流 + 右上冷光/粉光（随主控角色变色）。 */
class HoloMemoryPanelDrawable(context: Context) : Drawable() {

    private val density: Float = context.resources.displayMetrics.density
    private val radius = 20f * density
    private val rect = RectF()
    private val clipPath = Path()

    private val fillPaint = Paint(Paint.ANTI_ALIAS_FLAG).apply { style = Paint.Style.FILL }
    private val glowPaint = Paint(Paint.ANTI_ALIAS_FLAG).apply { style = Paint.Style.FILL }
    private val gridPaint = Paint(Paint.ANTI_ALIAS_FLAG).apply {
        style = Paint.Style.STROKE
        strokeWidth = 0.55f * density
        color = Theme.gridCol
    }
    private val gridStrongPaint = Paint(Paint.ANTI_ALIAS_FLAG).apply {
        style = Paint.Style.STROKE
        strokeWidth = 0.7f * density
        color = Theme.gridStrongCol
    }
    private val streakPaint = Paint(Paint.ANTI_ALIAS_FLAG).apply {
        style = Paint.Style.STROKE
        strokeWidth = 1.3f * density
        color = Theme.streakCol
    }
    private val borderPaint = Paint(Paint.ANTI_ALIAS_FLAG).apply { style = Paint.Style.STROKE }

    /** 抽屉面板贴着屏幕左缘时，左/上/下描边会被裁掉；单独给右侧补一条 1px 微光边。 */
    var rightEdgeGlow = false
    /** 左侧两角半径；0 表示沿用统一半径。用于贴屏幕边缘时对齐机身圆角。 */
    var leftRadius = 0f
    private val radii = FloatArray(8)

    override fun onBoundsChange(bounds: Rect) {
        val w = bounds.width().toFloat()
        val h = bounds.height().toFloat()
        if (w <= 0f || h <= 0f) return
        rect.set(0f, 0f, w, h)
        clipPath.reset()
        val lr = if (leftRadius > 0f) leftRadius else radius
        radii[0] = lr; radii[1] = lr; radii[2] = radius; radii[3] = radius
        radii[4] = radius; radii[5] = radius; radii[6] = lr; radii[7] = lr
        clipPath.addRoundRect(rect, radii, Path.Direction.CW)

        fillPaint.shader = LinearGradient(
            0f, 0f, 0f, h, Theme.holoFill, floatArrayOf(0f, 0.55f, 1f), Shader.TileMode.CLAMP
        )
        glowPaint.shader = RadialGradient(
            w * 0.84f, h * 0.04f, w * 0.95f, Theme.holoGlow,
            floatArrayOf(0f, 0.45f, 1f), Shader.TileMode.CLAMP
        )
    }

    override fun draw(canvas: Canvas) {
        val w = bounds.width().toFloat()
        val h = bounds.height().toFloat()
        if (w <= 0f || h <= 0f) return

        canvas.save()
        canvas.clipPath(clipPath)
        canvas.drawRect(0f, 0f, w, h, fillPaint)
        canvas.drawRect(0f, 0f, w, h, glowPaint)

        val step = 26f * density
        var x = 0f
        var i = 0
        while (x <= w) {
            canvas.drawLine(x, 0f, x, h, if (i % 4 == 0) gridStrongPaint else gridPaint)
            x += step
            i++
        }
        var y = 0f
        i = 0
        while (y <= h) {
            canvas.drawLine(0f, y, w, y, if (i % 4 == 0) gridStrongPaint else gridPaint)
            y += step
            i++
        }
        var sx = -h
        while (sx < w) {
            canvas.drawLine(sx, 0f, sx + h * 0.55f, h, streakPaint)
            sx += 52f * density
        }
        canvas.restore()

        borderPaint.strokeWidth = 2.2f * density
        borderPaint.color = alphaOf(Theme.haloBorder, 6)
        canvas.drawPath(clipPath, borderPaint)
        borderPaint.strokeWidth = 1.0f * density
        borderPaint.color = alphaOf(Theme.haloBorder, 12)
        canvas.drawPath(clipPath, borderPaint)
        borderPaint.strokeWidth = 0.5f * density
        borderPaint.color = alphaOf(Theme.haloBorder, 52)
        canvas.drawPath(clipPath, borderPaint)

        if (rightEdgeGlow) {
            // 右缘微光：沿右侧圆角描边，右上 / 右下两个圆弧一起发光，外层叠 3 层柔光。
            val save = canvas.save()
            canvas.clipRect(w - radius * 1.8f, 0f, w, h)
            borderPaint.strokeWidth = 7.0f * density
            borderPaint.color = alphaOf(Theme.haloBorder, 14)
            canvas.drawPath(clipPath, borderPaint)
            borderPaint.strokeWidth = 3.2f * density
            borderPaint.color = alphaOf(Theme.haloBorder, 30)
            canvas.drawPath(clipPath, borderPaint)
            borderPaint.strokeWidth = 1.1f * density
            borderPaint.color = alphaOf(Theme.haloBorder, 150)
            canvas.drawPath(clipPath, borderPaint)
            canvas.restoreToCount(save)
        }
    }

    private fun alphaOf(color: Int, alpha: Int): Int =
        (color and 0x00FFFFFF) or ((alpha.coerceIn(0, 255)) shl 24)

    override fun setAlpha(alpha: Int) {}
    override fun setColorFilter(colorFilter: ColorFilter?) {}
    @Deprecated("Deprecated in Java")
    override fun getOpacity(): Int = PixelFormat.TRANSLUCENT
}
