package com.seele.agest

import android.content.res.Resources
import android.graphics.Canvas
import android.graphics.Color
import android.graphics.LinearGradient
import android.graphics.Paint
import android.graphics.Path
import android.graphics.Rect
import android.graphics.RectF
import android.graphics.Shader
import android.graphics.drawable.Drawable

/**
 * 侧边抽屉背景：
 * - 高不透明度玻璃渐变（压住背后主界面文字，只留一点光影）
 * - 只在上 / 右 / 下三边画极细发光线；左边贴屏幕，不画线
 */
class DrawerGlassDrawable : Drawable() {

    private val density: Float = Resources.getSystem().displayMetrics.density

    private val fillPaint = Paint(Paint.ANTI_ALIAS_FLAG)
    private val borderPaint = Paint(Paint.ANTI_ALIAS_FLAG).apply {
        style = Paint.Style.STROKE
        strokeCap = Paint.Cap.ROUND
    }
    private val fillPath = Path()
    private val borderPath = Path()
    private val tmpRect = RectF()

    override fun onBoundsChange(bounds: Rect) {
        val d = density
        val radius = 18f * d
        tmpRect.set(bounds)
        fillPath.reset()
        fillPath.addRoundRect(tmpRect, radius, radius, Path.Direction.CW)

        fillPaint.shader = LinearGradient(
            bounds.left.toFloat(), bounds.top.toFloat(),
            bounds.left.toFloat(), bounds.bottom.toFloat(),
            intArrayOf(
                0xFE141C2E.toInt(),
                0xFE0F1728.toInt(),
                0xFF0A101C.toInt()
            ),
            floatArrayOf(0f, 0.5f, 1f),
            Shader.TileMode.CLAMP
        )

        val l = bounds.left.toFloat()
        val t = bounds.top.toFloat()
        val r = bounds.right.toFloat()
        val b = bounds.bottom.toFloat()
        val rr = radius * 2f

        // 上 / 右上角 / 右 / 右下角 / 下 / 左下角；不闭合 → 左边没有描边
        borderPath.reset()
        borderPath.moveTo(l, t + radius)
        borderPath.arcTo(RectF(l, t, l + rr, t + rr), 180f, 90f, false)
        borderPath.lineTo(r - radius, t)
        borderPath.arcTo(RectF(r - rr, t, r, t + rr), 270f, 90f, false)
        borderPath.lineTo(r, b - radius)
        borderPath.arcTo(RectF(r - rr, b - rr, r, b), 0f, 90f, false)
        borderPath.lineTo(l + radius, b)
        borderPath.arcTo(RectF(l, b - rr, l + rr, b), 90f, 90f, false)
    }

    override fun draw(canvas: Canvas) {
        canvas.drawPath(fillPath, fillPaint)
        // 外圈柔光 → 内圈细线，形成“极细发光边”
        drawBorder(canvas, 3.6f, Color.argb(14, 169, 195, 230))
        drawBorder(canvas, 1.6f, Color.argb(30, 169, 195, 230))
        drawBorder(canvas, 0.7f, Color.argb(120, 169, 195, 230))
    }

    private fun drawBorder(canvas: Canvas, dpWidth: Float, color: Int) {
        borderPaint.strokeWidth = dpWidth * density
        borderPaint.color = color
        canvas.drawPath(borderPath, borderPaint)
    }

    override fun setAlpha(alpha: Int) {}
    override fun setColorFilter(colorFilter: android.graphics.ColorFilter?) {}
    @Deprecated("Deprecated in Java")
    override fun getOpacity(): Int = android.graphics.PixelFormat.TRANSLUCENT
}
