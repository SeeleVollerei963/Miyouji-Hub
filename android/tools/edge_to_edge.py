from pathlib import Path

p = Path(r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest\android\app\src\main\java\com\seele\agest\MainActivity.kt")
s = p.read_text(encoding="utf-8")
s = s.replace("        applySafeInsets()\n", "")
start = s.index("    /**\n     * 华为 Nova 3e 横屏时刘海在左侧。")
end = s.index("    override fun onWindowFocusChanged", start)
s = s[:start] + s[end:]
s = s.replace("import androidx.core.view.ViewCompat\n", "")
s = s.replace("import androidx.core.view.WindowInsetsCompat\n", "")
s = s.replace(
    "bundle.fitToBody(VIEW_W / 2f, 36f, VIEW_H * 0.82f * skin.fitFactor, VIEW_W * 1.10f)",
    "bundle.fitToBody(VIEW_W * 0.72f, 36f, VIEW_H * 0.82f * skin.fitFactor, VIEW_W * 1.10f)",
)
p.write_text(s, encoding="utf-8")
print("removed safe insets, moved spine right")
