from pathlib import Path

p = Path(r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest\android\app\src\main\java\com\seele\agest\MainActivity.kt")
s = p.read_text(encoding="utf-8")
start = s.index("    private fun showSkinPicker() {")
end = s.index("    private fun togglePetMode()", start)
new = r'''    private fun showSkinPicker() {
        if (skinOverlay != null) return
        val b = DialogSkinBinding.inflate(layoutInflater)
        val density = resources.displayMetrics.density
        val cards = listOf(b.card0, b.card1, b.card2, b.card3)
        val names = listOf("愈生佑翎", "彼岸双生·白希", "死之律者", "死生之律者")
        val metas = listOf("星尘 · 雷", "量子 · 物理", "量子 · 冰", "异能 · 物理")
        val accents = listOf(R.color.green, R.color.gold, R.color.rose, R.color.ice)
        val nameViews = listOf(b.name0, b.name1, b.name2, b.name3)
        val metaViews = listOf(b.meta0, b.meta1, b.meta2, b.meta3)
        val stateViews = listOf(b.state0, b.state1, b.state2, b.state3)
        val badgeViews = listOf(b.badge0, b.badge1, b.badge2, b.badge3)

        cards.forEachIndexed { i, card ->
            nameViews[i].text = names[i]
            metaViews[i].text = metas[i]
            badgeViews[i].setTextColor(ContextCompat.getColor(this, accents[i]))
            val selected = i == prefs.skinIndex
            card.setBackgroundResource(
                if (selected) R.drawable.bg_skin_card_selected else R.drawable.bg_skin_card
            )
            stateViews[i].text = if (selected) "当前" else ""
            stateViews[i].setTextColor(ContextCompat.getColor(this, accents[i]))
            card.setOnClickListener {
                if (prefs.skinIndex != i) {
                    prefs.skinIndex = i
                    setSkin(i)
                    Toast.makeText(this, "已切换到 ${names[i]}", Toast.LENGTH_SHORT).show()
                }
                dismissSkinPicker()
            }
        }

        val overlay = FrameLayout(this).apply {
            setBackgroundColor(0x66000000)
            isClickable = true
            setOnClickListener { dismissSkinPicker() }
        }
        val card = b.root
        card.isClickable = true
        val width = minOf((560 * density).toInt(), binding.root.width - (24 * density).toInt())
        overlay.addView(
            card,
            FrameLayout.LayoutParams(width, ViewGroup.LayoutParams.WRAP_CONTENT, Gravity.CENTER)
        )
        (binding.root as ViewGroup).addView(
            overlay,
            FrameLayout.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT,
                ViewGroup.LayoutParams.MATCH_PARENT
            )
        )
        skinOverlay = overlay
        b.btnSkinClose.setOnClickListener { dismissSkinPicker() }
    }

    private fun dismissSkinPicker() {
        skinOverlay?.let { (binding.root as ViewGroup).removeView(it) }
        skinOverlay = null
    }

'''
s = s[:start] + new + s[end:]
s = s.replace(
    "    private var menuOverlay: FrameLayout? = null\n",
    "    private var menuOverlay: FrameLayout? = null\n    private var skinOverlay: FrameLayout? = null\n",
)
s = s.replace(
    "        if (menuOverlay != null) {\n            dismissMenu()\n        } else {\n            super.onBackPressed()\n        }",
    "        if (skinOverlay != null) {\n            dismissSkinPicker()\n        } else if (menuOverlay != null) {\n            dismissMenu()\n        } else {\n            super.onBackPressed()\n        }",
)
p.write_text(s, encoding="utf-8")
print("skin overlay patched")
