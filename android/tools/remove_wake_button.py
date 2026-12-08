from pathlib import Path

p = Path(r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest\android\app\src\main\java\com\seele\agest\MainActivity.kt")
s = p.read_text(encoding="utf-8")
s = s.replace("        updateWakeButton()\n", "")
old = '''    private fun updateWakeButton() {
        binding.btnWake.text = if (prefs.wakeEnabled) "唤醒:开" else "唤醒:关"
        binding.btnWake.setTextColor(
            ContextCompat.getColor(this, if (prefs.wakeEnabled) R.color.green else R.color.muted)
        )
    }

'''
s = s.replace(old, "")
p.write_text(s, encoding="utf-8")
print("removed wake button helper")
