import io
P = r"watch/README.md"
s = io.open(P, encoding="utf-8").read()
old_start = s.find("| 操作 | 位置 | 结果 |")
old_end = s.find("30 秒无操作自动进 AOD")
new = """| 操作 | 位置 | 结果 |
|---|---|---|
| 左滑 / 右滑 | 任意页 | 下一页 / 上一页（表盘→树脂→事件→语音→皮肤→闹钟） |
| **上滑** | 任意页 | 直接跳到「事件」页 |
| 下滑 | 非表盘页 | 回表盘 |
| **双击** | 任意页 | 回表盘 |
| **长按 >700ms** | **表盘** | 打开设置层 |
| 长按 >700ms | 其它页 | 开始录音（松手结束并上传） |
| 点按小人 | 表盘 | 随机动作 + 轻音效 |
| 点电量区 / 铃铛区 | 表盘 | 打开/关闭设置层 |
| BOOT 短按 | 任意 | 下一页 |
| BOOT 长按 1.2s | 任意 | 语音（按住说话） |
| PWR 短按 | 亮屏时 / AOD 时 | 进 AOD / 亮屏 |
| PWR 长按 1.2s | 任意 | 打开设置层 |

判定细节：滑动位移到 **45px 立即触发**（不等抬手）；抬手时若位移 <30px 且按压 <260ms 记一次"轻点"，两次轻点间隔 <340ms、位置差 <46px 判为双击。

"""
s = s[:old_start] + new + s[old_end:]
io.open(P, "w", encoding="utf-8", newline="\n").write(s)
print("README gestures updated")
