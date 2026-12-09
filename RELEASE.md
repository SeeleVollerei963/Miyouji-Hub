正式签名与 24 小时压测
正式签名
签名文件：`android/keystore/seele-release.jks`
别名：`seele`
密码：只保存在本机 `android/keystore.properties`，不写入文档、不提交
证书 SHA-256：`611f33a44f35e25cb75df7172b437959dc2fea2eb137e0d353c417e4e32f1083`
正式包：`android/dist/seele-agest-release.apk`
版本：0.5.0
已用 `apksigner verify` 验证通过
注意：
Release 与 Debug 签名不同，不能覆盖安装
安装 Release 前需要卸载 Debug，会清空本机设置、Cookie、对话记忆
keystore.properties` 和 `seele-release.jks` 必须一起备份，丢失后无法升级已安装版本
稳定性验证

- PC 端 24h 驻留验收见 [`docs/M4_ACCEPTANCE.md`](docs/M4_ACCEPTANCE.md)。
- 手机长稳由 App 内 `DiagLog` 记录（`adb pull` 可导出诊断日志），不再提供独立压测脚本。
每 30 分钟记录一次汇总
24 小时结束后检查：

1. 是否出现 `PROCESS_DOWN`
2. 是否出现 `FATAL EXCEPTION` / ANR
3. PSS 是否持续单调上涨
4. 桥健康是否周期性掉线
5. 电量/温度是否异常
