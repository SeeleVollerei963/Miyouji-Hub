"""米游姬中枢 · 自绘安装向导（BetterGI 同款白底极简风格）。

基准窗口 520x250，按系统文字缩放；左侧立绘 + 右侧信息 / 勾选 / 路径 / 按钮。
`--preview out.png` 离屏渲染预览图。
"""
from __future__ import annotations

import os
import shutil
import subprocess
import sys
import winreg
import hashlib
import time
import zipfile
from pathlib import Path

from PySide6.QtCore import QPoint, QPointF, QRectF, QSize, Qt, QThread, Signal
from PySide6.QtGui import (
    QColor,
    QFont,
    QFontDatabase,
    QFontMetrics,
    QGuiApplication,
    QIcon,
    QPainter,
    QPainterPath,
    QPen,
    QPixmap,
)
from PySide6.QtWidgets import (
    QCheckBox,
    QDialog,
    QTextBrowser,
    QApplication,
    QFileDialog,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QProgressBar,
    QVBoxLayout,
    QWidget,
)

APP_NAME = "米游姬中枢"
APP_SUB = "局域网数据路由器 · 让手机与电脑始终保持连接"
APP_VER = "4.47"
EXE_NAME = "MiyoujiHub.exe"
REG_KEY = r"Software\Microsoft\Windows\CurrentVersion\Uninstall\MiyoujiHub"

BG = "#ffffff"
PANEL = "#f6f7f9"
BORDER = "#e5e7eb"
TEXT = "#1f2328"
MUTED = "#6b7280"
ACCENT = "#1677ff"
ACCENT_HOVER = "#4096ff"
DANGER = "#ef4444"

NO_WINDOW = 0x08000000


def resource(name: str) -> Path:
    base = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent))
    for cand in (base / name, base.parent / name, base.parent.parent / name):
        if cand.exists():
            return cand
    return base / name


def find_payload() -> Path | None:
    p = resource("payload.zip")
    return p if p.exists() else None


def run_powershell(script: str) -> str:
    try:
        out = subprocess.run(
            ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-Command", script],
            capture_output=True,
            text=True,
            creationflags=NO_WINDOW,
            timeout=30,
        )
        return out.stdout.strip()
    except Exception:  # noqa: BLE001
        return ""


def make_shortcut(link: Path, target: Path) -> None:
    link.parent.mkdir(parents=True, exist_ok=True)
    icon = resource("miyouji.ico")
    script = (
        f"$ws = New-Object -ComObject WScript.Shell; "
        f"$s = $ws.CreateShortcut('{link}'); "
        f"$s.TargetPath = '{target}'; "
        f"$s.WorkingDirectory = '{target.parent}'; "
        f"$s.IconLocation = '{icon if icon.exists() else target}'; "
        f"$s.Save()"
    )
    run_powershell(script)


def desktop_dir() -> Path:
    p = run_powershell("[Environment]::GetFolderPath('Desktop')")
    return Path(p) if p else Path.home() / "Desktop"


def start_menu_dir() -> Path:
    p = run_powershell("[Environment]::GetFolderPath('Programs')")
    base = Path(p) if p else Path(os.environ.get("APPDATA", "")) / "Microsoft/Windows/Start Menu/Programs"
    return base / APP_NAME


def same_as_zip(z, finfo, dest: Path) -> bool:
    """大小 + SHA-256 双重校验，避免同尺寸不同内容被误判为“一致”。"""
    try:
        if not dest.exists() or dest.stat().st_size != finfo.file_size:
            return False
        h = hashlib.sha256()
        with z.open(finfo) as f:
            for chunk in iter(lambda: f.read(1024 * 1024), b""):
                h.update(chunk)
        d = hashlib.sha256()
        with open(dest, "rb") as f:
            for chunk in iter(lambda: f.read(1024 * 1024), b""):
                d.update(chunk)
        return h.digest() == d.digest()
    except Exception:  # noqa: BLE001
        return False


