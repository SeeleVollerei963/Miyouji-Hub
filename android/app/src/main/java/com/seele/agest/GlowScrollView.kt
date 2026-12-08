package com.seele.agest

import android.content.Context
import android.graphics.Canvas
import android.graphics.Paint
import android.util.AttributeSet
import android.widget.ScrollView

/**
 * 长文本页面用的“发光滚动条”：不依赖系统模糊，纯绘制，低开销。
 * 轨道默认隐藏；有内容可滚动时在右侧画一条青色光晕。
 */
class GlowScrollView @JvmOverloads constructor(
    context: Context,
    attrs: AttributeSet? = null
) : ScrollView(context, attrs) {

    private val density = resources.displayMetrics.density
    private val trackPaint = Paint(Paint.ANTI_ALIAS_FLAG).apply { color = 0x2E4A638C }
    private val glowPaint = Paint(Paint.ANTI_ALIAS_FLAG).apply { color = 0x559CD4FF }
    private val corePaint = Paint(Paint.ANTI_ALIAS_FLAG).apply { color = 0xE6D9F2FF.toInt() }

    /** 关掉后完全隐藏自绘光晕条（抽屉菜单不需要滚动条）。 */
    var glowEnabled = true

    init {
        isVerticalScrollBarEnabled = false
        overScrollMode = OVER_SCROLL_NEVER
    }

    override fun dispatchDraw(canvas: Canvas) {
        super.dispatchDraw(canvas)
        if (!glowEnabled) return
        val range = computeVerticalScrollRange()
        val extent = computeVerticalScrollExtent()
        if (range <= extent + 2) return
        val w = width.toFloat()
        val h = height.toFloat()
        if (w <= 0f || h <= 0f) return
        val barW = 3f * density
        val trackTop = 10f * density
        val trackBottom = h - 10f * density
        val trackH = trackBottom - trackTop
        if (trackH <= 0f) return
        val x = w - 6f * density - barW
        canvas.drawRoundRect(x, trackTop, x + barW, trackBottom, barW / 2f, barW / 2f, trackPaint)

        val offset = computeVerticalScrollOffset().toFloat()
        val maxOffset = (range - extent).toFloat().coerceAtLeast(1f)
        val thumbH = (extent.toFloat() / range) * trackH
        val thumbTop = trackTop + (offset / maxOffset) * (trackH - thumbH)
        val glowPad = 3f * density
        canvas.drawRoundRect(
            x - glowPad, thumbTop - glowPad,
            x + barW + glowPad, thumbTop + thumbH + glowPad,
            (barW + glowPad) / 1.4f, (barW + glowPad) / 1.4f, glowPaint
        )
        canvas.drawRoundRect(
            x, thumbTop + 2f, x + barW, thumbTop + thumbH - 2f,
            barW / 2f, barW / 2f, corePaint
        )
    }
}
