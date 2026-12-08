package com.seele.agest

import android.content.Context
import android.graphics.Canvas
import android.graphics.ColorFilter
import android.graphics.Paint
import android.graphics.PixelFormat
import android.graphics.RectF
import android.graphics.drawable.Drawable

/**
 * 深色玻璃弹窗底板：大圆角 + 细描边。
 * 不使用实时模糊，旧机上只靠高不透明度与暗遮罩保证可读性。
 */
class CyberPanelDrawable(context: Context) : Drawable() {
    private val density = context.resources.displayMetrics.density
    private val radius = 20f * density
    private val fill = Paint(Paint.ANTI_ALIAS_FLAG).apply {
        color = if (Theme.dark) 0xF70A101D.toInt() else 0xF7FBFDFF.toInt()
        style = Paint.Style.FILL
    }
    private val edge = Paint(Paint.ANTI_ALIAS_FLAG).apply {
        color = if (Theme.dark) 0x804A638C.toInt() else 0x66495E78.toInt()
        style = Paint.Style.STROKE
        strokeWidth = 1f * density
    }
    private val rect = RectF()

    override fun draw(canvas: Canvas) {
        val w = bounds.width().toFloat()
        val h = bounds.height().toFloat()
        if (w <= 0f || h <= 0f) return
        val r = radius.coerceAtMost(minOf(w, h) / 4f)
        rect.set(0f, 0f, w, h)

        canvas.drawRoundRect(rect, r, r, fill)
        canvas.drawRoundRect(rect, r, r, edge)
    }

    override fun setAlpha(alpha: Int) {
        fill.alpha = alpha
        edge.alpha = alpha
    }

    override fun setColorFilter(colorFilter: ColorFilter?) {
        fill.colorFilter = colorFilter
        edge.colorFilter = colorFilter
    }

    @Deprecated("Deprecated in Java")
    override fun getOpacity(): Int = PixelFormat.TRANSLUCENT
}