def write_uninstaller(target: Path) -> Path:
    """生成 PowerShell 卸载器：杀进程 → 清注册表/快捷方式/防火墙 → 按 -Mode 保留或删除数据。"""
    un = target / "uninstall.ps1"
    exe = target / EXE_NAME
    sm = start_menu_dir() / f"{APP_NAME}.lnk"
    desk = desktop_dir() / f"{APP_NAME}.lnk"
    sm_dir = start_menu_dir()
    script = f"""param(
    [ValidateSet('keep','purge')]
    [string]$Mode = '',
    [int]$SelfPid = 0
)
$ErrorActionPreference = 'SilentlyContinue'
$target = '{target}'
$exe = '{exe}'
$exeName = '{exe.stem}'
$desk = '{desk}'
$sm = '{sm}'
$smDir = '{sm_dir}'
$unKey = 'HKCU:\\{REG_KEY}'
$runKey = 'HKCU:\\Software\\Microsoft\\Windows\\CurrentVersion\\Run'
$gpuKey = 'HKCU:\\Software\\Microsoft\\DirectX\\UserGpuPreferences'

if (-not $Mode) {{
    # 直接双击/控制面板调用且未带参数时的兜底询问
    $ans = (New-Object -ComObject WScript.Shell).Popup(
        "卸载「{APP_NAME}」？`n`n是 = 保留配置（config.json / Cookie 密文 / 日志）；否 = 彻底删除所有数据。",
        0, "{APP_NAME} · 卸载", 3 + 32)
    if ($ans -eq 2) {{ exit }}
    $Mode = if ($ans -eq 6) {{ 'keep' }} else {{ 'purge' }}
}}

# 1) 结束常驻进程（排除正在显示卸载界面的本进程，否则完成页永远出不来）
for ($i = 0; $i -lt 10; $i++) {{
    $proc = Get-Process -Name $exeName -ErrorAction SilentlyContinue | Where-Object {{ $_.Id -ne $SelfPid }}
    if (-not $proc) {{ break }}
    $proc | Stop-Process -Force -ErrorAction SilentlyContinue
    Start-Sleep -Milliseconds 500
}}

# 2) 注册表：卸载项、开机自启、核显偏好
Remove-Item $unKey -Recurse -Force -ErrorAction SilentlyContinue
Remove-ItemProperty -Path $runKey -Name 'MiyoujiHub' -ErrorAction SilentlyContinue
Remove-ItemProperty -Path $gpuKey -Name $exe -ErrorAction SilentlyContinue

# 4) 快捷方式
Remove-Item -LiteralPath $desk -Force -ErrorAction SilentlyContinue
Remove-Item -LiteralPath $sm -Force -ErrorAction SilentlyContinue
Remove-Item -LiteralPath $smDir -Recurse -Force -ErrorAction SilentlyContinue

# 5) 数据去留
$keepNames = @('config.json','miyoushe_cookie.enc','logs','uninstall.ps1')
if ($Mode -eq 'keep') {{
    Get-ChildItem -LiteralPath $target -Force -ErrorAction SilentlyContinue | Where-Object {{
        $keepNames -notcontains $_.Name
    }} | Remove-Item -Recurse -Force -ErrorAction SilentlyContinue
}} else {{
    Remove-Item -LiteralPath $target -Recurse -Force -ErrorAction SilentlyContinue
}}

# 6) 防火墙规则：按固定规则名删除（无需 WMI，不会卡住）
netsh advfirewall firewall delete rule name="MiyoujiHub-Webhook" >nul 2>nul
netsh advfirewall firewall delete rule name="MiyoujiHub-UDP" >nul 2>nul

# 7) 立即尝试删除；被占用的（运行中的 exe/_internal）交给退出后的清理进程重试
$keepList = @('config.json','miyoushe_cookie.enc','logs','uninstall.ps1')
$clean = @"
for (`$i = 0; `$i -lt 30; `$i++) {{
    Get-ChildItem -LiteralPath '$target' -Force -ErrorAction SilentlyContinue |
        Where-Object {{ `$keepList -notcontains `$_.Name }} |
        Remove-Item -Recurse -Force -ErrorAction SilentlyContinue
    if ('$Mode' -eq 'purge') {{ Remove-Item -LiteralPath '$target' -Recurse -Force -ErrorAction SilentlyContinue }}
    if (-not (Test-Path (Join-Path '$target' (Split-Path '$exe' -Leaf)))) {{ break }}
    Start-Sleep -Seconds 2
}}
"@
$cleanFile = Join-Path $env:TEMP 'miyouji-uninstall-clean.ps1'
Set-Content -LiteralPath $cleanFile -Value $clean -Encoding UTF8
Start-Process -FilePath 'powershell.exe' -ArgumentList @('-NoProfile','-WindowStyle','Hidden','-ExecutionPolicy','Bypass','-File',$cleanFile) -WindowStyle Hidden
if ($Mode -eq 'keep') {{
    Remove-Item -LiteralPath (Join-Path $target 'uninstall.ps1') -Force -ErrorAction SilentlyContinue
}}
"""
    un.write_text(script, encoding="utf-8-sig")
    return un


