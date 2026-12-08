# -*- coding: utf-8 -*-
from pathlib import Path
p=Path(r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest\android\app\src\main\java\com\seele\agest\MainActivity.kt")
s=p.read_text(encoding="utf-8")
s=s.replace('''                textSize = 16f
                setTypeface(typeface, android.graphics.Typeface.BOLD)
            })
            card.addView(TextView(this).apply {
                text = mode.hint''','''                textSize = 16f
                gravity = Gravity.CENTER
                setTypeface(typeface, android.graphics.Typeface.BOLD)
            }, LinearLayout.LayoutParams(-1, -2))
            card.addView(TextView(this).apply {
                text = mode.hint''')
s=s.replace('''                maxLines = 2
                gravity = Gravity.CENTER
            })
            val lp = GridLayout.LayoutParams(''','''                maxLines = 2
                gravity = Gravity.CENTER
            }, LinearLayout.LayoutParams(-1, -2))
            val lp = GridLayout.LayoutParams(''')
s=s.replace('''            val w = minOf(dp(560), (dm.widthPixels * 0.72f).toInt())''','''            val w = minOf(dp(620), (dm.widthPixels * 0.66f).toInt())''')
p.write_text(s,encoding="utf-8")
print("scene card centered")
