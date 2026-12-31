; oil-spill-727 installer (Inno Setup 6) - per-user install, no administrator rights.
; Built by the GitHub workflow: ISCC /DAppVersion=x.y.z installer\oil-spill-727.iss
; The AppId never changes: installing a newer version replaces the older one in place.
#ifndef AppVersion
  #define AppVersion "0.0.0"
#endif

[Setup]
AppId={{F110F382-37E2-41B7-8E96-055F95927BE0}
AppName=oil-spill-727
AppVersion={#AppVersion}
AppVerName=oil-spill-727 {#AppVersion}
AppPublisher=Fabian Fuchs (Cross-Tell)
AppPublisherURL=https://github.com/FuchyBe/oil-spill-727
AppSupportURL=https://discord.gg/DM8kzF3gJE
AppComments=Boeing 727 aerial dispersant missions for MSFS 2024 - BETA - simulation only
DefaultDirName={localappdata}\Programs\OilSpill727
DefaultGroupName=oil-spill-727
PrivilegesRequired=lowest
DisableProgramGroupPage=yes
UsePreviousAppDir=yes
OutputDir=..\dist
OutputBaseFilename=OilSpill727_setup
SetupIconFile=..\web\icon.ico
Compression=lzma2/max
SolidCompression=yes
WizardStyle=modern
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
CloseApplications=no
UninstallDisplayIcon={app}\OilSpill727.exe
LicenseFile=..\LICENSE

[Languages]
Name: "en"; MessagesFile: "compiler:Default.isl"
Name: "fr"; MessagesFile: "compiler:Languages\French.isl"

[Tasks]
Name: "desktopicon"; Description: "{cm:CreateDesktopIcon}"; GroupDescription: "{cm:AdditionalIcons}"

[InstallDelete]
; Files of the previous version go first, so nothing old stays behind after an update.
; Settings and missions live in %LOCALAPPDATA%\OilSpill727 and are never touched.
Type: filesandordirs; Name: "{app}\_internal"

[Files]
Source: "..\dist\OilSpill727\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{group}\oil-spill-727"; Filename: "{app}\OilSpill727.exe"
Name: "{group}\{cm:UninstallProgram,oil-spill-727}"; Filename: "{uninstallexe}"
Name: "{userdesktop}\oil-spill-727"; Filename: "{app}\OilSpill727.exe"; Tasks: desktopicon

[Run]
Filename: "{app}\OilSpill727.exe"; Description: "{cm:LaunchProgram,oil-spill-727}"; Flags: nowait postinstall skipifsilent

; Silent update started from the app: start it again
Filename: "{app}\OilSpill727.exe"; Flags: nowait; Check: WizardSilent and RelaunchWanted

[Code]
function RelaunchWanted: Boolean;
begin
  Result := ExpandConstant('{param:RELAUNCH|0}') = '1';
end;

// An update must work while the app is open: close it (and its Qt WebEngine child processes) before the files
// are replaced. Windows' own "close applications" step does not always manage it for this kind of program.
function PrepareToInstall(var NeedsRestart: Boolean): String;
var
  Code: Integer;
begin
  Exec(ExpandConstant('{sys}\taskkill.exe'), '/F /T /IM OilSpill727.exe', '', SW_HIDE, ewWaitUntilTerminated, Code);
  Sleep(1500);
  Result := '';
end;
