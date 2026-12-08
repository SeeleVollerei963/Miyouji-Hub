package com.seele.agest

import android.content.Context
import android.graphics.Canvas
import android.graphics.Color
import android.graphics.Paint
import android.graphics.RectF
import android.view.View

/** 专注模式进度环：progress 1→0 时弧长缩短。 */
class FocusRingView(context: Context) : View(context) {
    var progress = 1f
        set(value) {
            field = value.coerceIn(0f, 1f)
            invalidate()
        }

    private val density = resources.displayMetrics.density
    private val track = Paint(Paint.ANTI_ALIAS_FLAG).apply {
        style = Paint.Style.STROKE
        strokeWidth = 8f * density
        color = Color.parseColor("#18273F")
    }
    private val glow = Paint(Paint.ANTI_ALIAS_FLAG).apply {
        style = Paint.Style.STROKE
        strokeWidth = 12f * density
        color = Color.parseColor("#337FD8F0")
    }
    private val arc = Paint(Paint.ANTI_ALIAS_FLAG).apply {
        style = Paint.Style.STROKE
        strokeWidth = 8f * density
        strokeCap = Paint.Cap.ROUND
        color = Color.parseColor("#7FD8F0")
        setShadowLayer(10f * density, 0f, 0f, Color.parseColor("#807FD8F0"))
    }
    private val rect = RectF()

    override fun onDraw(canvas: Canvas) {
        val inset = 14f * density
        rect.set(inset, inset, width - inset, height - inset)
        canvas.drawOval(rect, track)
        if (progress > 0.001f) {
            canvas.drawArc(rect, -90f, 360f * progress, false, glow)
            canvas.drawArc(rect, -90f, 360f * progress, false, arc)
        }
        if (progress <= 0.001f) canvas.drawOval(rect, track)
    }
}
