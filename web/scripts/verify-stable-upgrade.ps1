param(
    [Parameter(Mandatory)][string]$Compiler,
    [Parameter(Mandatory)][string]$StablePayload,
    [Parameter(Mandatory)][string]$FixtureRoot
)

$ErrorActionPreference = 'Stop'
$Workspace = (Resolve-Path -LiteralPath (Join-Path $PSScriptRoot '..\..')).Path
$Allowed = [IO.Path]::GetFullPath((Join-Path $Workspace '.tmp\installer-fixtures'))

function Test-PathWithinRoot([string]$Path, [string]$Root, [switch]$AllowRoot) {
    $FullPath = [IO.Path]::GetFullPath($Path).TrimEnd([char[]]@('\', '/'))
    $FullRoot = [IO.Path]::GetFullPath($Root).TrimEnd([char[]]@('\', '/'))
    if ($FullPath.Equals($FullRoot, [StringComparison]::OrdinalIgnoreCase)) {
        return [bool]$AllowRoot
    }
    return $FullPath.StartsWith($FullRoot + [IO.Path]::DirectorySeparatorChar, [StringComparison]::OrdinalIgnoreCase)
}

function Assert-NoReparsePointsInPath([string]$Path) {
    $FullPath = [IO.Path]::GetFullPath($Path)
    $CurrentPath = [IO.Path]::GetPathRoot($FullPath)
    foreach ($Segment in ($FullPath.Substring($CurrentPath.Length) -split '[\\/]')) {
        if ([string]::IsNullOrWhiteSpace($Segment)) { continue }
        $CurrentPath = Join-Path $CurrentPath $Segment
        if (!(Test-Path -LiteralPath $CurrentPath)) { break }
        $Item = Get-Item -LiteralPath $CurrentPath -Force -ErrorAction Stop
        if (($Item.Attributes -band [IO.FileAttributes]::ReparsePoint) -ne 0) {
            throw "Refusing to use a path containing a junction or symbolic link: '$CurrentPath'."
        }
    }
}

function Assert-NoReparsePointsInTree([string]$Path) {
    Assert-NoReparsePointsInPath $Path
    foreach ($Item in (Get-ChildItem -LiteralPath $Path -Force -Recurse -ErrorAction Stop)) {
        if (($Item.Attributes -band [IO.FileAttributes]::ReparsePoint) -ne 0) {
            throw "Refusing to use a fixture containing a junction or symbolic link: '$($Item.FullName)'."
        }
    }
}

function Resolve-FixturePath([string]$Path, [string]$Root, [string]$Description) {
    if ([string]::IsNullOrWhiteSpace($Path)) { throw "$Description path is empty." }
    $FullPath = [IO.Path]::GetFullPath($Path)
    if (!(Test-PathWithinRoot $FullPath $Root)) {
        throw "$Description escapes the disposable fixture root: '$FullPath'."
    }
    Assert-NoReparsePointsInPath $FullPath
    if (Test-Path -LiteralPath $FullPath) {
        $FullPath = [IO.Path]::GetFullPath((Resolve-Path -LiteralPath $FullPath -ErrorAction Stop).ProviderPath)
    }
    if (!(Test-PathWithinRoot $FullPath $Root)) {
        throw "Resolved $Description path escapes the disposable fixture root: '$FullPath'."
    }
    return $FullPath
}

function Remove-FixtureTree([string]$Path, [string]$Root, [string]$Description) {
    $FullPath = [IO.Path]::GetFullPath($Path)
    if (!(Test-PathWithinRoot $FullPath $Root)) {
        throw "$Description escapes the disposable fixture root: '$FullPath'."
    }
    Assert-NoReparsePointsInPath $FullPath
    if (!(Test-Path -LiteralPath $FullPath)) { return }
    Assert-NoReparsePointsInTree $FullPath
    Remove-Item -LiteralPath $FullPath -Recurse -Force
    if (Test-Path -LiteralPath $FullPath) { throw "Could not remove disposable $Description '$FullPath'." }
}

$TestRoot = [IO.Path]::GetFullPath($FixtureRoot)
if (!(Test-PathWithinRoot $TestRoot $Allowed)) {
    throw "Choose a case-specific fixture beneath '$Allowed'."
}
Assert-NoReparsePointsInPath $Allowed
Assert-NoReparsePointsInPath $TestRoot
$TestRoot = (New-Item -ItemType Directory -Path $TestRoot -Force).FullName
$TestRoot = Resolve-FixturePath $TestRoot $Allowed 'upgrade fixture'

$StablePayload = [IO.Path]::GetFullPath($StablePayload)
if (!(Test-PathWithinRoot $StablePayload $Allowed) -or !(Test-Path -LiteralPath $StablePayload -PathType Container)) {
    throw "The extracted stable payload must be a disposable fixture beneath '$Allowed'."
}
$StablePayload = Resolve-FixturePath $StablePayload $Allowed 'stable payload'
Assert-NoReparsePointsInTree $StablePayload
$StableExecutable = Join-Path $StablePayload 'CleanText Studio.exe'
if (!(Test-Path -LiteralPath $StableExecutable -PathType Leaf)) {
    throw 'Provide the extracted, verified v2.5.5-r1 Windows payload.'
}

$Compiler = (Resolve-Path -LiteralPath $Compiler -ErrorAction Stop).ProviderPath
if (!(Test-Path -LiteralPath $Compiler -PathType Leaf)) { throw 'The Inno Setup compiler does not exist.' }

$AppGuid = [Guid]::NewGuid().ToString('D').ToUpperInvariant()
$ShortcutGroup = 'CleanText Studio Test ' + $AppGuid.Substring(0, 8)
$UninstallKey = 'HKCU:\Software\Microsoft\Windows\CurrentVersion\Uninstall\{' + $AppGuid + '}_is1'
if (Test-Path -LiteralPath $UninstallKey) { throw 'The random upgrade AppId is already registered in HKCU.' }
if (Test-Path -LiteralPath ('HKLM:\Software\Microsoft\Windows\CurrentVersion\Uninstall\{' + $AppGuid + '}_is1')) {
    throw 'The random upgrade AppId is already registered in HKLM.'
}

$EnvironmentNames = @('APPDATA', 'LOCALAPPDATA', 'TEMP', 'TMP', 'WEBVIEW2_USER_DATA_FOLDER', 'CLEANTEXT_DATA_HOME', 'CLEANTEXT_CONFIG_HOME')
$OriginalEnvironment = @{}
foreach ($Name in $EnvironmentNames) {
    $OriginalEnvironment[$Name] = [Environment]::GetEnvironmentVariable($Name, 'Process')
}

try {
$Target = Join-Path $TestRoot 'installed'
$Profile = (New-Item -ItemType Directory -Path (Join-Path $TestRoot 'profile') -Force).FullName
$env:CLEANTEXT_CONFIG_HOME = Join-Path $Profile 'config'
$env:CLEANTEXT_DATA_HOME = Join-Path $Profile 'data'
$env:APPDATA = $Profile
$env:LOCALAPPDATA = Join-Path $TestRoot 'localappdata'
$env:WEBVIEW2_USER_DATA_FOLDER = Join-Path $Profile 'webview'
$env:TEMP = (New-Item -ItemType Directory -Path (Join-Path $TestRoot 'temporary') -Force).FullName
$env:TMP = $env:TEMP
New-Item -ItemType Directory -Path $env:LOCALAPPDATA -Force | Out-Null

$Content = @'
[Setup]
AppId={{#AppGuid}
AppName=CleanText Studio
AppVersion=2.5.5
DefaultDirName={tmp}\CleanText Studio Stable Fixture
DefaultGroupName={#ShortcutGroup}
OutputDir={#OutputPath}
OutputBaseFilename=verified-stable-fixture
PrivilegesRequired=lowest
UninstallDisplayIcon={app}\CleanText Studio.exe
Compression=lzma2
SolidCompression=yes
[Files]
Source: "{#PriorPayload}\*"; DestDir: "{app}"; Flags: recursesubdirs
[Icons]
Name: "{group}\{#ShortcutGroup}"; Filename: "{app}\CleanText Studio.exe"
'@
$LegacyScript = Join-Path $TestRoot 'verified-stable-fixture.iss'
[IO.File]::WriteAllText($LegacyScript, $Content, [Text.UTF8Encoding]::new($false))
$CompilerArgs = @(('/DAppGuid={' + $AppGuid + '}'), ('/DShortcutGroup=' + $ShortcutGroup),
    ('/DOutputPath=' + $TestRoot), ('/DPriorPayload=' + $StablePayload))
& $Compiler @CompilerArgs $LegacyScript | Set-Content -Encoding utf8 -LiteralPath (Join-Path $TestRoot 'stable-compile.log')
if ($LASTEXITCODE -ne 0) { throw "Stable fixture compilation failed with $LASTEXITCODE." }
$StableSetup = Join-Path $TestRoot 'verified-stable-fixture.exe'
$Build = Join-Path $PSScriptRoot 'build-installer.ps1'
& $Build -Compiler $Compiler -OutputDirectory $TestRoot -TestAppGuid $AppGuid |
    Set-Content -Encoding utf8 -LiteralPath (Join-Path $TestRoot 'candidate-compile.log')
$Metadata = Get-Content -Raw -LiteralPath (Join-Path $PSScriptRoot '..\package.json') | ConvertFrom-Json
$Candidate = Join-Path $TestRoot ('CleanText-Studio-v' + $Metadata.version + '-DIAGNOSTIC-Windows-x64-Setup.exe')
if (!(Test-Path -LiteralPath $Candidate -PathType Leaf)) { throw "The isolated RC1 installer was not built: '$Candidate'." }
$CandidateIdentity = Get-Content -Raw -LiteralPath (Join-Path $TestRoot 'DIAGNOSTIC-BUILD-IDENTITY.json') | ConvertFrom-Json
if ($CandidateIdentity.app_id -ne ('{' + $AppGuid + '}') -or
    $CandidateIdentity.setup_sha256 -ne (Get-FileHash -LiteralPath $Candidate).Hash.ToLowerInvariant()) {
    throw 'The isolated RC1 installer identity or checksum does not match the upgrade fixture.'
}

function Invoke-FixtureInstaller([string]$Executable, [string]$Arguments, [string]$Log) {
    $ExecutablePath = Resolve-FixturePath $Executable $TestRoot 'fixture installer executable'
    $LogPath = Resolve-FixturePath (Join-Path $TestRoot $Log) $TestRoot 'fixture log'
    $Process = Start-Process -FilePath $ExecutablePath -ArgumentList ($Arguments + ' /LOG="' + $LogPath + '"') -WindowStyle Hidden -Wait -PassThru
    if ($Process.ExitCode -ne 0) { throw "Installer exited $($Process.ExitCode). See $LogPath." }
}

$InstallArgs = '/VERYSILENT /SUPPRESSMSGBOXES /NORESTART /CURRENTUSER /DIR="' + $Target + '"'
$StableUninstaller = $null
$Old = Join-Path $Target 'CleanText Studio.exe'
$StableHash = (Get-FileHash -LiteralPath $StableExecutable).Hash
$FixtureData = Join-Path $Profile 'retained-workspace.json'
Set-Content -LiteralPath $FixtureData -Encoding utf8 -Value '{"theme":"dark","language":"zh_CN","assets":[{"id":"upgrade-fixture"}]}'
$FixtureHash = (Get-FileHash -LiteralPath $FixtureData).Hash
$App = Join-Path $Target 'cleantext-studio.exe'
try {
    Invoke-FixtureInstaller $StableSetup $InstallArgs 'stable-install.log'
    $StableRegistration = Get-ItemProperty -LiteralPath $UninstallKey -ErrorAction Stop
    if ([IO.Path]::GetFullPath($StableRegistration.InstallLocation).TrimEnd('\') -ne $Target.TrimEnd('\')) {
        throw 'The stable fixture registered an unexpected installation folder.'
    }
    $StableUninstaller = Get-ChildItem -LiteralPath $Target -Filter 'unins*.exe' -File | Select-Object -First 1
    if (!$StableUninstaller) { throw 'The stable fixture did not register an uninstaller.' }
    if ((Get-FileHash -LiteralPath $Old).Hash -ne $StableHash) { throw 'The stable installation payload changed.' }
    Invoke-FixtureInstaller $Candidate $InstallArgs 'candidate-upgrade.log'
    if ((Test-Path -LiteralPath $Old) -or !(Test-Path -LiteralPath $App)) { throw 'Upgrade did not replace the old application entry point.' }
    $CandidateRegistration = Get-ItemProperty -LiteralPath $UninstallKey -ErrorAction Stop
    if ([IO.Path]::GetFullPath($CandidateRegistration.InstallLocation).TrimEnd('\') -ne $Target.TrimEnd('\')) {
        throw 'The candidate upgrade changed the isolated installation folder.'
    }
    if ($CandidateRegistration.DisplayVersion -ne $Metadata.version) {
        throw "The installed candidate reports version '$($CandidateRegistration.DisplayVersion)' instead of '$($Metadata.version)'."
    }
    if ((Get-FileHash -LiteralPath $FixtureData).Hash -ne $FixtureHash) { throw 'Upgrade modified the user data fixture.' }
    $Application = Start-Process -FilePath $App -WorkingDirectory $Target -WindowStyle Hidden -PassThru
    try {
        Start-Sleep -Seconds 4
        if ($Application.HasExited) { throw "The upgraded application exited $($Application.ExitCode)." }
    } finally {
        if (!$Application.HasExited) { Stop-Process -Id $Application.Id }
    }
} finally {
    $Target = Resolve-FixturePath $Target $TestRoot 'installation directory'
    $UninstallerPaths = @()
    if (Test-Path -LiteralPath $Target -PathType Container) {
        $UninstallerPaths = @(Get-ChildItem -LiteralPath $Target -Filter 'unins*.exe' -File -ErrorAction SilentlyContinue |
            Sort-Object LastWriteTime -Descending | ForEach-Object { $_.FullName })
    }
    if ($UninstallerPaths.Count -gt 0) {
        Invoke-FixtureInstaller $UninstallerPaths[0] '/VERYSILENT /SUPPRESSMSGBOXES /NORESTART' 'candidate-uninstall.log'
    }
    if (Test-Path -LiteralPath $UninstallKey) {
        $Registration = Get-ItemProperty -LiteralPath $UninstallKey -ErrorAction Stop
        if ([string]::IsNullOrWhiteSpace($Registration.InstallLocation) -or
            !(Test-PathWithinRoot $Registration.InstallLocation $TestRoot)) {
            throw 'Refusing cleanup because the diagnostic AppId points outside this fixture.'
        }
        Remove-Item -LiteralPath $UninstallKey -Recurse -Force
    }
    Remove-FixtureTree $Target $TestRoot 'installed application directory'
    $ShortcutDirectory = Join-Path $Profile ('Microsoft\Windows\Start Menu\Programs\' + $ShortcutGroup)
    Remove-FixtureTree $ShortcutDirectory $TestRoot 'Start Menu fixture'
}
if ((Test-Path -LiteralPath $App) -or (Test-Path -LiteralPath $UninstallKey) -or
    (Get-FileHash -LiteralPath $FixtureData).Hash -ne $FixtureHash) {
    throw 'Uninstall did not remove the executable or modified the retained data.'
}
[ordered]@{
    stable = 'v2.5.5-r1 Windows release payload, rewrapped with an isolated Inno Setup AppId'
    stable_executable_sha256 = $StableHash.ToLowerInvariant()
    candidate_sha256 = (Get-FileHash -LiteralPath $Candidate).Hash.ToLowerInvariant()
    installed_stable = $true
    replaced_stable_executable = $true
    candidate_launched = $true
    isolated_data_retained_after_upgrade_and_uninstall = $true
    tested_data_migration = $false
} | ConvertTo-Json | Set-Content -Encoding utf8 -LiteralPath (Join-Path $TestRoot 'upgrade-result.json')
Get-Content -LiteralPath (Join-Path $TestRoot 'upgrade-result.json')
} finally {
    foreach ($Name in $EnvironmentNames) {
        [Environment]::SetEnvironmentVariable($Name, $OriginalEnvironment[$Name], 'Process')
    }
}
