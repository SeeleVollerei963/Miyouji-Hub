; 米游姬中枢 安装包（Inno Setup 6.7+）
; 编译：ISCC.exe installer\installer.iss
; 特性：BetterGI 风格经典向导（左侧角色插画）+ 自定义「选择安装盘符」页 + 快捷方式可选

#define AppName "米游姬中枢"
#define AppNameEn "Miyouji Hub"
#define AppVersion "1.04"
#define AppPublisher "SeeleAgest"
#define AppExe "MiyoujiHub.exe"
#define AppId "{{8F2C1E6A-7B41-4D0E-9C2A-5B7D3F9E1A64}"

[Setup]
AppId={#AppId}
AppName={#AppName}
AppVersion={#AppVersion}
AppVerName={#AppName} {#AppVersion}
AppPublisher={#AppPublisher}
AppCopyright=© 2026 SeeleAgest
DefaultDirName={sd}\MiYouJi
DefaultGroupName={#AppName}
DisableProgramGroupPage=yes
DisableDirPage=yes
PrivilegesRequired=lowest
PrivilegesRequiredOverridesAllowed=dialog
OutputDir=..\dist-installer
OutputBaseFilename=MiyoujiHub-Setup-{#AppVersion}
SetupIconFile=..\assets\miyouji.ico
UninstallDisplayIcon={app}\{#AppExe}
UninstallDisplayName={#AppName}
Compression=lzma2/ultra64
SolidCompression=yes
WizardStyle=classic
WizardSizePercent=125
WizardBackColor=$0D0D10
WizardBackImageFile=installer_banner.bmp
WizardImageFile=installer_side.bmp
; WizardSmallImageFile=wizard_small.bmp
WizardImageStretch=yes
ShowLanguageDialog=no
DisableWelcomePage=no
AllowNoIcons=no
ChangesAssociations=no
ArchitecturesInstallIn64BitMode=x64compatible

[Languages]
Name: "en"; MessagesFile: "compiler:Default.isl"

[Messages]
ButtonNext=下一步
ButtonBack=上一步
ButtonInstall=安装
ButtonFinish=完成
ButtonCancel=取消
ButtonYes=是
ButtonNo=否
ButtonOK=确定
WelcomeLabel1=欢迎安装 米游姬中枢
WelcomeLabel2=米游姬中枢是本地运行的「局域网数据路由器」：接收 BetterGI 通知，并通过 WebSocket 实时推送到你的手机。%n%n下一步可以自行选择安装盘符与快捷方式。
WizardSelectTasks=选择快捷方式
SelectTasksDesc=选择需要创建的快捷方式。
SelectTasksLabel2=请选择安装 米游姬中枢 时要创建的快捷方式，然后点击「下一步」。
WizardReady=准备安装
ReadyLabel1=准备就绪，可以开始安装 米游姬中枢。
ReadyLabel2a=点击「安装」开始安装，或点击「上一步」检查设置。
ReadyLabel2b=点击「安装」开始安装。
PreparingDesc=安装程序正在准备安装 米游姬中枢。
WizardInstalling=正在安装
InstallingLabel=正在安装 米游姬中枢，请稍候……
FinishedHeadingLabel=安装完成
FinishedLabel=米游姬中枢已成功安装。首次启动会询问是否放行 Windows 防火墙，请选择「是」。
ClickFinish=点击「完成」退出安装程序。
FinishedLabelNoIcons=米游姬中枢已成功安装。首次启动会询问是否放行 Windows 防火墙。
StatusExtractFiles=正在解压文件……
StatusCreateIcons=正在创建快捷方式……
StatusUninstalling=正在卸载……
UninstallAppFullTitle=卸载 米游姬中枢
ConfirmUninstall=确定要完全卸载 %1 及其所有组件吗？
UninstalledAll=%1 已成功卸载。

[Tasks]
Name: "desktopicon"; Description: "创建桌面快捷方式"; GroupDescription: "快捷方式："; Flags: checkedonce
Name: "startmenuicon"; Description: "创建开始菜单快捷方式"; GroupDescription: "快捷方式："; Flags: checkedonce

[Files]
Source: "..\dist\MiyoujiHub\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{autodesktop}\{#AppName}"; Filename: "{app}\{#AppExe}"; IconFilename: "{app}\_internal\assets\miyouji.ico"; Comment: "米游姬中枢 · 局域网数据路由器"; Tasks: desktopicon
Name: "{group}\{#AppName}"; Filename: "{app}\{#AppExe}"; IconFilename: "{app}\_internal\assets\miyouji.ico"; Tasks: startmenuicon
Name: "{group}\卸载 {#AppName}"; Filename: "{uninstallexe}"; Tasks: startmenuicon

[Run]
Filename: "{app}\{#AppExe}"; Description: "立即运行 米游姬中枢"; Flags: nowait postinstall skipifsilent

[UninstallDelete]
Type: files; Name: "{app}\config.json"
Type: dirifempty; Name: "{app}"

[Code]
var
  DrivePage: TInputOptionWizardPage;
  DriveList: TStringList;

procedure InitializeWizard();
var
  i: Integer;
  d, display: String;
begin
  DriveList := TStringList.Create;
  DrivePage := CreateInputOptionPage(wpWelcome,
    '选择安装盘符', '选择米游姬中枢的安装磁盘',
    '安装程序会在所选磁盘中创建 MiYouJi 文件夹。', False, False);

  for i := Ord('A') to Ord('Z') do
  begin
    d := Chr(i) + ':\';
    if DirExists(d) then
    begin
      if CompareText(Copy(d, 1, 2), ExpandConstant('{sd}')) = 0 then
        display := d + '  （系统盘）'
      else
        display := d + '  （本地磁盘）';
      DrivePage.Add(display);
      DriveList.Add(d);
    end;
  end;
  if DriveList.Count > 0 then
    DrivePage.SelectedValueIndex := 0;

  { 黑底亮字 }
  WizardForm.WelcomeLabel1.Font.Size := 18;
  WizardForm.WelcomeLabel1.Font.Style := [fsBold];
  WizardForm.WelcomeLabel1.Font.Color := clWhite;
  WizardForm.WelcomeLabel2.Font.Color := $00D8D8D8;
  WizardForm.PageDescriptionLabel.Font.Color := $00E8E8E8;
  WizardForm.PageNameLabel.Font.Color := clWhite;
  WizardForm.PageNameLabel.Font.Style := [fsBold];
  WizardForm.FinishedHeadingLabel.Font.Color := clWhite;
  WizardForm.FinishedLabel.Font.Color := $00D8D8D8;
end;

function NextButtonClick(CurPageID: Integer): Boolean;
begin
  Result := True;
  if CurPageID = DrivePage.ID then
  begin
    if DriveList.Count = 0 then
    begin
      MsgBox('没有检测到可安装的本地磁盘，请手动选择一个盘符。', mbError, MB_OK);
      Exit;
    end;
    WizardForm.DirEdit.Text := DriveList[DrivePage.SelectedValueIndex] + 'MiYouJi';
  end;
end;

procedure DeinitializeSetup();
begin
  DriveList.Free;
end;
