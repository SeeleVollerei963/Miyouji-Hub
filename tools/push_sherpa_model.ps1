# 推送 Sherpa-ONNX Paraformer 模型到手机（模型 217MB，不打进 APK）
# 用法：powershell -ExecutionPolicy Bypass -File tools\push_sherpa_model.ps1
$ErrorActionPreference = 'Stop'
$adb = Join-Path $env:LOCALAPPDATA 'Android\Sdk\platform-tools\adb.exe'
if (-not (Test-Path $adb)) { $adb = 'adb' }
$root = Resolve-Path (Join-Path $PSScriptRoot '..')
$model = Join-Path $root 'dist\asr\model.int8.onnx'
$tokens = Join-Path $root 'dist\asr\tokens.txt'
if (-not (Test-Path $model)) { throw "缺少 $model（从 hf-mirror 下载 paraformer-zh-2024-03-09 的 model.int8.onnx）" }
$dir = '/sdcard/Android/data/com.seele.agest/files/sherpa-paraformer-zh'
& $adb shell mkdir -p $dir
& $adb push $model "$dir/"
& $adb push $tokens "$dir/"
Write-Host '模型已推送。重启 App 后 ASR 将优先用 Sherpa-ONNX，缺模型时自动回退 Vosk。'
