import re
from pathlib import Path

p = Path(r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest\android\app\src\main\java\com\seele\agest\MainActivity.kt")
s = p.read_text(encoding="utf-8")
start = s.index("    private fun showSettings() {")
end = s.index("    private fun enterKiosk() {")
new = r'''    private fun showSettings() {
        val dialog = Dialog(this)
        val b = DialogSettingsBinding.inflate(layoutInflater)
        dialog.setContentView(b.root)

        b.tvSettingsVersion.text = AppInfo.shortVersion
        b.tvVersion.text = "版本 ${AppInfo.versionLabel}"
        b.etBase.setText(prefs.baseUrl)
        b.etToken.setText(prefs.token)
        b.etKey.setText("")
        b.etKey.hint = if (prefs.deepseekKey.isNotBlank()) {
            "已保存；留空保持不变"
        } else {
            "sk-...（留空 = Mock 回复）"
        }

        b.btnCancelSettings.setOnClickListener { dialog.dismiss() }
        b.btnSaveSettings.setOnClickListener {
            saveSettings(b)
            dialog.dismiss()
        }
        b.btnClearMemory.setOnClickListener {
            memory.clear()
            binding.tvDialog.visibility = View.GONE
            Toast.makeText(this, "对话记忆已清空", Toast.LENGTH_SHORT).show()
        }
        b.tvHelp.setOnClickListener { showDoc("使用说明", "HELP.md") }
        b.tvLegal.setOnClickListener { showDoc("法律与版权", "LEGAL.md") }
        b.tvPrivacy.setOnClickListener { showDoc("隐私说明", "PRIVACY.md") }
        b.tvChangelog.setOnClickListener { showDoc("更新日志", "CHANGELOG.md") }

        dialog.setOnShowListener {
            dialog.window?.setBackgroundDrawable(ColorDrawable(Color.TRANSPARENT))
            dialog.window?.setLayout(
                (resources.displayMetrics.widthPixels * 0.58f).toInt(),
                (resources.displayMetrics.heightPixels * 0.82f).toInt()
            )
        }
        dialog.show()
    }

    private fun saveSettings(b: DialogSettingsBinding) {
        prefs.baseUrl = b.etBase.text.toString().ifBlank { Prefs.DEFAULT_BASE }
        prefs.token = b.etToken.text.toString().ifBlank { Prefs.DEFAULT_TOKEN }
        val newKey = b.etKey.text.toString()
        if (newKey.isNotBlank()) prefs.deepseekKey = newKey
        prefs.lastEventId = 0

        client.close()
        client = BridgeClient(prefs.baseUrl, prefs.token)
        voice.shutdown()
        initVoice()
        agent.shutdown()
        initAgent()
        EventRepository.clear()
        restartAssistant()
        updateStatus()
        Toast.makeText(this, "设置已保存，已重连", Toast.LENGTH_SHORT).show()
    }

    private fun showDoc(title: String, asset: String) {
        val text = runCatching {
            assets.open("docs/$asset").bufferedReader().use { it.readText() }
        }.getOrElse { "文档缺失：$asset" }
        val pad = (18 * resources.displayMetrics.density).toInt()
        val tv = TextView(this).apply {
            this.text = text
            setTextSize(13f)
            setTextColor(ContextCompat.getColor(this@MainActivity, R.color.ink))
            setLineSpacing(4f, 1f)
            setPadding(pad, pad / 2, pad, pad / 2)
        }
        val scroll = ScrollView(this).apply { addView(tv) }
        val d = AlertDialog.Builder(this)
            .setTitle(title)
            .setView(scroll)
            .setPositiveButton("知道了", null)
            .create()
        d.setOnShowListener {
            d.window?.setLayout(
                (resources.displayMetrics.widthPixels * 0.72f).toInt(),
                (resources.displayMetrics.heightPixels * 0.84f).toInt()
            )
        }
        d.show()
    }

'''
s = s[:start] + new + s[end:]
p.write_text(s, encoding="utf-8")
print("patched", len(s))
