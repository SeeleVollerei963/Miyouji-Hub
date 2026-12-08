# -*- coding: utf-8 -*-
from pathlib import Path

p = Path(r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest\android\app\src\main\java\com\seele\agest\MainActivity.kt")
s = p.read_text(encoding="utf-8")
start = s.index("    private fun showSceneDialog() {")
end = s.index("    fun applyAgentScene(", start)
new = '''    private fun showSceneDialog() {
        val density = resources.displayMetrics.density
        fun dp(v: Int) = (v * density).toInt()
        val root = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            setPadding(dp(18), dp(12), dp(18), dp(14))
        }
        val dialog = Dialog(this)
        val header = LinearLayout(this).apply {
            orientation = LinearLayout.HORIZONTAL
            gravity = Gravity.CENTER_VERTICAL
        }
        header.addView(TextView(this).apply {
            text = "选择场景"
            setTextColor(ContextCompat.getColor(this@MainActivity, R.color.ink))
            textSize = 18f
            setTypeface(typeface, android.graphics.Typeface.BOLD)
        }, LinearLayout.LayoutParams(0, -2, 1f))
        header.addView(TextView(this).apply {
            text = "关闭"
            setTextColor(ContextCompat.getColor(this@MainActivity, R.color.muted))
            textSize = 10f
            setBackgroundResource(R.drawable.bg_nav_item)
            setPadding(dp(8), dp(4), dp(8), dp(4))
            setOnClickListener { dialog.dismiss() }
        })
        root.addView(header)
        root.addView(TextView(this).apply {
            text = "只调整亮度与提示，不操作游戏。"
            setTextColor(ContextCompat.getColor(this@MainActivity, R.color.muted))
            textSize = 9f
            setPadding(0, dp(2), 0, dp(8))
        })
        val grid = GridLayout(this).apply {
            columnCount = 2
            rowCount = 2
            alignmentMode = GridLayout.ALIGN_BOUNDS
        }
        for (mode in SceneMode.values()) {
            val selected = prefs.sceneMode == mode.id
            val card = LinearLayout(this).apply {
                orientation = LinearLayout.VERTICAL
                gravity = Gravity.CENTER
                setPadding(dp(12), dp(8), dp(12), dp(8))
                background = GradientDrawable().apply {
                    cornerRadius = dp(14).toFloat()
                    setColor(Color.parseColor(if (selected) "#1B2A46" else "#121A2B"))
                    setStroke(
                        dp(if (selected) 2 else 1),
                        Color.parseColor(if (selected) "#9CCBFF" else "#22304A")
                    )
                }
                isClickable = true
                setOnClickListener {
                    applyScene(mode)
                    dialog.dismiss()
                }
            }
            card.addView(TextView(this).apply {
                text = if (selected) "● ${mode.label}" else mode.label
                setTextColor(
                    ContextCompat.getColor(
                        this@MainActivity,
                        if (selected) R.color.ice else R.color.ink
                    )
                )
                textSize = 16f
                setTypeface(typeface, android.graphics.Typeface.BOLD)
            })
            card.addView(TextView(this).apply {
                text = mode.hint
                setTextColor(ContextCompat.getColor(this@MainActivity, R.color.muted))
                textSize = 9f
                maxLines = 2
                gravity = Gravity.CENTER
            })
            val lp = GridLayout.LayoutParams(
                GridLayout.spec(GridLayout.UNDEFINED, 1f),
                GridLayout.spec(GridLayout.UNDEFINED, 1f)
            ).apply {
                width = 0
                height = dp(82)
                setMargins(dp(4), dp(4), dp(4), dp(4))
            }
            grid.addView(card, lp)
        }
        root.addView(grid)
        dialog.setContentView(root)
        dialog.setOnShowListener {
            dialog.window?.setBackgroundDrawableResource(R.drawable.bg_dialog)
            val dm = resources.displayMetrics
            val w = minOf(dp(560), (dm.widthPixels * 0.72f).toInt())
            dialog.window?.setLayout(w, ViewGroup.LayoutParams.WRAP_CONTENT)
        }
        dialog.show()
    }

'''
p.write_text(s[:start] + new + s[end:], encoding="utf-8")
print("patched scene dialog", len(new))
