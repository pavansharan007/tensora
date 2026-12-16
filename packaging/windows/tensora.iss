#define AppName "Tensora Desktop"
#define AppExe "Tensora Desktop.exe"

[Setup]
AppId={{D9370132-C961-4B88-837F-F87E6070EF8E}
AppName={#AppName}
AppVersion={#AppVersion}
AppPublisher=Tensora
AppPublisherURL=https://github.com/pavansharan007/tensora
DefaultDirName={localappdata}\Programs\Tensora Desktop
DisableProgramGroupPage=yes
PrivilegesRequired=lowest
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
UninstallDisplayIcon={app}\{#AppExe}
OutputDir={#OutputPath}
OutputBaseFilename=Tensora-Desktop-{#AppVersion}-Windows-x64-Setup
Compression=lzma2
SolidCompression=yes
WizardStyle=modern
SetupIconFile={#AppIcon}
InfoBeforeFile=setup-info.txt
SetupMutex=TensoraDesktopSetup

[Tasks]
Name: desktopicon; Description: "{cm:CreateDesktopIcon}"; Flags: unchecked

[Files]
Source: "{#AppIcon}"; DestDir: "{app}"; DestName: "tensora.ico"; Flags: ignoreversion
Source: "{#BundlePath}\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{userprograms}\{#AppName}"; Filename: "{app}\{#AppExe}"; WorkingDir: "{app}"; IconFilename: "{app}\tensora.ico"; AppUserModelID: "Tensora.Desktop"
Name: "{userdesktop}\{#AppName}"; Filename: "{app}\{#AppExe}"; WorkingDir: "{app}"; IconFilename: "{app}\tensora.ico"; AppUserModelID: "Tensora.Desktop"; Tasks: desktopicon

[Run]
Filename: "{app}\{#AppExe}"; Description: "Launch Tensora Desktop"; Flags: nowait postinstall skipifsilent
