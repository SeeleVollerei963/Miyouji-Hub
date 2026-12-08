from pathlib import Path

p = Path(r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest\android\app\src\main\java\com\seele\agest\MainActivity.kt")
s = p.read_text(encoding="utf-8")
s = s.replace('        if (skin.assetBase == "SeeleSpine04")\n            bundle.hideSlotsStartingWith("发饰-珊瑚")\n', "")
p.write_text(s, encoding="utf-8")

l = Path(r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest\android\app\src\main\res\layout-land\activity_main.xml")
x = l.read_text(encoding="utf-8")
x = x.replace('android:layout_weight="6"', 'android:layout_weight="5"', 1)
x = x.replace('android:layout_weight="5" />', 'android:layout_weight="6" />', 1)
l.write_text(x, encoding="utf-8")
print("done")