def register_uninstall(target: Path, uninstall: Path) -> None:
    with winreg.CreateKey(winreg.HKEY_CURRENT_USER, REG_KEY) as k:
        winreg.SetValueEx(k, "DisplayName", 0, winreg.REG_SZ, APP_NAME)
        winreg.SetValueEx(k, "DisplayVersion", 0, winreg.REG_SZ, APP_VER)
        winreg.SetValueEx(k, "InstallLocation", 0, winreg.REG_SZ, str(target))
        winreg.SetValueEx(k, "DisplayIcon", 0, winreg.REG_SZ, str(target / EXE_NAME))
        winreg.SetValueEx(k, "Publisher", 0, winreg.REG_SZ, "SeeleAgest")
        winreg.SetValueEx(k, "NoModify", 0, winreg.REG_DWORD, 1)
        winreg.SetValueEx(k, "NoRepair", 0, winreg.REG_DWORD, 1)
        winreg.SetValueEx(
            k,
            "UninstallString",
            0,
            winreg.REG_SZ,
            f'"{target / EXE_NAME}" --uninstall-ui',
        )
        winreg.SetValueEx(
            k,
            "QuietUninstallString",
            0,
            winreg.REG_SZ,
            f'powershell.exe -NoProfile -ExecutionPolicy Bypass -File "{uninstall}" -Mode purge',
        )


def read_version_of(exe: Path) -> str:
    """读取已安装程序的版本：优先 _internal/app/__init__.py。"""
    try:
        init = exe.parent / "app" / "__init__.py"
        if not init.exists():
            init = exe.parent / "_internal" / "app" / "__init__.py"
        if init.exists():
            import re
            m = re.search(r"__version__\s*=\s*\"([0-9.]+)\"", init.read_text(encoding="utf-8", errors="replace"))
            return m.group(1) if m else ""
    except Exception:  # noqa: BLE001
        pass
    return ""


def cleanup_stale(target: Path, payload_names: set[str]) -> int:
    """删除旧版本残留：payload 里已不存在的 _internal 文件、历史安装包、空目录。"""
    removed = 0
    internal = target / "_internal"
    if internal.exists():
        for f in list(internal.rglob("*")):
            if f.is_file():
                rel = f.relative_to(target).as_posix()
                if rel not in payload_names:
                    try:
                        f.unlink()
                        removed += 1
                    except OSError:
                        pass
        for d in sorted((x for x in internal.rglob("*") if x.is_dir()), key=lambda x: -len(x.parts)):
            try:
                if not any(d.iterdir()):
                    d.rmdir()
            except OSError:
                pass
    for old in target.glob("MiyoujiHub.Install.*.exe"):
        try:
            old.unlink()
            removed += 1
        except OSError:
            pass
    return removed


class InstallWorker(QThread):
    progress = Signal(int, str)
    done = Signal(bool, str)

    def __init__(self, target: Path, payload: Path, desktop_shortcut: bool):
        super().__init__()
        self.target = target
        self.payload = payload
        self.desktop_shortcut = desktop_shortcut

    def run(self) -> None:  # noqa: D401
        try:
            self.progress.emit(3, "校对文件")
            target_exe = self.target / EXE_NAME
            installed_ver = ""
            if target_exe.exists():
                installed_ver = read_version_of(target_exe)
            with zipfile.ZipFile(self.payload) as z:
                names = z.namelist()
                changed, same = 0, 0
                for name in names:
                    if name.endswith("/"):
                        continue
                    finfo = z.getinfo(name)
                    dest = self.target / name
                    if same_as_zip(z, finfo, dest):
                        same += 1
                    else:
                        changed += 1
                incoming_ver = ""
                init_name = next((n for n in names if n.endswith("app/__init__.py")), None)
                if init_name:
                    try:
                        txt = z.read(init_name).decode("utf-8", "replace")
                        import re as _re
                        m = _re.search(r"__version__\s*=\s*\"([0-9.]+)\"", txt)
                        incoming_ver = m.group(1) if m else ""
                    except Exception:  # noqa: BLE001
                        pass
            tip = f"{installed_ver} → {incoming_ver}" if installed_ver and incoming_ver else ""
            self.progress.emit(5, f"校对完成：{changed} 个待更新 / {same} 个一致 {tip}")
            self.progress.emit(6, "结束正在运行的实例")
            for _ in range(6):
                r = subprocess.run(
                    ["taskkill", "/F", "/IM", EXE_NAME, "/T"],
                    capture_output=True, text=True, errors="replace",
                    creationflags=NO_WINDOW,
                )
                if r.returncode != 0:
                    break
                time.sleep(0.5)
            self.progress.emit(7, "准备安装目录")
            self.target.mkdir(parents=True, exist_ok=True)
            self.progress.emit(12, "释放程序文件")
            with zipfile.ZipFile(self.payload) as z:
                names = z.namelist()
                total = len(names) or 1
                for i, name in enumerate(names):
                    dest = self.target / name
                    fi = z.getinfo(name)
                    if not name.endswith("/") and same_as_zip(z, fi, dest):
                        continue
                    z.extract(name, self.target)
                    if i % 60 == 0:
                        self.progress.emit(14 + int(62 * i / total), f"解压 {name}")
            exe = self.target / EXE_NAME
            if not exe.exists():
                raise RuntimeError("payload 缺少主程序")
            # 校验主程序确实被替换（防止旧进程占用导致“安装成功但仍跑旧版”）
            with zipfile.ZipFile(self.payload) as z:
                name = next((n for n in z.namelist() if n.endswith(EXE_NAME)), None)
                if name:
                    want = hashlib.sha256(z.read(name)).hexdigest()
                    got = ""
                    for _ in range(6):
                        h = hashlib.sha256()
                        with open(exe, "rb") as f:
                            for chunk in iter(lambda: f.read(1024 * 1024), b""):
                                h.update(chunk)
                        got = h.hexdigest()
                        if got == want:
                            break
                        time.sleep(0.4)
                    if got != want:
                        raise RuntimeError("主程序未能更新（可能仍被占用），请先退出托盘再重试")
            cfg = self.target / "config.json"
            if not cfg.exists():
                default = resource("config.default.json")
                if default.exists():
                    shutil.copyfile(default, cfg)
            self.progress.emit(76, "清理旧版本残留")
            stale = cleanup_stale(self.target, set(names))
            if stale:
                self.progress.emit(78, f"已清理 {stale} 个旧文件")
            self.progress.emit(82, "写入卸载信息")
            un = write_uninstaller(self.target)
            register_uninstall(self.target, un)
            self.progress.emit(90, "创建快捷方式")
            make_shortcut(start_menu_dir() / f"{APP_NAME}.lnk", exe)
            if self.desktop_shortcut:
                make_shortcut(desktop_dir() / f"{APP_NAME}.lnk", exe)
            self.progress.emit(100, "安装完成")
            self.done.emit(True, str(exe))
        except Exception as e:  # noqa: BLE001
            self.done.emit(False, f"{e}")


