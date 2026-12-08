package com.seele.agest

import android.content.Context
import android.graphics.Canvas
import android.graphics.Color
import android.graphics.ColorFilter
import android.graphics.DashPathEffect
import android.graphics.LinearGradient
import android.graphics.Paint
import android.graphics.PixelFormat
import android.graphics.Rect
import android.graphics.RectF
import android.graphics.Shader
import android.graphics.drawable.Drawable

/**
 * 记忆卡片底板：深色玻璃 + 细描边。
 * - empty = true 时描边改为虚线（“待解锁”）
 * - flash 0→1 时光边渐变成冰绿（对话自动回填时闪烁提示）
 */
class MemoryCardDrawable(context: Context) : Drawable() {

    private val density: Float = context.resources.displayMetrics.density
    private val radius = 14f * density
    private val rect = RectF()

    private val fillPaint = Paint(Paint.ANTI_ALIAS_FLAG).apply { style = Paint.Style.FILL }
    private val strokePaint = Paint(Paint.ANTI_ALIAS_FLAG).apply { style = Paint.Style.STROKE }
    private val glowPaint = Paint(Paint.ANTI_ALIAS_FLAG).apply { style = Paint.Style.STROKE }
    private val dash = DashPathEffect(floatArrayOf(4f * density, 4f * density), 0f)

    var empty: Boolean = true
        set(value) {
            if (field != value) {
                field = value
                invalidateSelf()
            }
        }

    var flash: Float = 0f
        set(value) {
            field = value.coerceIn(0f, 1f)
            invalidateSelf()
        }

    override fun onBoundsChange(bounds: Rect) {
        fillPaint.shader = LinearGradient(
            0f, bounds.top.toFloat(), 0f, bounds.bottom.toFloat(),
            intArrayOf(if (Theme.dark) 0xE6131C2E.toInt() else 0xE6F7FBFE.toInt(), if (Theme.dark) 0xE60C1322.toInt() else 0xE6EAF2F8.toInt()),
            null, Shader.TileMode.CLAMP
        )
    }

    override fun draw(canvas: Canvas) {
        val w = bounds.width().toFloat()
        val h = bounds.height().toFloat()
        if (w <= 0f || h <= 0f) return
        val inset = 0.7f * density
        rect.set(inset, inset, w - inset, h - inset)

        canvas.drawRoundRect(rect, radius, radius, fillPaint)

        if (flash > 0.01f) {
            glowPaint.strokeWidth = 5f * density
            glowPaint.color = Color.argb((flash * 55).toInt(), 119, 227, 196)
            canvas.drawRoundRect(rect, radius, radius, glowPaint)
            glowPaint.strokeWidth = 2.2f * density
            glowPaint.color = Color.argb((flash * 120).toInt(), 119, 227, 196)
            canvas.drawRoundRect(rect, radius, radius, glowPaint)
        }

        strokePaint.strokeWidth = 0.9f * density
        strokePaint.pathEffect = if (empty) dash else null
        strokePaint.color = when {
            flash > 0.01f -> Color.argb((90 + 130 * flash).toInt(), 119, 227, 196)
            empty -> if (Theme.dark) Color.argb(78, 127, 168, 198) else Color.argb(110, 110, 150, 175)
            else -> if (Theme.dark) Color.argb(105, 107, 142, 196) else Color.argb(120, 140, 180, 205)
        }
        canvas.drawRoundRect(rect, radius, radius, strokePaint)
    }

    override fun setAlpha(alpha: Int) {
        fillPaint.alpha = alpha
        strokePaint.alpha = alpha
    }

    override fun setColorFilter(colorFilter: ColorFilter?) {}

    @Deprecated("Deprecated in Java")
    override fun getOpacity(): Int = PixelFormat.TRANSLUCENT
}
