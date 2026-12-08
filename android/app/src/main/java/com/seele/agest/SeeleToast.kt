package com.seele.agest

import android.app.Activity
import android.content.Context
import android.graphics.Color
import android.graphics.drawable.GradientDrawable
import android.os.Handler
import android.os.Looper
import android.view.Gravity
import android.view.View
import android.view.ViewGroup
import android.widget.FrameLayout
import android.widget.TextView

/**
 * 自绘提示条：不再走系统 Toast 的白底弹窗。
 *
 * - 样式与终端一致：深色玻璃底 + 冰蓝描边 + 13sp 正文；
 * - 显示 2 秒后 360ms 渐隐，期间可叠加新提示（旧提示直接移除）；
 * - 挂在 Activity 的 content 覆盖层上，不抢占焦点、不触发窗口重建；
 * - 非 Activity（如广播接收器）context 自动回退到系统 Toast。
 */
class SeeleToast private constructor(
    private val context: Context,
    private val text: CharSequence
) {
    private var current: View? = null
    private val handler = Handler(Looper.getMainLooper())

    fun show() {
        val activity = context as? Activity
        if (activity == null || activity.isFinishing || activity.isDestroyed) {
            fallbackSystemToast()
            return
        }
        val content = activity.findViewById<ViewGroup>(android.R.id.content) ?: return
        current?.let { old -> if (old.parent === content) content.removeView(old) }
        current = null
        val card = buildCard(activity)
        val params = FrameLayout.LayoutParams(
            ViewGroup.LayoutParams.WRAP_CONTENT,
            ViewGroup.LayoutParams.WRAP_CONTENT
        ).apply {
            gravity = Gravity.BOTTOM or Gravity.CENTER_HORIZONTAL
            bottomMargin = (84 * activity.resources.displayMetrics.density).toInt()
        }
        card.alpha = 0f
        content.addView(card, params)
        current = card
        card.animate().alpha(1f).setDuration(160L).start()
        handler.postDelayed({
            if (card.parent == null) return@postDelayed
            card.animate().alpha(0f).setDuration(360L)
                .withEndAction {
                    if (card.parent != null) (card.parent as ViewGroup).removeView(card)
                    if (current === card) current = null
                }
                .start()
        }, 2000L)
    }

    private fun buildCard(activity: Activity): View {
        val density = activity.resources.displayMetrics.density
        fun dp(value: Int) = (value * density).toInt()
        val bg = GradientDrawable().apply {
            cornerRadius = dp(14).toFloat()
            setColor(0xF20A101C.toInt())
            setStroke(dp(1), 0x66A9C3E6)
        }
        return TextView(activity).apply {
            text = this@SeeleToast.text
            setTextColor(Color.parseColor("#DCE7F5"))
            textSize = 13f
            gravity = Gravity.CENTER
            setLineSpacing(dp(4).toFloat(), 1.15f)
            maxWidth = dp(460)
            setPadding(dp(18), dp(10), dp(18), dp(10))
            background = bg
            elevation = dp(6).toFloat()
        }
    }

    @Suppress("DEPRECATION")
    private fun fallbackSystemToast() {
        android.widget.Toast.makeText(context, text, android.widget.Toast.LENGTH_SHORT).show()
    }

    companion object {
        @JvmStatic
        fun makeText(context: Context, text: CharSequence, duration: Int): SeeleToast =
            SeeleToast(context, text)
    }
}
