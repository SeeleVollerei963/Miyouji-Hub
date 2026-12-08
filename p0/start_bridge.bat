@echo off
chcp 65001 >nul
cd /d "%~dp0"
set P0_PORT=8088
set P0_TOKEN=seele-p0
echo Starting Seele P0 bridge...
echo.
echo Available PC IPv4 addresses:
ipconfig | findstr /c:"IPv4"
echo.
echo Phone URL: http://PC-LAN-IP:8088/?token=%P0_TOKEN%
echo Use the Wi-Fi IPv4 (usually 192.168.1.x), NOT 127.0.0.1.
echo.
where python >nul 2>nul
if %errorlevel%==0 (
  python bridge\server.py
) else (
  py bridge\server.py
)
pause
