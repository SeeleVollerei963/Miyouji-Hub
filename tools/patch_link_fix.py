# -*- coding: utf-8 -*-
"""补齐 link.cpp 重构后漏掉的前置声明与辅助函数。"""
import io

P = r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest\watch\src\link.cpp"
s = io.open(P, encoding="utf-8").read()

if "uint32_t g_next_events_check" not in s:
    s = s.replace(
        "uint32_t g_next_heartbeat = 0;",
        "uint32_t g_next_heartbeat = 0;\nuint32_t g_next_events_check = 0;",
    )

HELPERS = """// 桥的事件名翻成中文；未知事件直接显示原名
static const char *zh_event(const char *name) {
  if (!name) return "";
  if (!strcmp(name, "dragon.end")) return "委托完成";
  if (!strcmp(name, "resin.full")) return "树脂已满";
  if (!strcmp(name, "resin.half")) return "树脂过半";
  if (!strcmp(name, "stamina.full")) return "体力已满";
  if (!strcmp(name, "expedition.end")) return "派遣完成";
  if (!strcmp(name, "watch.wake")) return "手表唤醒";
  if (!strcmp(name, "watch.boot")) return "手表开机";
  if (!strcmp(name, "watch.sleep")) return "手表休眠";
  return name;
}

static int kind_of(const char *name) {
  if (!name) return 0;
  if (!strcmp(name, "resin.full") || !strcmp(name, "resin.half")) return 1;
  if (!strcmp(name, "stamina.full")) return 2;
  return 0;
}

void http_get_events() {"""

if "static const char *zh_event" not in s:
    s = s.replace("void http_get_events() {", HELPERS, 1)

# on_json 在 RxCB 之前要用，补前置声明
if "void on_json(JsonDocument &doc);" not in s:
    s = s.replace("// ---------------------------------------------------------------- BLE 回调 ---",
                  "void on_json(JsonDocument &doc);  // 前置声明：RxCB 里要用\n\n"
                  "// ---------------------------------------------------------------- BLE 回调 ---", 1)

io.open(P, "w", encoding="utf-8", newline="\n").write(s)
print("ok")