class Clickable(QWidget):
    clicked = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setCursor(Qt.PointingHandCursor)
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setStyleSheet("background: transparent;")

    def mouseReleaseEvent(self, e):  # noqa: N802
        if e.button() == Qt.LeftButton:
            self.clicked.emit()

    def enterEvent(self, e):  # noqa: N802
        self.update()

    def leaveEvent(self, e):  # noqa: N802
        self.update()


class IconButton(Clickable):
    """Windows 标题栏按钮：46×32、方形、悬停底色、1.2px 细线图形。"""

    def __init__(self, kind: str, parent=None, w: int = 46, h: int = 32):
        super().__init__(parent)
        self.kind = kind
        self.setFixedSize(w, h)

    def _finish(self):
        if self.chk_launch.isChecked():
            self._launch()
        self.close()

    def _launch(self):
        exe = Path(self.target) / EXE_NAME
        if not exe.exists():
            return
        try:
            import subprocess

            subprocess.Popen(
                [str(exe)],
                cwd=str(exe.parent),
                close_fds=True,
                creationflags=getattr(subprocess, "DETACHED_PROCESS", 0),
            )
        except Exception:  # noqa: BLE001
            pass

    def paintEvent(self, _):  # noqa: N802
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        r = self.rect()
        hovered = self.underMouse()
        close = self.kind == "close"
        if hovered:
            p.setPen(Qt.NoPen)
            p.setBrush(QColor("#c42b1c") if close else QColor("#f0f0f0"))
            p.drawRect(r)
        color = QColor("#ffffff") if (close and hovered) else QColor("#3b3f46")
        pen = QPen(color)
        pen.setWidthF(1.2)
        pen.setCapStyle(Qt.RoundCap)
        p.setPen(pen)
        cx, cy = r.center().x() + 0.5, r.center().y() + 0.5
        if close:
            p.drawLine(QPointF(cx - 5, cy - 5), QPointF(cx + 5, cy + 5))
            p.drawLine(QPointF(cx + 5, cy - 5), QPointF(cx - 5, cy + 5))
        else:
            p.drawLine(QPointF(cx - 5, cy), QPointF(cx + 5, cy))


