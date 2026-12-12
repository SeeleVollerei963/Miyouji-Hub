package com.seele.agest

import android.app.Activity
import android.app.Dialog
import android.graphics.drawable.ColorDrawable
import android.app.AlertDialog
import android.content.Context
import android.content.Intent
import android.graphics.Color
import android.graphics.drawable.GradientDrawable
import android.os.Bundle
import android.view.Gravity
import android.view.View
import android.view.ViewGroup
import android.widget.EditText
import android.widget.FrameLayout
import android.widget.LinearLayout
import android.widget.TextView
import android.widget.Toast

/**
 * 终端锁定页：独立全屏 Activity。
 *
 * 之前把锁屏层塞进 MainActivity 的 decorView，实测会排在 libGDX 的 SurfaceView 之下/之外，
 * 锁了等于没锁（能继续点主界面）。独立 Activity 由 WindowManager 保证在最上层，
 * 并且天然挡住返回键与所有主界面点击。
 */
class KioskActivity : Activity() {
    companion object {
        @Volatile var current: KioskActivity? = null
        @Volatile var suppressRelock = false
        /** 跨线程安全收尾：Activity.finish() 必须在主线程调用。 */
        fun finishSelf() {
            android.os.Handler(android.os.Looper.getMainLooper()).post {
                runCatching { current?.finish() }
            }
        }
    }

    private var taps = 0
    private var holdFrom = 0L
    private val zzzHandler = android.os.Handler(android.os.Looper.getMainLooper())
    private var zzzView: TextView? = null

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        current = this
        window.addFlags(
            android.view.WindowManager.LayoutParams.FLAG_FULLSCREEN or
                android.view.WindowManager.LayoutParams.FLAG_LAYOUT_NO_LIMITS or
                android.view.WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON
        )
        runCatching {
            window.attributes = window.attributes.apply {
                layoutInDisplayCutoutMode = if (android.os.Build.VERSION.SDK_INT >= 30)
                    android.view.WindowManager.LayoutParams.LAYOUT_IN_DISPLAY_CUTOUT_MODE_ALWAYS
                else android.view.WindowManager.LayoutParams.LAYOUT_IN_DISPLAY_CUTOUT_MODE_SHORT_EDGES
            }
        }
        @Suppress("DEPRECATION")
        window.decorView.systemUiVisibility = (
            View.SYSTEM_UI_FLAG_LAYOUT_STABLE or
                View.SYSTEM_UI_FLAG_LAYOUT_HIDE_NAVIGATION or
                View.SYSTEM_UI_FLAG_LAYOUT_FULLSCREEN or
                View.SYSTEM_UI_FLAG_HIDE_NAVIGATION or
                View.SYSTEM_UI_FLAG_FULLSCREEN or
                View.SYSTEM_UI_FLAG_IMMERSIVE_STICKY
            )

