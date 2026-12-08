# -*- coding: utf-8 -*-
from pathlib import Path

p = Path(r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest\android\app\src\main\java\com\seele\agest\MainActivity.kt")
s = p.read_text(encoding="utf-8")
start = s.index("    private fun showFocusDialog() {")
end = s.index("    private fun startFocus(", start)
new = '''    private fun showFocusDialog() {
        val density = resources.displayMetrics.density
        fun dp(v: Int) = (v * density).toInt()
        val active = focusEndAt > System.currentTimeMillis()
        var selected = 25
        val root = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            gravity = Gravity.CENTER_HORIZONTAL
            setPadding(dp(22), dp(14), dp(22), dp(14))
        }
        val dialog = Dialog(this)
        root.addView(TextView(this).apply {
            text = "专注模式"
            setTextColor(ContextCompat.getColor(this@MainActivity, R.color.ink))
            textSize = 18f
            setTypeface(typeface, android.graphics.Typeface.BOLD)
        })
        val status = TextView(this).apply {
            text = if (active) "专注进行中" else "选择时长，开始一段安静时间"
            setTextColor(ContextCompat.getColor(this@MainActivity, R.color.muted))
            textSize = 10f
            setPadding(0, dp(2), 0, dp(8))
        }
        root.addView(status)
        val timer = TextView(this).apply {
            text = if (active) "" else "25:00"
            setTextColor(ContextCompat.getColor(this@MainActivity, R.color.gold))
            textSize = 46f
            gravity = Gravity.CENTER
            setTypeface(android.graphics.Typeface.MONOSPACE, android.graphics.Typeface.BOLD)
            setPadding(0, dp(2), 0, dp(10))
        }
        root.addView(timer)

        val chips = LinearLayout(this).apply {
            orientation = LinearLayout.HORIZONTAL
            gravity = Gravity.CENTER
        }
        val chipViews = mutableListOf<Button>()
        fun paintChips() {
            for ((idx, b) in chipViews.withIndex()) {
                val on = idx == selected
                b.setTextColor(
                    ContextCompat.getColor(
                        this@MainActivity,
                        if (on) R.color.ice else R.color.muted
                    )
                )
                b.background = GradientDrawable().apply {
                    cornerRadius = dp(18).toFloat()
                    setColor(Color.parseColor(if (on) "#1B2A46" else "#121A2B"))
                    setStroke(
                        dp(if (on) 2 else 1),
                        Color.parseColor(if (on) "#9CCBFF" else "#22304A")
                    )
                }
            }
        }
        for (minutes in listOf(15, 25, 45, 60)) {
            val b = Button(this).apply {
                text = "${minutes}分"
                isAllCaps = false
                textSize = 11f
                setBackgroundResource(R.drawable.bg_button)
                isEnabled = !active
                setOnClickListener {
                    selected = minutes
                    timer.text = String.format(java.util.Locale.US, "%02d:00", minutes)
                    paintChips()
                }
            }
            chipViews.add(b)
            chips.addView(b, LinearLayout.LayoutParams(0, dp(38), 1f).apply {
                marginEnd = dp(5)
            })
        }
        root.addView(chips)
        paintChips()

        val action = Button(this).apply {
            isAllCaps = false
            textSize = 13f
            text = if (active) "停止专注" else "开始专注"
            setTextColor(
                ContextCompat.getColor(
                    this@MainActivity,
                    if (active) R.color.rose else R.color.gold
                )
            )
            setBackgroundResource(R.drawable.bg_button)
            setOnClickListener {
                if (active) {
                    stopFocus()
                } else {
                    startFocus(selected)
                }
                dialog.dismiss()
            }
        }
        root.addView(action, LinearLayout.LayoutParams(-1, dp(44)).apply { topMargin = dp(12) })

        val tick = object : Runnable {
            override fun run() {
                if (!dialog.isShowing) return
                val left = focusEndAt - System.currentTimeMillis()
                if (left > 0L) {
                    val sec = left / 1000L
                    timer.text = String.format(
                        java.util.Locale.US,
                        "%02d:%02d",
                        sec / 60,
                        sec % 60
                    )
                    uiHandler.postDelayed(this, 1000L)
                } else if (focusEndAt > 0L) {
                    timer.text = "00:00"
                    status.text = "完成"
                }
            }
        }
        dialog.setContentView(root)
        dialog.setOnShowListener {
            dialog.window?.setBackgroundDrawableResource(R.drawable.bg_dialog)
            dialog.window?.setLayout(dp(520), ViewGroup.LayoutParams.WRAP_CONTENT)
            if (active) tick.run()
        }
        dialog.setOnDismissListener { uiHandler.removeCallbacks(tick) }
        dialog.show()
    }

'''
p.write_text(s[:start] + new + s[end:], encoding="utf-8")
print("patched focus dialog", len(new))
