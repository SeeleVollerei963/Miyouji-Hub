# -*- coding: utf-8 -*-
"""语音输入改控制台：串口 `say <文本>` 把问题写进语音页，并给出本地答复 + 提示音。"""
import io

ROOT = r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest\watch\src"
MAIN = ROOT + r"\main.cpp"
UIH = ROOT + r"\ui_strings.h"

m = io.open(MAIN, encoding="utf-8").read()

helper = r'''
// ---------------------------------------------------------------- 控制台对话 ---
static void console_say(const char *text) {
  if (!text || !*text) return;
  snprintf(ui::m.voice_q, sizeof(ui::m.voice_q), "%s", text);

  const char *reply = "我在。控制台输入已经收到。";
  if (strstr(text, "树脂")) {
    reply = "树脂 118/200，大概 4 分钟后满。";
  } else if (strstr(text, "委托") || strstr(text, "每日")) {
    reply = "今天的委托 4/4，已经全部完成了。";
  } else if (strstr(text, "步") || strstr(text, "走")) {
    reply = "今天还没有走几步，记得起来动一动。";
  } else if (strstr(text, "时间") || strstr(text, "几点")) {
    reply = "看表盘最上面那行就是现在的时间。";
  } else if (strstr(text, "你好") || strstr(text, "在吗") || strstr(text, "希儿")) {
    reply = "我在呢。手表这边一切正常。";
  }
  snprintf(ui::m.voice_a, sizeof(ui::m.voice_a), "%s", reply);
  ui::set_page(ui::PAGE_VOICE);
  ui::set_expr(ui::EXPR_HAPPY);
  ui::toast(reply);
  hw::play_tone(880, 120);
  Serial.printf("[say] %s -> %s\n", text, reply);
}

'''

anchor = "void poll_serial() {"
assert anchor in m
if "console_say" not in m:
    m = m.replace(anchor, helper + anchor, 1)
    m = m.replace("static void audio_selftest();\n",
                  "static void audio_selftest();\nstatic void console_say(const char *text);\n", 1)

# 命令分支：say
if '!strcmp(cmd, "say")' not in m:
    a = '  } else if (!strcmp(cmd, "m")) {'
    assert a in m
    m = m.replace(a, '  } else if (!strcmp(cmd, "say")) {\n    console_say(arg ? arg : "");\n' + a, 1)

# help 里补一行
m = m.replace('Serial.println("  r        音频自测（录音 2s 后回放）");',
              'Serial.println("  r        音频自测（录音 2s 后回放）");\n'
              '  Serial.println("  say <文本> 控制台对话（语音硬件未通时的替代）");', 1)

io.open(MAIN, "w", encoding="utf-8", newline="\n").write(m)

u = io.open(UIH, encoding="utf-8").read()
u = u.replace('#define T_VOICE_TIP "录音走 WiFi；断网时先存 SD，联网后自动补发"',
              '#define T_VOICE_TIP "语音硬件未通：用串口 say <文本> 走控制台"')
io.open(UIH, "w", encoding="utf-8", newline="\n").write(u)
print("ok")
