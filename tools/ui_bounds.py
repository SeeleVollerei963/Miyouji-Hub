import xml.etree.ElementTree as ET
import sys
p = r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest\android\screenshots\ui4.xml"
root = ET.parse(p).getroot()
for node in root.iter('node'):
    t = node.get('text') or ''
    if any(k in t for k in ['驾驶舱', '圣遗物', '配装', '周报', '剧场', '桥管家', '截图问答', '语音待办', '工具箱']):
        print(repr(t), node.get('bounds'), node.get('clickable'))
