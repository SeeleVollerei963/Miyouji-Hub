from pathlib import Path

p = Path(r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest\android\app\src\main\java\com\seele\agest\MainActivity.kt")
s = p.read_text(encoding="utf-8")
s = s.replace("    private var topMenu: PopupWindow? = null\n", "    private var menuOverlay: FrameLayout? = null\n")
s = s.replace("import android.widget.PopupWindow\n", "")
s = s.replace("import android.graphics.drawable.ColorDrawable\n", "")

start = s.index("    private fun toggleTopMenu() {")
end = s.index("    private inline fun dismissMenuThen", start)
new = r'''    private fun toggleTopMenu() {
        if (menuOverlay != null) {
            dismissMenu()
        } else {
            showTopMenu()
        }
    }

    private fun showTopMenu() {
        if (isFinishing || isDestroyed) return
        val b = PopupMenuBinding.inflate(layoutInflater)
        val density = resources.displayMetrics.density
        val width = (200 * density).toInt()
        val height = minOf(
            (230 * density).toInt(),
            (resources.displayMetrics.heightPixels * 0.72f).toInt()
        )

        b.tvMenuSubtitle.text = "${AppInfo.APP_NAME} · 本地终端"
        b.rowSkin.text = "当前皮肤 · ${SpineSkins.byIndex(prefs.skinIndex).name}"
        b.rowWake.text = "唤醒词 · ${if (prefs.wakeEnabled) "开" else "关"}"
        b.rowWake.setTextColor(
            ContextCompat.getColor(this, if (prefs.wakeEnabled) R.color.green else R.color.muted)
        )
        b.tvPopupVersion.text = "${AppInfo.shortVersion} · 查看更新"

        b.tvHomepage.setOnClickListener {
            dismissMenuThen { showProfile() }
        }
        b.rowListen.setOnClickListener {
            dismissMenuThen { startListening() }
        }
        b.rowTest.setOnClickListener {
            dismissMenuThen { sendTest() }
        }
        b.rowConnect.setOnClickListener {
            dismissMenuThen { showSettings() }
        }
        b.rowSkin.setOnClickListener {
            dismissMenuThen { showSkinPicker() }
        }
        b.rowWake.setOnClickListener {
            dismissMenuThen { toggleWake() }
        }
        b.rowMemory.setOnClickListener {
            dismissMenuThen {
                memory.clear()
                binding.tvDialog.visibility = View.GONE
                Toast.makeText(this, "对话记忆已清空", Toast.LENGTH_SHORT).show()
            }
        }
        b.rowHelp.setOnClickListener {
            dismissMenuThen { showDoc("使用说明", "HELP.md") }
        }
        b.rowLegal.setOnClickListener {
            dismissMenuThen { showDoc("法律与版权", "LEGAL.md") }
        }
        b.rowPrivacy.setOnClickListener {
            dismissMenuThen { showDoc("隐私说明", "PRIVACY.md") }
        }
        b.rowChangelog.setOnClickListener {
            dismissMenuThen { showDoc("更新日志", "CHANGELOG.md") }
        }
        b.rowLock.setOnClickListener {
            dismissMenuThen { enterKiosk() }
        }
        b.tvPopupVersion.setOnClickListener {
            dismissMenuThen { showDoc("更新日志", "CHANGELOG.md") }
        }

        // 用 Activity 内的 overlay，不再开 PopupWindow。
        // PopupWindow 是独立窗口，打开时会让华为的 display cutout 重新变黑。
        val card = b.root
        card.isClickable = true
        card.elevation = 10f * density

        val overlay = FrameLayout(this).apply {
            isClickable = true
            setBackgroundColor(android.graphics.Color.TRANSPARENT)
            setOnClickListener { dismissMenu() }
        }

        val buttonLoc = IntArray(2)
        val rootLoc = IntArray(2)
        binding.btnMenu.getLocationOnScreen(buttonLoc)
        binding.root.getLocationOnScreen(rootLoc)
        val x = (buttonLoc[0] - rootLoc[0]).coerceAtLeast(0)
        val y = buttonLoc[1] - rootLoc[1] + binding.btnMenu.height + (4 * density).toInt()
        val maxX = (binding.root.width - width).coerceAtLeast(0)
        val maxY = (binding.root.height - height).coerceAtLeast(0)
        val params = FrameLayout.LayoutParams(width, height).apply {
            leftMargin = x.coerceAtMost(maxX)
            topMargin = y.coerceAtMost(maxY)
        }
        overlay.addView(card, params)
        binding.root.addView(
            overlay,
            FrameLayout.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT,
                ViewGroup.LayoutParams.MATCH_PARENT
            )
        )
        menuOverlay = overlay
    }

    @Deprecated("Deprecated in Java")
    override fun onBackPressed() {
        if (menuOverlay != null) {
            dismissMenu()
        } else {
            super.onBackPressed()
        }
    }

'''
s = s[:start] + new + s[end:]
s = s.replace('''    private inline fun dismissMenuThen(action: () -> Unit) {
        topMenu?.dismiss()
        topMenu = null
        action()
    }
''', '''    private fun dismissMenu() {
        menuOverlay?.let { binding.root.removeView(it) }
        menuOverlay = null
    }

    private inline fun dismissMenuThen(action: () -> Unit) {
        dismissMenu()
        action()
    }
''')
p.write_text(s, encoding="utf-8")
print("menu overlay patched")

