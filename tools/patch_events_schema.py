# -*- coding: utf-8 -*-
"""解析 PC 桥的真实事件 schema：event/message/id，seq 取最大 id，事件名译成中文。"""
import io

L = r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest\watch\src\link.cpp"
s = io.open(L, encoding="utf-8").read()

old = '''  g_seq = doc["seq"] | g_seq;
  int n = 0;
  for (JsonObject ev : doc["events"].as<JsonArray>()) {
    const char *text = ev["text"] | "";
    if (text[0]) {
      ui::push_event(text, ev["kind"] | 2);
      n++;
    }
  }
  Serial.printf("[events] seq=%d new=%d\\n", g_seq, n);'''

new = '''  // 桥的 schema：{"ok":true,"events":[{"id":1,"event":"dragon.end","message":"..."}]}
  int n = 0;
  int max_id = g_seq;
  for (JsonObject ev : doc["events"].as<JsonArray>()) {
    int id = ev["id"] | 0;
    if (id > max_id) max_id = id;
    if (id <= g_seq) continue;  // 已经推过的不要再弹
    const char *name = ev["event"] | "";
    const char *text = zh_event(name);
    if (text && text[0]) {
      ui::push_event(text, kind_of(name));
      n++;
    }
  }
  g_seq = max_id;
  Serial.printf("[events] seq=%d new=%d\\n", g_seq, n);'''

assert old in s
s = s.replace(old, new)

helper = '''
// 把桥的英文事件名翻成表盘上能看懂的中文；未知事件直接显示原名
static const char *zh_event(const char *name) {
  if (!name) return "";
  if (!strcmp(name, "dragon.end")) return "委托完成";
  if (!strcmp(name, "resin.full")) return "树脂已满";
  if (!strcmp(name, "resin.half")) return "树脂过半";
  if (!strcmp(name, "stamina.full")) return "体力已满";
  if (!strcmp(name, "expedition.end")) return "派遣完成";
  return name;
}

static int kind_of(const char *name) {
  if (!name) return 0;
  if (!strcmp(name, "resin.full") || !strcmp(name, "resin.half")) return 1;
  if (!strcmp(name, "stamina.full")) return 2;
  return 0;
}

void http_get_events() {'''
s = s.replace("\nvoid http_get_events() {", helper, 1)

io.open(L, "w", encoding="utf-8", newline="\n").write(s)
print("ok")
