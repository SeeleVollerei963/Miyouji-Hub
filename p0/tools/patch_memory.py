# -*- coding: utf-8 -*-
from pathlib import Path

p = Path(r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest\android\app\src\main\java\com\seele\agest\MainActivity.kt")
s = p.read_text(encoding="utf-8")
start = s.index("    private fun showLocalMemoryDialog() {")
end = s.index("    private fun showWeatherDialog()", start)
new = '''    private fun showLocalMemoryDialog() {
        val density = resources.displayMetrics.density
        fun dp(v: Int) = (v * density).toInt()
        val root = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            setPadding(dp(18), dp(12), dp(18), dp(10))
        }
        root.addView(TextView(this).apply {
            text = "本地记忆"
            setTextColor(ContextCompat.getColor(this@MainActivity, R.color.ink))
            textSize = 18f
            setTypeface(typeface, android.graphics.Typeface.BOLD)
        })
        val store = MemoryStore.get(this)
        val profile = store.profilePrompt()
        root.addView(TextView(this).apply {
            text = if (profile.isBlank()) {
                "画像：还没形成。多说几句“叫我…/我一般…睡/我主玩…/我讨厌…”，会自动记下来。"
            } else {
                profile + "\\n共 ${store.allFacts().size} 条长期记忆，按话题检索注入。"
            }
            setTextColor(ContextCompat.getColor(this@MainActivity, R.color.muted))
            textSize = 9f
            maxLines = 8
            setPadding(0, dp(3), 0, dp(6))
        })

        fun makeField(label: String, value: String): Pair<LinearLayout, EditText> {
            val box = LinearLayout(this).apply {
                orientation = LinearLayout.VERTICAL
            }
            box.addView(TextView(this).apply {
                text = label
                setTextColor(ContextCompat.getColor(this@MainActivity, R.color.muted))
                textSize = 10f
            })
            val input = EditText(this).apply {
                setText(value)
                setSingleLine()
                setTextColor(ContextCompat.getColor(this@MainActivity, R.color.ink))
                setHintTextColor(ContextCompat.getColor(this@MainActivity, R.color.muted))
                setBackgroundResource(R.drawable.bg_row)
                setPadding(dp(9), dp(2), dp(9), dp(2))
                textSize = 12f
            }
            box.addView(input, LinearLayout.LayoutParams(-1, dp(42)).apply { topMargin = dp(2) })
            return box to input
        }

        val grid = GridLayout(this).apply {
            columnCount = 2
            rowCount = 2
            alignmentMode = GridLayout.ALIGN_BOUNDS
        }
        val (cityBox, city) = makeField("城市", prefs.memoryCity)
        val (drinkBox, drink) = makeField("饮品", prefs.memoryDrink)
        val (sleepBox, sleep) = makeField("睡眠", prefs.memorySleep)
        val (focusBox, focus) = makeField("专注", prefs.memoryFocus)
        fun addCell(box: LinearLayout, row: Int, col: Int) {
            val lp = GridLayout.LayoutParams(
                GridLayout.spec(row, 1f),
                GridLayout.spec(col, 1f)
            ).apply {
                width = 0
                height = ViewGroup.LayoutParams.WRAP_CONTENT
                setMargins(dp(4), dp(4), dp(4), dp(4))
            }
            grid.addView(box, lp)
        }
        addCell(cityBox, 0, 0)
        addCell(drinkBox, 0, 1)
        addCell(sleepBox, 1, 0)
        addCell(focusBox, 1, 1)
        root.addView(grid)

        val (noteBox, note) = makeField("备注", prefs.memoryNote)
        root.addView(noteBox, LinearLayout.LayoutParams(-1, -2).apply { topMargin = dp(4) })

        val dialog = Dialog(this)
        val actions = LinearLayout(this).apply {
            orientation = LinearLayout.HORIZONTAL
            gravity = Gravity.END
            setPadding(dp(20), dp(8), dp(20), dp(12))
        }
        val clear = Button(this).apply {
            text = "清空"
            textSize = 13f
            setTextColor(ContextCompat.getColor(this@MainActivity, R.color.rose))
            setBackgroundResource(R.drawable.bg_button)
        }
        val save = Button(this).apply {
            text = "保存"
            textSize = 13f
            setTextColor(ContextCompat.getColor(this@MainActivity, R.color.gold))
            setBackgroundResource(R.drawable.bg_button)
        }
        actions.addView(clear, LinearLayout.LayoutParams(0, dp(42), 1f).apply { marginEnd = dp(8) })
        actions.addView(save, LinearLayout.LayoutParams(0, dp(42), 1f))

        val scroll = ScrollView(this).apply {
            addView(root, ViewGroup.LayoutParams(-1, -2))
        }
        val container = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            setBackgroundResource(R.drawable.bg_dialog)
            addView(scroll, LinearLayout.LayoutParams(-1, 0, 1f))
            addView(actions, LinearLayout.LayoutParams(-1, -2))
        }
        dialog.setContentView(container)
        clear.setOnClickListener {
            LocalMemory.clear(this)
            city.setText("")
            drink.setText("")
            sleep.setText("")
            focus.setText("")
            note.setText("")
            Toast.makeText(this, "长期记忆已清空", Toast.LENGTH_SHORT).show()
        }
        save.setOnClickListener {
            prefs.memoryCity = city.text.toString()
            prefs.memoryDrink = drink.text.toString()
            prefs.memorySleep = sleep.text.toString()
            prefs.memoryFocus = focus.text.toString()
            prefs.memoryNote = note.text.toString()
            dialog.dismiss()
            Toast.makeText(this, "本地记忆已保存", Toast.LENGTH_SHORT).show()
        }
        dialog.setOnShowListener {
            dialog.window?.setBackgroundDrawableResource(R.drawable.bg_dialog)
            val dm = resources.displayMetrics
            val w = minOf(dp(640), (dm.widthPixels * 0.80f).toInt())
            val h = (dm.heightPixels * 0.82f).toInt()
            dialog.window?.setLayout(w, h)
        }
        dialog.show()
    }

'''
p.write_text(s[:start] + new + s[end:], encoding="utf-8")
print("patched memory dialog", len(new))
