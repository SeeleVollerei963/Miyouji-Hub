package com.seele.agest

import android.content.Context
import android.graphics.Canvas
import android.graphics.Paint
import android.graphics.RectF
import android.view.View

/**
 * 自绘滑动开关：开启=冰蓝轨道 + 深色圆点 + 外发光；关闭=暗轨道 + 灰白圆点。
 */
class PillSwitch(
    context: Context,
    initial: Boolean,
    private val onChanged: (Boolean) -> Unit
) : View(context) {

    private val density = resources.displayMetrics.density
    private fun dp(v: Int) = (v * density).toInt()

    var checked: Boolean = initial
        private set

    private val paint = Paint(Paint.ANTI_ALIAS_FLAG)

    init {
        setLayerType(LAYER_TYPE_SOFTWARE, null)
        isClickable = true
        setOnClickListener {
            checked = !checked
            onChanged(checked)
            invalidate()
        }
    }

    override fun onMeasure(widthMeasureSpec: Int, heightMeasureSpec: Int) {
        super.onMeasure(
            MeasureSpec.makeMeasureSpec(dp(44), MeasureSpec.EXACTLY),
            MeasureSpec.makeMeasureSpec(dp(24), MeasureSpec.EXACTLY)
        )
    }

    override fun onDraw(canvas: Canvas) {
        val w = width.toFloat()
        val h = height.toFloat()
        val r = h / 2f
        val rr = RectF(0f, 0f, w, h)
        if (checked) {
            paint.style = Paint.Style.FILL
            paint.color = 0xFF7FD8F0.toInt()
            paint.setShadowLayer(dp(6).toFloat(), 0f, 0f, 0x667FD8F0.toInt())
            canvas.drawRoundRect(rr, r, r, paint)
            paint.clearShadowLayer()
        } else {
            paint.style = Paint.Style.FILL
            paint.color = 0xFF1A2433.toInt()
            canvas.drawRoundRect(rr, r, r, paint)
            paint.style = Paint.Style.STROKE
            paint.strokeWidth = dp(1).toFloat()
            paint.color = 0xFF33415A.toInt()
            canvas.drawRoundRect(RectF(dp(1).toFloat(), dp(1).toFloat(), w - dp(1), h - dp(1)), r, r, paint)
        }
        // knob
        paint.style = Paint.Style.FILL
        paint.color = if (checked) 0xFFF3F7FF.toInt() else 0xFF9AA6B8.toInt()
        val kr = dp(8).toFloat()
        val cx = if (checked) w - kr - dp(3) else kr + dp(3)
        canvas.drawCircle(cx, h / 2f, kr, paint)
    }
}