class PrimaryButton(Clickable):
    def __init__(self, text: str, primary: bool = True, parent=None, w: int = 108, h: int = 32):
        super().__init__(parent)
        self.text = text
        self.primary = primary
        self.setFixedSize(w, h)

    def setText(self, text: str) -> None:  # noqa: N802
        self.text = text
        self.update()

    def _finish(self):
        if self.chk_launch.isChecked():
            self._launch()
        self.close()

    def _launch(self):
        exe = Path(self.target) / EXE_NAME
        if not exe.exists():
            return
        try:
            import subprocess

            subprocess.Popen(
                [str(exe)],
                cwd=str(exe.parent),
                close_fds=True,
                creationflags=getattr(subprocess, "DETACHED_PROCESS", 0),
            )
        except Exception:  # noqa: BLE001
            pass

    def paintEvent(self, _):  # noqa: N802
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        r = QRectF(0.5, 0.5, self.width() - 1.0, self.height() - 1.0)
        if self.primary:
            fill = QColor(ACCENT_HOVER if self.underMouse() else ACCENT)
            p.setBrush(fill)
            p.setPen(QPen(fill, 1.0))
        else:
            p.setBrush(QColor("#f2f3f5" if self.underMouse() else "#ffffff"))
            p.setPen(QPen(QColor("#d0d7de"), 1.0))
        p.drawRoundedRect(r, 6, 6)
        p.setPen(QColor("#ffffff") if self.primary else QColor(TEXT))
        f = p.font()
        f.setPixelSize(12)
        p.setFont(f)
        p.drawText(r, Qt.AlignCenter, self.text)


class GhostButton(Clickable):
    def __init__(self, text: str, parent=None, h: int = 30, w: int = 58):
        super().__init__(parent)
        self.text = text
        self.setFixedSize(w, h)

    def _finish(self):
        if self.chk_launch.isChecked():
            self._launch()
        self.close()

    def _launch(self):
        exe = Path(self.target) / EXE_NAME
        if not exe.exists():
            return
        try:
            import subprocess

            subprocess.Popen(
                [str(exe)],
                cwd=str(exe.parent),
                close_fds=True,
                creationflags=getattr(subprocess, "DETACHED_PROCESS", 0),
            )
        except Exception:  # noqa: BLE001
            pass

    def paintEvent(self, _):  # noqa: N802
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        r = QRectF(0, 0, self.width(), self.height())
        p.setPen(QPen(QColor("#d0d7de"), 1))
        p.setBrush(QColor("#f2f3f5" if self.underMouse() else "#ffffff"))
        p.drawRoundedRect(r, 7, 7)
        p.setPen(QColor(TEXT))
        f = p.font()
        f.setPixelSize(11)
        p.setFont(f)
        p.drawText(r, Qt.AlignCenter, self.text)


class Checkbox(Clickable):
    def __init__(self, text: str, parent=None):
        super().__init__(parent)
        self.text = text
        self._checked = True
        self.setFixedHeight(24)
        self.setMinimumWidth(self.sizeHint().width())

    def sizeHint(self):  # noqa: N802
        fm = QFontMetrics(self.font())
        return QSize(24 + fm.horizontalAdvance(self.text.strip()) + 4, 24)

    def isChecked(self) -> bool:  # noqa: N802
        return self._checked

    def setChecked(self, v: bool) -> None:  # noqa: N802
        self._checked = bool(v)
        self.update()

    def mouseReleaseEvent(self, e):  # noqa: N802
        if e.button() == Qt.LeftButton:
            self._checked = not self._checked
            self.update()

    def _finish(self):
        if self.chk_launch.isChecked():
            self._launch()
        self.close()

    def _launch(self):
        exe = Path(self.target) / EXE_NAME
        if not exe.exists():
            return
        try:
            import subprocess

            subprocess.Popen(
                [str(exe)],
                cwd=str(exe.parent),
                close_fds=True,
                creationflags=getattr(subprocess, "DETACHED_PROCESS", 0),
            )
        except Exception:  # noqa: BLE001
            pass

    def paintEvent(self, _):  # noqa: N802
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        box = QRectF(0, (self.height() - 15) / 2, 15, 15)
        if self._checked:
            p.setBrush(QColor(ACCENT))
            p.setPen(Qt.NoPen)
        else:
            p.setBrush(QColor("#ffffff"))
            p.setPen(QPen(QColor("#cbd5e1"), 1.2))
        p.drawRoundedRect(box, 4, 4)
        if self._checked:
            pen = QPen(QColor("#ffffff"))
            pen.setWidthF(2.0)
            pen.setCapStyle(Qt.RoundCap)
            p.setPen(pen)
            p.drawLine(QPointF(4.0, box.center().y()), QPointF(7.0, box.bottom() - 4.2))
            p.drawLine(QPointF(7.0, box.bottom() - 4.2), QPointF(11.4, box.top() + 4.0))
        p.setPen(QColor(TEXT))
        f = p.font()
        f.setPixelSize(12)
        p.setFont(f)
        p.drawText(QRectF(23, 0, max(10, self.width() - 23), self.height()), Qt.AlignVCenter | Qt.AlignLeft, self.text.strip())


class AgreementDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("用户协议")
        self.setWindowFlags(Qt.FramelessWindowHint | Qt.Dialog)
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setFixedSize(520, 420)
        box = QWidget(self)
        box.setGeometry(0, 0, 520, 420)
        box.setStyleSheet("background:#ffffff;border:1px solid #e5e7eb;border-radius:12px;")
        title = QLabel("米游姬中枢 · 用户协议", box)
        title.setGeometry(24, 20, 400, 26)
        title.setStyleSheet(f"color:{TEXT};font-size:16px;font-weight:600;border:none;")
        text = QTextBrowser(box)
        text.setGeometry(24, 56, 472, 292)
        text.setStyleSheet(
            f"QTextBrowser{{background:#fafbfc;border:1px solid #eaeef2;border-radius:8px;"
            f"color:{TEXT};font-size:12px;padding:10px;}}"
        )
        text.setHtml("""
        <p><b>1. 定位</b><br/>米游姬中枢是完全本地运行的局域网数据路由器，用于把 BetterGI 事件与米游社数据转发到你的手机。</p>
        <p><b>2. 数据</b><br/>所有数据只在你的设备与同一局域网内的手机之间传输，不上传任何服务器；config.json 保存在本机安装目录。</p>
        <p><b>3. 账号</b><br/>米游社 Cookie 仅存于本机配置，用于拉取树脂/委托等公开数据；可随时删除。</p>
        <p><b>4. 安全</b><br/>WebSocket 连接需令牌校验；请勿把安装目录与 config.json 分享给他人。</p>
        <p><b>5. 免责</b><br/>本软件按“现状”提供，因使用导致的账号异常、数据丢失等风险由使用者自行承担。</p>
        <p><b>6. 变更</b><br/>协议更新随版本发布，继续使用即视为接受最新协议。</p>
        """)
        ok = PrimaryButton("我知道了", True, box, w=96, h=30)
        ok.move(520 - 24 - 96, 420 - 48)
        ok.clicked.connect(self.accept)

    def show_agreement(self):
        dlg = AgreementDialog(self.window())
        dlg.exec()


