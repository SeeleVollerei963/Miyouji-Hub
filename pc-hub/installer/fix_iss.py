from pathlib import Path

p = Path(__file__).with_name("installer.iss")
s = p.read_text(encoding="utf-8")
s = s.replace(
    'Source: "..\\dist\\{#AppExe}"; DestDir: "{app}"; Flags: ignoreversion',
    'Source: "..\\dist\\{#AppName}\\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs',
)
s = s.replace('Source: "..\\assets\\miyouji.ico"; DestDir: "{app}"; Flags: ignoreversion\n', '')
s = s.replace('IconFilename: "{app}\\miyouji.ico";', 'IconFilename: "{app}\\_internal\\assets\\miyouji.ico";')
s = s.replace('IconFilename: "{app}\\miyouji.ico"', 'IconFilename: "{app}\\_internal\\assets\\miyouji.ico"')
for line in ("StatusCreateUninstaller=正在创建卸载程序……\n", "UninstallProgress=正在卸载……\n"):
    s = s.replace(line, "")
p.write_text(s, encoding="utf-8")
print("ok")
