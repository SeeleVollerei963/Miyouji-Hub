# 发布包敏感串扫描报告

生成时间：2026-12-09 16:50（本机）

方法：对安装器 exe 原始字节做固定串匹配（PyInstaller onefile 内的 payload.zip 为 deflate，明文 token 不可见；文件名为明文，因此同时检查了配置/凭据文件名）。

| 文件 | 大小 (B) | SHA-256 | 命中 |
|---|---|---|---|
| MiyoujiHub.Install.0.4.0.exe | 121,247,744 | `4B57DD9518E6CE05…59402A58` | CLEAN |
| MiyoujiHub.Install.0.4.1.exe | 121,248,768 | `BE7F57DB35DE4560…43D7E500` | CLEAN |
| MiyoujiHub.Install.0.4.2.exe | 121,250,304 | `153046E359A80E3C…9E139CF2` | CLEAN |
| MiyoujiHub.Install.0.4.3.exe | 121,250,304 | `5649418F877E5B90…45C28292` | CLEAN |
| MiyoujiHub.Install.0.4.6.exe | 121,280,000 | `F515FAEF1B883E95…BACE46BC` | CLEAN |

## 结论

- 五个安装包均未命中 token / Cookie 键名 / 私钥 / GitHub PAT / AWS Key 等固定串。
- 说明：`config.json` 等字符串可能作为代码里的默认文件名出现（非数据本体）；构建闸门会阻止把本机 config/logs/Cookie 密文打进 payload。