        val root = FrameLayout(this).apply {
            setBackgroundColor(0xF00B0F18.toInt())
            isClickable = true
        }
        val center = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            gravity = Gravity.CENTER
            layoutParams = FrameLayout.LayoutParams(-1, -1)
        }
        center.addView(TextView(this).apply {
            text = "终端已锁定"
            setTextColor(0xFFEAF6FF.toInt())
            textSize = 30f
            letterSpacing = 0.08f
            gravity = Gravity.CENTER
        })
        center.addView(TextView(this).apply {
            text = "不要乱动哦，长按 2 秒或连点 5 次唤醒密码"
            setTextColor(0xFF7F93AE.toInt())
            textSize = 10.5f
            setPadding(0, dp(10), 0, 0)
            gravity = Gravity.CENTER
        })
        val zzz = TextView(this).apply {
            text = "Zzz…"
            setTextColor(0xFFB8D8FF.toInt())
            textSize = 20f
            setPadding(0, dp(26), 0, 0)
            gravity = Gravity.CENTER
        }
        center.addView(zzz)
        zzzView = zzz
        root.addView(center)
        root.setOnTouchListener { _, ev ->
            when (ev.actionMasked) {
                android.view.MotionEvent.ACTION_DOWN -> holdFrom = android.os.SystemClock.uptimeMillis()
                android.view.MotionEvent.ACTION_UP -> {
                    if (holdFrom > 0L && android.os.SystemClock.uptimeMillis() - holdFrom >= 650L) {
                        holdFrom = 0L
                        taps = 0
                        askPin()
                        return@setOnTouchListener true
                    }
                    holdFrom = 0L
                }
            }
            false
        }
        root.setOnClickListener {
            taps++
            if (taps >= 5) {
                taps = 0
                askPin()
            }
        }
        setContentView(root)
        root.post {
            // 锁定页铺到物理边缘：横屏挖孔在左，窗口仍会按安全区内缩约 86px。
            val cut = if (android.os.Build.VERSION.SDK_INT >= 28) window.decorView.rootWindowInsets?.displayCutout else null
            val left = cut?.safeInsetLeft ?: 0
            if (left > 0) {
                val dm = resources.displayMetrics
                window.attributes = window.attributes.apply {
                    width = dm.widthPixels + left * 2
                    x = -left
                    gravity = android.view.Gravity.TOP or android.view.Gravity.START
                }
            }
        }
        if (!prefs().kioskLocked) finish()
        startZzz(zzz)
    }

    private fun startZzz(v: TextView) {
        v.animate().translationY(-dp(14).toFloat()).alpha(0.25f)
            .setDuration(1600)
            .setInterpolator(android.view.animation.AccelerateDecelerateInterpolator())
            .withEndAction {
                v.translationY = 0f
                v.alpha = 1f
                if (!isFinishing) startZzz(v)
            }.start()
    }

    private fun prefs() = Prefs(this)

    private fun pin(): String =
        getSharedPreferences("seele_kiosk", MODE_PRIVATE).getString("pin", "2468") ?: "2468"

    private fun askPin() {
        val dlg = Dialog(this)
        dlg.requestWindowFeature(android.view.Window.FEATURE_NO_TITLE)
        val root = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            background = HoloMemoryPanelDrawable(this@KioskActivity)
            setPadding(dp(20), dp(18), dp(20), dp(18))
        }
        root.addView(TextView(this).apply {
            text = "退出终端锁定"
            textSize = 15f
            setTypeface(typeface, android.graphics.Typeface.BOLD)
            setTextColor(Theme.ink)
        })
        root.addView(TextView(this).apply {
            text = "输入紧急解锁密码"
            textSize = 11f
            setTextColor(Theme.muted)
            setPadding(0, dp(4), 0, dp(12))
        })
        val input = EditText(this).apply {
            hint = "密码"
            setHintTextColor(Theme.muted)
            setTextColor(Theme.ink)
            textSize = 13f
            setSingleLine(true)
            inputType = android.text.InputType.TYPE_CLASS_NUMBER
            background = pill(Theme.inputBg, 12, Theme.inputStroke)
            setPadding(dp(12), dp(10), dp(12), dp(10))
        }
        root.addView(input, LinearLayout.LayoutParams(-1, dp(44)))
        val row = LinearLayout(this).apply {
            orientation = LinearLayout.HORIZONTAL
            setPadding(0, dp(14), 0, 0)
        }
        row.addView(flatButton("取消", false) { dlg.dismiss() },
            LinearLayout.LayoutParams(0, dp(42), 1f).apply { marginEnd = dp(10) })
        row.addView(flatButton("确认解锁", true) {
            if (input.text.toString().trim() == pin()) {
                dlg.dismiss()
                unlock()
            } else {
                Toast.makeText(this, "密码不对", Toast.LENGTH_SHORT).show()
            }
        }, LinearLayout.LayoutParams(0, dp(42), 1f))
        root.addView(row)
        dlg.setContentView(root)
        dlg.window?.setBackgroundDrawable(ColorDrawable(0x00000000))
        dlg.window?.setDimAmount(0.75f)
        dlg.setOnDismissListener { }
        dlg.show()
        dlg.window?.setLayout((resources.displayMetrics.widthPixels * 0.62f).toInt(), ViewGroup.LayoutParams.WRAP_CONTENT)
    }

    private fun pill(color: Int, radiusDp: Int, stroke: Int? = null): android.graphics.drawable.GradientDrawable =
        android.graphics.drawable.GradientDrawable().apply {
            cornerRadius = dp(radiusDp).toFloat()
            setColor(color)
            if (stroke != null) setStroke(1, stroke)
        }

    private fun flatButton(text: String, primary: Boolean, onClick: () -> Unit): TextView =
        TextView(this).apply {
            this.text = text
            gravity = Gravity.CENTER
            textSize = 12.5f
            isClickable = true
            setTextColor(if (primary) 0xFF1A1020.toInt() else Theme.muted)
            background = if (primary) pill(Theme.accent, 10) else pill(0x22FFFFFF, 10, Theme.inputStroke)
            setOnClickListener { onClick() }
        }
    private fun unlock() {
        prefs().kioskLocked = false
        suppressRelock = true
        val i = Intent(this, MainActivity::class.java)
        i.addFlags(Intent.FLAG_ACTIVITY_REORDER_TO_FRONT or Intent.FLAG_ACTIVITY_CLEAR_TOP)
        runCatching { startActivity(i) }
        finish()
    }

    @Deprecated("Deprecated in Java")
    override fun onBackPressed() {
        // 锁定状态下返回键无效
    }

    override fun onPause() {
        super.onPause()
        // 锁定时不允许被其它界面盖住后就不回来：只要还锁着，就回到最前。
        if (prefs().kioskLocked) {
            val i = Intent(this, KioskActivity::class.java)
            i.addFlags(Intent.FLAG_ACTIVITY_REORDER_TO_FRONT)
            runCatching { startActivity(i) }
        }
    }

    override fun onDestroy() {
        if (current === this) current = null
        super.onDestroy()
    }

    private fun dp(v: Int): Int = (v * resources.displayMetrics.density).toInt()
}
