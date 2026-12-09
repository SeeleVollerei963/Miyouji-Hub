# 米游姬中枢打包脚本
# 规范：PyInstaller -D（目录模式，启动快、少误报），带原生 Splash，产物放到 D:\MiYouJi。
# 用法：pip install pyinstaller; .\build.ps1  [-NoCopy]
param([switch]$NoCopy)
$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot

python -c "import PyInstaller" 2>$null
if ($LASTEXITCODE -ne 0) {
  Write-Host "未安装 PyInstaller：请先执行  pip install pyinstaller" -ForegroundColor Yellow
  exit 1
}

# 启动过渡图（Splash）
if (-not (Test-Path "assets/splash.png")) {
  python "assets/gen_splash.py"
}

if (-not (Test-Path "assets/splash.png")) {
  Write-Host "缺少 assets/splash.png" -ForegroundColor Red
  exit 1
}

python -m PyInstaller --noconfirm --clean `
  --name MiyoujiHubDbg `
  --onedir `
  --console `
  --icon "assets/miyouji.ico" `
  --paths "vendor" `
  --hidden-import "pystray._win32" `
  --hidden-import "app.wsserver" `
  --hidden-import "app.server_webhook" `
  --hidden-import "app.ui_main" `
  --hidden-import "app.hub" `
  --collect-submodules "app" `
  --collect-all flask --collect-all werkzeug --collect-all jinja2 `
  --collect-all itsdangerous --collect-all click --collect-all blinker `
  --collect-all markupsafe --collect-all colorama --collect-all psutil `
  --collect-all pystray --collect-all qrcode --collect-all six `
  --add-data "assets;assets" `
    --add-data "installer/left.webp;." `
  main.py

if ($LASTEXITCODE -ne 0) {
  Write-Host "打包失败，见上方日志" -ForegroundColor Red
  exit 1
}
Write-Host "打包完成：dist\\MiyoujiHubDbg\\MiyoujiHubDbg.exe" -ForegroundColor Green

if (-not $NoCopy) {
  $dst = "D:\MiYouJi"
  New-Item -ItemType Directory -Force -Path $dst | Out-Null
  Copy-Item "dist\MiyoujiHub\*" $dst -Recurse -Force
  Write-Host "已部署到 $dst" -ForegroundColor Green
}
