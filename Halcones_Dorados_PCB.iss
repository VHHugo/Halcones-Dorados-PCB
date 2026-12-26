#define MyAppName "Halcones Dorados PCB"
#define MyAppVersion "1.0"
#define MyAppPublisher "Halcones Dorados"
#define MyAppExeName "Halcones_Dorados_PCB.exe"

[Setup]
AppId={{C4D8B219-5E7A-4F11-8A3B-9C12E4F56789}
AppName={#MyAppName}
AppVersion={#MyAppVersion}
AppPublisher={#MyAppPublisher}
DefaultDirName={localappdata}\Programs\Halcones Dorados PCB
DefaultGroupName={#MyAppName}
AllowNoIcons=yes
PrivilegesRequired=lowest
OutputDir=C:\Users\LOQ\.gemini\antigravity\scratch\Halcones_Dorados_PCB\dist
OutputBaseFilename=Halcones_Dorados_PCB_Setup
SetupIconFile=C:\Users\LOQ\.gemini\antigravity\scratch\Halcones_Dorados_PCB\assets\pcb_icon.ico
UninstallDisplayIcon={app}\{#MyAppExeName}
Compression=lzma2/fast
SolidCompression=yes
WizardStyle=modern

[Languages]
Name: "spanish"; MessagesFile: "compiler:Languages\Spanish.isl"

[Tasks]
Name: "desktopicon"; Description: "{cm:CreateDesktopIcon}"; GroupDescription: "{cm:AdditionalIcons}"

[Files]
Source: "C:\Users\LOQ\.gemini\antigravity\scratch\Halcones_Dorados_PCB\dist\Halcones_Dorados_PCB\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
Source: "C:\Users\LOQ\.gemini\antigravity\scratch\Halcones_Dorados_PCB\LICENSE_FLATCAM.txt"; DestDir: "{app}"; Flags: ignoreversion

[Icons]
Name: "{group}\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"
Name: "{group}\Desinstalar {#MyAppName}"; Filename: "{uninstallexe}"
Name: "{autodesktop}\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"; Tasks: desktopicon

[Run]
Filename: "{app}\{#MyAppExeName}"; Description: "{cm:LaunchProgram,{#StringChange(MyAppName, '&', '&&')}}"; Flags: nowait postinstall skipifsilent
