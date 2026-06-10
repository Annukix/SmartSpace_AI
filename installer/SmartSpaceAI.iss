; SmartSpace AI Installer
; Compile this file with Inno Setup after running build_exe.bat

#define MyAppName "SmartSpace AI"
#define MyAppVersion "1.0.0"
#define MyAppPublisher "SmartSpace"
#define MyAppExeName "SmartSpaceAI.exe"

[Setup]
AppId={{8B1C2A64-121A-4A5E-AB13-7D9074B5B4D3}
AppName={#MyAppName}
AppVersion={#MyAppVersion}
AppPublisher={#MyAppPublisher}
DefaultDirName={localappdata}\Programs\SmartSpace AI
DefaultGroupName={#MyAppName}
OutputDir=Output
OutputBaseFilename=SmartSpaceAI_Setup
Compression=lzma
SolidCompression=yes
WizardStyle=modern
PrivilegesRequired=lowest
DisableProgramGroupPage=yes

[Tasks]
Name: "desktopicon"; Description: "Create a desktop shortcut"; GroupDescription: "Additional icons:"; Flags: unchecked
Name: "installai"; Description: "Install AI features (downloads local model after setup)"; GroupDescription: "Optional features:"; Flags: unchecked

[Files]
Source: "..\dist\SmartSpaceAI\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

Source: "..\dist\download_model.exe"; DestDir: "{app}"; Flags: ignoreversion

[Icons]
Name: "{group}\SmartSpace AI"; Filename: "{app}\{#MyAppExeName}"
Name: "{autodesktop}\SmartSpace AI"; Filename: "{app}\{#MyAppExeName}"; Tasks: desktopicon

[Run]
Filename: "{app}\download_model.exe"; Description: "Download local AI model"; Flags: postinstall skipifsilent; Tasks: installai
Filename: "{app}\{#MyAppExeName}"; Description: "Launch SmartSpace AI"; Flags: nowait postinstall skipifsilent unchecked
