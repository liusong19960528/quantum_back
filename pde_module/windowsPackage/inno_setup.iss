; Inno Setup 脚本 - 全中文版本
; 由 Inno Setup 6.2+ 版本生成

; --- 定义预处理器变量 ---
#define MyAppVersion "1.0.0"
; 获取当前日期和时间作为时间戳 (格式: yyyymmddhhnnss)
#define Timestamp GetDateTimeString('yyyymmddhhnnss', '', '')

[Setup]
; --- 基础信息 ---
AppName=UnitaryLab
AppVersion={#MyAppVersion}
VersionInfoVersion={#MyAppVersion}
VersionInfoProductVersion={#MyAppVersion}
VersionInfoCompany=Shanghai Youshuliangzi
VersionInfoCopyright=© 2024 Shanghai Youshuliangzi. All rights reserved.
VersionInfoDescription=pdeClient_Setup
VersionInfoProductName=UnitaryLab

; --- 安装目录设置 ---
; {autopf} 会自动选择 32 位或 64 位的 "Program Files" 目录
DefaultDirName={autopf}\pdeClient
; 不允许用户跳过选择目录的页面
DisableDirPage=no
; 不允许在根目录（如 C:\）安装
AllowRootDirectory=no

; --- 输出设置 ---
; 安装包输出目录
OutputDir=.\Output
; 生成的安装包文件名 (包含时间戳)
OutputBaseFilename=pdeClientSetup_{#MyAppVersion}
; 安装程序图标
SetupIconFile=.\logo_temprary.ico
; 压缩方式
Compression=lzma2
; 开启固实压缩以提高压缩率
SolidCompression=yes

; --- 开始菜单设置 ---
; 默认的开始菜单程序组名称
DefaultGroupName=UnitaryLab
; 控制面板“程序和功能”中显示的卸载图标
UninstallDisplayIcon={app}\app\pdeClient.exe

[Languages]
; Use English language file
Name: "english"; MessagesFile: "compiler:Default.isl"

[Files]
; --- 更新器文件 ---
Source: "updater_package\updater\*"; DestDir: "{app}\updater"; Flags: ignoreversion recursesubdirs

; --- 主程序文件 ---
Source: "dist\main\pdeClient.exe"; DestDir: "{app}\app"; Flags: ignoreversion

; --- 依赖文件 ---
Source: "dist\main\_internal\*"; DestDir: "{app}\app\_internal"; Flags: ignoreversion recursesubdirs
Source: "dist\main\algorithm_plugins\*"; DestDir: "{app}\app\algorithm_plugins"; Flags: ignoreversion recursesubdirs

; --- 用户配置文件 (安装到 AppData 目录) ---
; onlyifdoesntexist: 如果文件已存在则不覆盖
; uninsneveruninstall: 卸载时保留这些用户配置文件
Source: "dist\main\_internal\res\setup-0.json"; DestDir: "{localappdata}\UnitaryLab\res"; Flags: onlyifdoesntexist uninsneveruninstall
Source: "dist\main\_internal\res\setup-1.json"; DestDir: "{localappdata}\UnitaryLab\res"; Flags: onlyifdoesntexist uninsneveruninstall
Source: "dist\main\_internal\res\setup-2.json"; DestDir: "{localappdata}\UnitaryLab\res"; Flags: onlyifdoesntexist uninsneveruninstall
Source: "dist\main\_internal\res\group.json"; DestDir: "{localappdata}\UnitaryLab\res"; Flags: onlyifdoesntexist uninsneveruninstall

[Dirs]
; --- 创建额外目录 ---
; uninsneveruninstall: 卸载时保留此目录及其内容
Name: "{app}\app\algorithm_plugins"; Flags: uninsneveruninstall
Name: "{localappdata}\UnitaryLab\res"

[Icons]
; --- 开始菜单图标 ---
Name: "{group}\UnitaryLab"; Filename: "{app}\app\pdeClient.exe"
Name: "{group}\{cm:UninstallProgram,pdeClient}"; Filename: "{uninstallexe}"

; --- 桌面图标（可选，由任务定义） ---
Name: "{autodesktop}\UnitaryLab"; Filename: "{app}\app\pdeClient.exe"; Tasks: desktopicon

[Tasks]
; --- 可选任务 ---
; 用户可以在安装时选择是否创建桌面图标
Name: "desktopicon"; Description: "{cm:CreateDesktopIcon}"; GroupDescription: "{cm:AdditionalIcons}"

[Run]
; --- 安装完成后运行程序（可选） ---
; nowait: 不等待程序关闭就完成安装
; postinstall: 在安装完成后执行
Filename: "{app}\app\pdeClient.exe"; Description: "{cm:LaunchProgram,pdeClient}"; Flags: nowait postinstall

[CustomMessages]
; --- Custom English Messages ---
english.CreateDesktopIcon=Create a &desktop shortcut
english.AdditionalIcons=Additional icons:
english.LaunchProgram=Launch %1
english.UninstallProgram=Uninstall %1
