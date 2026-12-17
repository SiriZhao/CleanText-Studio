#ifndef AppVersion
  #define AppVersion "3.1.0-rc.1"
#endif
#ifndef BuildLabel
  #define BuildLabel AppVersion
#endif
#ifndef AppGuid
  #define AppGuid "{A8A01C8C-7B35-4F18-9C14-72CAEE75A811}"
#endif
#ifdef DiagnosticBuild
  #ifndef DiagnosticAppGuid
    #error Diagnostic builds require an explicit test AppId.
  #endif
  #if AppGuid != DiagnosticAppGuid
    #error Diagnostic AppId does not match the AppId compiled into Setup.
  #endif
#endif
#ifndef AppVersionInfo
  #define AppVersionInfo "3.1.0.1"
#endif
#ifndef NativeDir
  #define NativeDir "target\release"
#endif
#ifndef OutputPath
  #define OutputPath "..\..\dist\candidates"
#endif

#ifndef OutputSuffix
  #define OutputSuffix ""
#endif

#ifndef ShortcutGroup
  #define ShortcutGroup "CleanText Studio"
#endif

[Setup]
AppId={{#AppGuid}
AppName=CleanText Studio
AppVersion={#AppVersion}
AppVerName=CleanText Studio {#BuildLabel}
VersionInfoVersion={#AppVersionInfo}
VersionInfoTextVersion={#BuildLabel}
#ifdef DiagnosticBuild
; The Setup AppId and this PE version-resource identity share AppGuid.
; The verifier reads the compiled PE resource before it launches Setup.
VersionInfoCompany=CTS AppId={#AppGuid}
#endif
AppPublisher=SiriZhao
AppPublisherURL=https://github.com/SiriZhao/CleanText-Studio
DefaultDirName={code:DefaultInstallDir}
DefaultGroupName={#ShortcutGroup}
DisableProgramGroupPage=yes
DisableDirPage=no
OutputDir={#OutputPath}
OutputBaseFilename=CleanText-Studio-v{#BuildLabel}{#OutputSuffix}-Windows-x64-Setup
PrivilegesRequired=lowest
PrivilegesRequiredOverridesAllowed=dialog
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
MinVersion=10.0.17763
SetupIconFile=icons\icon.ico
UninstallDisplayIcon={app}\cleantext-studio.exe
UninstallFilesDir={app}
LicenseFile=..\..\LICENSE
Compression=lzma2
SolidCompression=yes
CloseApplications=yes
UsePreviousAppDir=no
UsePreviousPrivileges=no
DirExistsWarning=yes
SetupLogging=yes
UninstallLogging=yes
ChangesAssociations=no

[Languages]
Name: "english"; MessagesFile: "compiler:Default.isl"
Name: "arabic"; MessagesFile: "compiler:Languages\Arabic.isl"
Name: "japanese"; MessagesFile: "compiler:Languages\Japanese.isl"
Name: "korean"; MessagesFile: "compiler:Languages\Korean.isl"
Name: "spanish"; MessagesFile: "compiler:Languages\Spanish.isl"
Name: "french"; MessagesFile: "compiler:Languages\French.isl"
Name: "german"; MessagesFile: "compiler:Languages\German.isl"
Name: "brazilianportuguese"; MessagesFile: "compiler:Languages\BrazilianPortuguese.isl"
Name: "russian"; MessagesFile: "compiler:Languages\Russian.isl"

[CustomMessages]
english.desktopicon=Create a desktop shortcut
arabic.desktopicon=إنشاء اختصار على سطح المكتب
japanese.desktopicon=デスクトップにショートカットを作成
korean.desktopicon=바탕 화면 바로 가기 만들기
spanish.desktopicon=Crear un acceso directo en el escritorio
french.desktopicon=Créer un raccourci sur le bureau
german.desktopicon=Desktopverknüpfung erstellen
brazilianportuguese.desktopicon=Criar um atalho na área de trabalho
russian.desktopicon=Создать ярлык на рабочем столе

[Tasks]
Name: "desktopicon"; Description: "{cm:desktopicon}"; Flags: unchecked

[Files]
Source: "{#NativeDir}\cleantext-studio.exe"; DestDir: "{app}"; Flags: ignoreversion
Source: "{#NativeDir}\cleantext-engine.exe"; DestDir: "{app}"; Flags: ignoreversion
Source: "{#NativeDir}\cleantext-engine-runtime\*"; DestDir: "{app}\cleantext-engine-runtime"; Flags: recursesubdirs createallsubdirs ignoreversion
Source: ".tmp\licenses\RUST_ENGINE_LICENSES.txt"; DestDir: "{app}"; Flags: ignoreversion
Source: "cleantext-installed"; DestDir: "{app}"
Source: "..\..\LICENSE"; DestDir: "{app}"
Source: "..\..\THIRD_PARTY_LICENSES.md"; DestDir: "{app}"
Source: "..\dist-desktop\THIRD_PARTY_NOTICES.md"; DestDir: "{app}"
Source: "..\..\docs\USER_GUIDE.md"; DestDir: "{app}"

[Icons]
Name: "{code:UserProgramsDirectory}\{#ShortcutGroup}\{#ShortcutGroup}"; Filename: "{app}\cleantext-studio.exe"
Name: "{autodesktop}\{#ShortcutGroup}"; Filename: "{app}\cleantext-studio.exe"; Tasks: desktopicon

[Run]
Filename: "{app}\cleantext-studio.exe"; Description: "{cm:LaunchProgram,CleanText Studio}"; Flags: nowait postinstall skipifsilent

[Code]
var
  PreviousInstallDirectory: String;
  PreviousUninstaller: String;
  PreviousRegistryRoot: Integer;
  ConflictingInstallRecords: Boolean;
  InvalidInstallRecord: Boolean;

const
  WebView2ClientGuid = '{F3017226-FE2A-4295-8BDF-00C3A9A7E4C5}';
  WebView2BootstrapperUrl = 'https://go.microsoft.com/fwlink/p/?LinkId=2124703';
  { The bundled Python runtime contains directory trees up to about 92 characters deep. }
  { Inno Setup 6 cannot extract past MAX_PATH, so deep targets must be rejected early. }
  MaxPayloadRelativePathLength = 96;

function WebView2RuntimeVersion: String;
var
  Version: String;
begin
  Result := '';
  Version := '';
  if RegQueryStringValue(HKLM, 'SOFTWARE\WOW6432Node\Microsoft\EdgeUpdate\Clients\' + WebView2ClientGuid, 'pv', Version) then
    if (Version <> '') and (Version <> '0.0.0.0') then
    begin
      Result := Version;
      Exit;
    end;
  Version := '';
  if RegQueryStringValue(HKLM, 'SOFTWARE\Microsoft\EdgeUpdate\Clients\' + WebView2ClientGuid, 'pv', Version) then
    if (Version <> '') and (Version <> '0.0.0.0') then
    begin
      Result := Version;
      Exit;
    end;
  Version := '';
  if RegQueryStringValue(HKCU, 'Software\Microsoft\EdgeUpdate\Clients\' + WebView2ClientGuid, 'pv', Version) then
    if (Version <> '') and (Version <> '0.0.0.0') then
      Result := Version;
end;

procedure ReportWebView2RuntimeProblem(Detail: String);
begin
  Log('WebView2 Runtime preparation failed: ' + Detail);
  if not WizardSilent then
    MsgBox(
      'CleanText Studio requires the Microsoft Edge WebView2 Runtime, which could not be installed automatically.' + #13#10 + #13#10 +
      Detail + #13#10 + #13#10 +
      'Setup will continue. Install the WebView2 Runtime from https://developer.microsoft.com/microsoft-edge/webview2/ before starting CleanText Studio.',
      mbInformation, MB_OK);
end;

procedure EnsureWebView2Runtime;
var
  Version: String;
  Bootstrapper: String;
  ResultCode: Integer;
begin
  Version := WebView2RuntimeVersion;
  if Version <> '' then
  begin
    Log('WebView2 Runtime is already installed, version ' + Version + '.');
    Exit;
  end;

  Log('WebView2 Runtime was not detected. Downloading the Microsoft bootstrapper.');
  Bootstrapper := ExpandConstant('{tmp}\MicrosoftEdgeWebview2Setup.exe');
  DeleteFile(Bootstrapper);
  if not Exec('curl.exe',
       '-L --fail --silent --show-error --retry 3 -o "' + Bootstrapper + '" "' + WebView2BootstrapperUrl + '"',
       '', SW_HIDE, ewWaitUntilTerminated, ResultCode) then
  begin
    ReportWebView2RuntimeProblem('The download helper curl.exe could not be started.');
    Exit;
  end;
  if (ResultCode <> 0) or (not FileExists(Bootstrapper)) then
  begin
    ReportWebView2RuntimeProblem('The WebView2 bootstrapper download failed with exit code ' + IntToStr(ResultCode) + '.');
    Exit;
  end;

  Log('Installing the WebView2 Runtime silently.');
  if not Exec(Bootstrapper, '/silent /install', '', SW_HIDE, ewWaitUntilTerminated, ResultCode) then
  begin
    ReportWebView2RuntimeProblem('The WebView2 bootstrapper could not be started.');
    Exit;
  end;
  if (ResultCode <> 0) and (ResultCode <> 3010) then
  begin
    ReportWebView2RuntimeProblem('The WebView2 bootstrapper exited with code ' + IntToStr(ResultCode) + '.');
    Exit;
  end;

  Version := WebView2RuntimeVersion;
  if Version = '' then
  begin
    ReportWebView2RuntimeProblem('The WebView2 Runtime is still not registered after installation.');
    Exit;
  end;
  Log('WebView2 Runtime installed, version ' + Version + '.');
end;

function DefaultInstallDir(Param: String): String;
var
  LocalAppData: String;
  UserProfile: String;
  HomeDrive: String;
  HomePath: String;
begin
  if IsAdminInstallMode then
  begin
    Result := ExpandConstant('{autopf}\CleanText Studio');
    Exit;
  end;

  LocalAppData := GetEnv('LOCALAPPDATA');
  if LocalAppData = '' then
  begin
    UserProfile := GetEnv('USERPROFILE');
    if UserProfile <> '' then
      LocalAppData := AddBackslash(RemoveBackslashUnlessRoot(UserProfile)) + 'AppData\Local';
  end;
  if LocalAppData = '' then
  begin
    HomeDrive := GetEnv('HOMEDRIVE');
    HomePath := GetEnv('HOMEPATH');
    if (HomeDrive <> '') and (HomePath <> '') then
      LocalAppData := AddBackslash(RemoveBackslashUnlessRoot(HomeDrive + HomePath)) + 'AppData\Local';
  end;
  if LocalAppData = '' then
    LocalAppData := ExpandConstant('{localappdata}');
  Result := AddBackslash(RemoveBackslashUnlessRoot(LocalAppData)) + 'Programs\CleanText Studio';
end;

function UserProgramsDirectory(Param: String): String;
var
  AppData: String;
begin
  if IsAdminInstallMode then
    AppData := GetEnv('ProgramData')
  else
    AppData := GetEnv('APPDATA');
  if AppData <> '' then
    Result := AddBackslash(RemoveBackslashUnlessRoot(AppData)) + 'Microsoft\Windows\Start Menu\Programs'
  else
  begin
    if IsAdminInstallMode then
      Result := ExpandConstant('{commonprograms}')
    else
      Result := ExpandConstant('{autoprograms}');
  end;
end;

function PreviousInstallKey: String;
begin
  Result := 'Software\Microsoft\Windows\CurrentVersion\Uninstall\{#AppGuid}_is1';
end;

function CurrentInstallRegistryRoot: Integer;
begin
  if IsAdminInstallMode then
    Result := HKEY_LOCAL_MACHINE
  else
    Result := HKEY_CURRENT_USER;
end;

function ReadPreviousInstall: Boolean;
var
  CurrentUserDirectory: String;
  MachineDirectory: String;
  HasCurrentUserRecord: Boolean;
  HasMachineRecord: Boolean;
begin
  PreviousInstallDirectory := '';
  PreviousUninstaller := '';
  PreviousRegistryRoot := 0;
  ConflictingInstallRecords := False;
  InvalidInstallRecord := False;

  HasCurrentUserRecord := RegKeyExists(HKEY_CURRENT_USER, PreviousInstallKey);
  HasMachineRecord := RegKeyExists(HKEY_LOCAL_MACHINE, PreviousInstallKey);

  if HasCurrentUserRecord and HasMachineRecord then
  begin
    ConflictingInstallRecords := True;
    Result := False;
    Exit;
  end;

  if HasCurrentUserRecord then
  begin
    if not RegQueryStringValue(HKEY_CURRENT_USER, PreviousInstallKey,
      'InstallLocation', CurrentUserDirectory) or (Trim(CurrentUserDirectory) = '') then
    begin
      InvalidInstallRecord := True;
      Result := False;
      Exit;
    end;
    PreviousRegistryRoot := HKEY_CURRENT_USER;
    PreviousInstallDirectory := CurrentUserDirectory;
  end
  else if HasMachineRecord then
  begin
    if not RegQueryStringValue(HKEY_LOCAL_MACHINE, PreviousInstallKey,
      'InstallLocation', MachineDirectory) or (Trim(MachineDirectory) = '') then
    begin
      InvalidInstallRecord := True;
      Result := False;
      Exit;
    end;
    PreviousRegistryRoot := HKEY_LOCAL_MACHINE;
    PreviousInstallDirectory := MachineDirectory;
  end;

  if PreviousRegistryRoot = 0 then
  begin
    Result := False;
    Exit;
  end;

  PreviousInstallDirectory := RemoveBackslashUnlessRoot(PreviousInstallDirectory);
  PreviousUninstaller := AddBackslash(PreviousInstallDirectory) + 'unins000.exe';
  Result := True;
end;

function SameInstallDirectory(First, Second: String): Boolean;
begin
  Result :=
    CompareText(RemoveBackslashUnlessRoot(ExpandFileName(First)),
                RemoveBackslashUnlessRoot(ExpandFileName(Second))) = 0;
end;

function ProtectedPathRecoveryAcceptedByAutomation: Boolean;
var
  Index: Integer;
  Argument: String;
begin
  Result := False;
  for Index := 1 to ParamCount do
  begin
    Argument := ParamStr(Index);
    if (Length(Argument) > 0) and (Argument[1] = '/') then
      Delete(Argument, 1, 1);
    if CompareText(Argument, 'ACCEPTPROTECTEDPATHRECOVERY=yes') = 0 then
    begin
      Result := True;
      Exit;
    end;
  end;
end;

function CanWriteDirectory(Directory: String): Boolean;
var
  ProbePath: String;
  ProbeDirectory: String;
begin
  Result := False;
  if FileExists(Directory) then
    Exit;
  ProbeDirectory := RemoveBackslashUnlessRoot(ExpandFileName(Directory));
  while (ProbeDirectory <> '') and not DirExists(ProbeDirectory) do
    ProbeDirectory := ExtractFileDir(ProbeDirectory);
  if (ProbeDirectory = '') or not DirExists(ProbeDirectory) then
    Exit;

  ProbePath := AddBackslash(ProbeDirectory) + '.cleantext-write-check-' +
    GetDateTimeString('yyyymmddhhnnsszzz', '-', ':') + '.tmp';
  if FileExists(ProbePath) then
    Exit;
  if not SaveStringToFile(ProbePath, '', False) then
    Exit;

  Result := DeleteFile(ProbePath);
end;

procedure InitializeWizard;
begin
  if ReadPreviousInstall and
     (PreviousRegistryRoot = CurrentInstallRegistryRoot) and
     DirExists(PreviousInstallDirectory) then
    if CanWriteDirectory(PreviousInstallDirectory) then
      WizardForm.DirEdit.Text := PreviousInstallDirectory;
end;

procedure CurStepChanged(CurStep: TSetupStep);
begin
  if CurStep = ssPostInstall then
  begin
    DeleteFile(ExpandConstant('{app}\CleanText Studio.exe'));
  end;
end;

function NextButtonClick(CurPageID: Integer): Boolean;
var
  SelectedDirectory: String;
begin
  Result := True;
  if CurPageID <> wpSelectDir then
    Exit;

  SelectedDirectory := RemoveBackslashUnlessRoot(ExpandFileName(WizardDirValue));
  if not CanWriteDirectory(SelectedDirectory) then
  begin
    MsgBox(
      'CleanText Studio cannot write to the selected installation folder:' + #13#10 +
      SelectedDirectory + #13#10#13#10 +
      'Choose a folder you can write to, or select an all-users installation and approve the Windows prompt.',
      mbError, MB_OK);
    Result := False;
  end;
end;

function PrepareToInstall(var NeedsRestart: Boolean): String;
var
  SelectedLength: Integer;
begin
  Result := '';
  SelectedLength := Length(RemoveBackslashUnlessRoot(ExpandFileName(WizardDirValue)));
  if SelectedLength + MaxPayloadRelativePathLength > 259 then
  begin
    Result :=
      'The selected installation folder is too deep in the file system for the bundled CleanText runtime.' + #13#10 +
      WizardDirValue + #13#10#13#10 +
      'Choose a shorter folder, for example C:\Apps\CleanText. No files were changed.';
    Exit;
  end;
  EnsureWebView2Runtime;
  ReadPreviousInstall;
  if ConflictingInstallRecords then
  begin
    Result :=
      'CleanText Studio has both per-user and all-users uninstall records.' + #13#10 +
      'No files were changed. Remove the duplicate installation through Windows Settings, then run setup again.';
    Exit;
  end;

  if InvalidInstallRecord then
  begin
    Result :=
      'CleanText Studio has an uninstall registration with no valid installation folder.' + #13#10 +
      'No files were changed. Remove the stale registration through Windows Settings, then run setup again.';
    Exit;
  end;

  if not CanWriteDirectory(WizardDirValue) then
  begin
    Result :=
      'CleanText Studio cannot write to the selected installation folder or its parent:' + #13#10 +
      WizardDirValue + #13#10#13#10 +
      'Choose a writable folder, or select an all-users installation and approve the Windows prompt.';
    Exit;
  end;

  if not ReadPreviousInstall then
    Exit;

  if PreviousRegistryRoot <> CurrentInstallRegistryRoot then
  begin
    Result :=
      'CleanText Studio is already installed with a different installation scope.' + #13#10 +
      'Use the same per-user or all-users scope and the existing installation folder.' + #13#10 +
      'The existing installation was left unchanged.';
    Exit;
  end;

  if SameInstallDirectory(PreviousInstallDirectory, WizardDirValue) then
  begin
    if not FileExists(PreviousUninstaller) then
    begin
      Result :=
        'The existing CleanText Studio installation is registered in the selected folder, but its uninstaller is missing.' + #13#10 +
        PreviousUninstaller + #13#10#13#10 +
        'The existing installation was left unchanged. Restore its uninstaller or remove the stale registration, then run setup again.';
    end;
    Exit;
  end;

  if not CanWriteDirectory(PreviousInstallDirectory) then
  begin
    if WizardSilent then
    begin
      if not ProtectedPathRecoveryAcceptedByAutomation then
      begin
        Result :=
          'CleanText Studio is registered in a folder that this account cannot modify:' + #13#10 +
          PreviousInstallDirectory + #13#10#13#10 +
          'No files were changed. To accept recovery into the selected writable folder in an automated installation, pass /ACCEPTPROTECTEDPATHRECOVERY=yes.';
        Exit;
      end;
    end
    else if MsgBox(
      'CleanText Studio is registered in a folder that this account cannot modify:' + #13#10 +
      PreviousInstallDirectory + #13#10#13#10 +
      'Setup can install into the selected writable folder. The previous folder will not be modified or removed, and Windows uninstall registration will point to the selected folder after setup.' + #13#10#13#10 +
      'Continue with recovery?',
      mbConfirmation, MB_YESNO) <> IDYES then
    begin
      Result := 'Protected-path recovery was declined. No files were changed.';
      Exit;
    end;

    Result := '';
    Exit;
  end;

  Result :=
    'CleanText Studio is already installed in a different folder:' + #13#10 +
    PreviousInstallDirectory + #13#10#13#10 +
    'Select that existing folder and keep the same installation scope.' + #13#10 +
    'The existing installation was left unchanged. Setup will not remove it before copying new files.';
end;