class Window(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowFlags(Qt.FramelessWindowHint | Qt.Window)
        self.setAttribute(Qt.WA_TranslucentBackground)
        screen = QGuiApplication.primaryScreen()
        dpi = screen.logicalDotsPerInch() if screen else 96.0
        self.scale = max(1.0, min(dpi / 96.0, 2.0))
        # BetterGI（Kachina）同款基准：520×250，再按系统文字缩放
        self.W = int(round(520 * self.scale))
        self.H = int(round(268 * self.scale))
        self.TB = int(round(34 * self.scale))
        self.setFixedSize(self.W, self.H)
        ico = resource("miyouji.ico")
        if ico.exists():
            self.setWindowIcon(QIcon(str(ico)))
        self._drag = None
        self._worker = None
        self.payload = find_payload()
        self.target = self.default_target()
        self.update_mode = (self.target / EXE_NAME).exists()

        self.title_bar = QWidget(self)
        self.title_bar.setGeometry(0, 0, self.W, self.TB)
        self.title_bar.setStyleSheet("background: transparent;")
        self.icon_lbl = QLabel(self.title_bar)
        icon_path = resource("miyouji.ico")
        if icon_path.exists():
            self.icon_lbl.setPixmap(QIcon(str(icon_path)).pixmap(16, 16))
        self.icon_lbl.setGeometry(12, (self.TB - 16) // 2, 16, 16)
        self.title_lbl = QLabel(f"{APP_NAME}  安装程序", self.title_bar)
        self.title_lbl.setGeometry(34, (self.TB - 18) // 2, 260, 18)
        self.title_lbl.setStyleSheet(f"color:{MUTED};font-size:11px;")

        self.btn_min = IconButton("min", self.title_bar, w=46, h=self.TB)
        self.btn_min.move(self.W - 92, 0)
        self.btn_min.clicked.connect(self.showMinimized)
        self.btn_close = IconButton("close", self.title_bar, w=46, h=self.TB)
        self.btn_close.move(self.W - 46, 0)
        self.btn_close.clicked.connect(self.close)
        self.title_bar.mousePressEvent = self._press
        self.title_bar.mouseMoveEvent = self._move

        self.art_w = int(round(self.W * 0.40))
        self.art = QLabel(self)
        self.art.setGeometry(0, self.TB, self.art_w, self.H - self.TB)
        self.art.setAlignment(Qt.AlignHCenter | Qt.AlignBottom)
        self.art.setStyleSheet("background: transparent;")
        self.set_art()

        rx = self.art_w + 14
        self.right = QWidget(self)
        self.right.setGeometry(rx, self.TB + 8, self.W - rx - 16, self.H - self.TB - 52)
        rl = QVBoxLayout(self.right)
        rl.setContentsMargins(0, 0, 0, 0)
        rl.setSpacing(6)

        title_row = QHBoxLayout()
        title_row.setSpacing(8)
        self.h1 = QLabel(APP_NAME)
        self.h1.setStyleSheet(f"color:{TEXT};font-size:20px;font-weight:700;")
        self.ver = QLabel(f"v{APP_VER}")
        self.ver.setStyleSheet(f"color:{ACCENT};font-size:11px;padding-top:6px;")
        title_row.addWidget(self.h1, 0)
        title_row.addWidget(self.ver, 0)
        title_row.addStretch(1)
        self.sub = QLabel(APP_SUB)
        self.sub.setWordWrap(True)
        self.sub.setStyleSheet(f"color:{MUTED};font-size:11px;")
        rl.addLayout(title_row)
        rl.addWidget(self.sub)
        rl.addSpacing(6)

        self.chk = Checkbox("  创建桌面快捷方式")
        self.chk.setChecked(True)
        self.chk.setFixedHeight(22)
        self.chk.setFixedWidth(190)
        rl.addWidget(self.chk)

        agree_row = QHBoxLayout()
        agree_row.setSpacing(0)
        self.chk_agree = Checkbox("  我已阅读并同意")
        self.chk_agree.setChecked(True)
        self.chk_agree.setFixedHeight(22)
        self.chk_agree.setFixedWidth(132)
        self.link_agree = QLabel('<a href="agreement" style="color:#1677ff;text-decoration:none;">《用户协议》</a>')
        self.link_agree.setCursor(Qt.PointingHandCursor)
        self.link_agree.setStyleSheet("font-size:12px;")
        self.link_agree.setTextFormat(Qt.RichText)
        self.link_agree.linkActivated.connect(lambda _: self.show_agreement())
        agree_row.addWidget(self.chk_agree, 0)
        agree_row.addWidget(self.link_agree, 0)
        agree_row.addStretch(1)
        rl.addLayout(agree_row)
        rl.addSpacing(4)

        self.lbl_to = QLabel("安装到")
        self.lbl_to.setStyleSheet(f"color:{MUTED};font-size:11px;")
        rl.addWidget(self.lbl_to)

        path_row = QHBoxLayout()
        path_row.setSpacing(6)
        self.path_edit = QLineEdit(str(self.target))
        self.path_edit.setStyleSheet(
            f"QLineEdit{{background:#ffffff;border:1px solid #d0d7de;border-radius:7px;"
            f"color:{TEXT};padding:5px 8px;font-size:11px;}}"
        )
        self.path_edit.setFixedHeight(28)
        self.btn_browse = GhostButton("修改", h=28, w=52)
        self.btn_browse.clicked.connect(self.pick_dir)
        path_row.addWidget(self.path_edit, 1)
        path_row.addWidget(self.btn_browse)
        rl.addLayout(path_row)

        rl.addStretch(1)

        # 底部按钮绝对定位，避免与页脚/路径行挤在同一流里
        self.btn_cancel = PrimaryButton("取消", False, self, w=84, h=30)
        self.btn_cancel.clicked.connect(self.close)
        self.btn_go = PrimaryButton("安装" if not self.update_mode else "更新", True, self, w=96, h=32)
        self.btn_go.clicked.connect(self.start_install)
        self._place_buttons()

        self.progress = QWidget(self)
        self.progress.setGeometry(rx, self.TB + 8, self.W - rx - 16, self.H - self.TB - 52)
        pl = QVBoxLayout(self.progress)
        pl.setContentsMargins(0, 0, 0, 0)
        pl.setSpacing(12)
        self.p_title = QLabel("正在安装")
        self.p_title.setStyleSheet(f"color:{TEXT};font-size:16px;font-weight:600;")
        self.p_bar = QProgressBar()
        self.p_bar.setRange(0, 100)
        self.p_bar.setTextVisible(False)
        self.p_bar.setFixedHeight(8)
        self.p_bar.setStyleSheet(
            f"QProgressBar{{background:{PANEL};border:none;border-radius:4px;}}"
            f"QProgressBar::chunk{{background:{ACCENT};border-radius:4px;}}"
        )
        self.p_msg = QLabel("准备就绪")
        self.p_msg.setStyleSheet(f"color:{MUTED};font-size:11px;")
        self.chk_launch = QCheckBox("启动 米游姬中枢")
        self.chk_launch.setStyleSheet(f"color:{TEXT};font-size:12px;")
        self.chk_launch.setChecked(True)
        self.chk_launch.hide()
        pl.addWidget(self.p_title)
        pl.addWidget(self.p_bar)
        pl.addWidget(self.p_msg)
        pl.addWidget(self.chk_launch)
        pl.addStretch(1)
        self.progress.hide()

    def _place_buttons(self):
        y = self.H - 42
        self.btn_go.move(self.W - 16 - 96, y)
        self.btn_cancel.move(self.W - 16 - 96 - 8 - 84, y)
        self.btn_cancel.raise_()
        self.btn_go.raise_()

    def resizeEvent(self, e):  # noqa: N802
        super().resizeEvent(e)
        if hasattr(self, "btn_go"):
            self._place_buttons()

    @staticmethod
    def default_target() -> Path:
        for d in (Path("D:/MiYouJi"), Path("C:/MiYouJi")):
            if d.exists():
                return d
        return Path("D:/MiYouJi")

    def set_art(self):
        img = resource("left.webp")
        if not img.exists():
            return
        pm = QPixmap(str(img))
        if pm.isNull():
            return
        pm = pm.scaled(
            self.art_w - 16,
            self.H - self.TB - 12,
            Qt.KeepAspectRatio,
            Qt.SmoothTransformation,
        )
        self.art.setPixmap(pm)

    def show_agreement(self):
        AgreementDialog(self).exec()

    def _sync_mode(self):
        self.target = Path(self.path_edit.text().strip() or "D:/MiYouJi")
        self.update_mode = (self.target / EXE_NAME).exists()
        self.btn_go.setText("更新" if self.update_mode else "安装")

    def pick_dir(self):
        d = QFileDialog.getExistingDirectory(self, "选择安装目录", str(self.target))
        if d:
            self.path_edit.setText(d)
            self._sync_mode()

    def start_install(self):
        if not self.payload:
            self.p_msg.setText("找不到 payload.zip")
            self.progress.show()
            return
        self.target = Path(self.path_edit.text().strip() or "D:/MiYouJi")
        self.right.hide()
        self.progress.show()
        self.p_title.setText("正在更新" if self.update_mode else "正在安装")
        self._worker = InstallWorker(self.target, self.payload, self.chk.isChecked())
        self._worker.progress.connect(self.on_progress)
        self._worker.done.connect(self.on_done)
        self._worker.start()

    def on_progress(self, v: int, msg: str):
        self.p_bar.setValue(v)
        self.p_msg.setText(msg)

    def on_done(self, ok: bool, info: str):
        if ok:
            self.p_title.setText("更新完成" if self.update_mode else "安装完成")
            self.p_bar.setValue(100)
            self.p_msg.setText(f"已安装到 {self.target}")
            self.btn_go.setText("完成")
            self.chk_launch.show()
            try:
                self.btn_go.clicked.disconnect()
            except Exception:  # noqa: BLE001
                pass
            self.btn_go.clicked.connect(self._finish)
            self.btn_cancel.hide()
        else:
            self.p_title.setText("安装失败")
            self.p_msg.setText(info)
            self.p_bar.setValue(0)

    def _finish(self):
        if self.chk_launch.isChecked():
            self._launch()
        self.close()

    def _launch(self):
        exe = Path(self.target) / EXE_NAME
        if not exe.exists():
            return
        try:
            import subprocess

            subprocess.Popen(
                [str(exe)],
                cwd=str(exe.parent),
                close_fds=True,
                creationflags=getattr(subprocess, "DETACHED_PROCESS", 0),
            )
        except Exception:  # noqa: BLE001
            pass

    def paintEvent(self, _):  # noqa: N802
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        path = QPainterPath()
        path.addRoundedRect(QRectF(0, 0, self.W, self.H), 12, 12)
        p.fillPath(path, QColor(BG))
        p.setPen(QColor(BORDER))
        p.drawPath(path)
        p.drawLine(0, self.TB, self.W, self.TB)

    def _press(self, e):
        if e.button() == Qt.LeftButton:
            self._drag = e.globalPosition().toPoint() - self.frameGeometry().topLeft()

    def _move(self, e):
        if self._drag is not None and e.buttons() & Qt.LeftButton:
            self.move(e.globalPosition().toPoint() - self._drag)

    def mouseReleaseEvent(self, e):  # noqa: N802
        self._drag = None


def main(argv: list[str]) -> int:
    app = QApplication(argv[:1])
    for cand in ("C:/Windows/Fonts/msyh.ttc", "C:/Windows/Fonts/msyhbd.ttc"):
        if Path(cand).exists():
            fid = QFontDatabase.addApplicationFont(cand)
            fams = QFontDatabase.applicationFontFamilies(fid)
            if fams:
                app.setFont(QFont(fams[0], 9))
                break
    win = Window()
    if "--preview" in argv:
        out = Path(argv[argv.index("--preview") + 1])
        win.show()
        app.processEvents()
        win.grab().save(str(out))
        win.close()
        return 0
    win.show()
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
