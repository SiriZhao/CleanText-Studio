param(
    [Parameter(Mandatory)][string]$Installer,
    [Parameter(Mandatory)][string]$FixtureRoot,
    [string]$InstallDirectory,
    [Parameter(Mandatory)][Guid]$AppGuid,
    [string]$ShortcutGroup,
    [switch]$UseDefaultDirectory
)

$ErrorActionPreference = 'Stop'
if ($UseDefaultDirectory -and $InstallDirectory) {
    throw 'UseDefaultDirectory and InstallDirectory are mutually exclusive.'
}
if (!$UseDefaultDirectory -and [string]::IsNullOrWhiteSpace($InstallDirectory)) {
    throw 'Provide InstallDirectory or select UseDefaultDirectory.'
}
$Workspace = (Resolve-Path -LiteralPath (Join-Path $PSScriptRoot '..\..')).Path
$AllowedFixtureRoot = [IO.Path]::GetFullPath((Join-Path $Workspace '.tmp\installer-fixtures'))

function Test-PathWithinRoot([string]$Path, [string]$Root, [switch]$AllowRoot) {
    $NormalizedPath = [IO.Path]::GetFullPath($Path).TrimEnd([char[]]@('\', '/'))
    $NormalizedRoot = [IO.Path]::GetFullPath($Root).TrimEnd([char[]]@('\', '/'))
    if ($NormalizedPath.Equals($NormalizedRoot, [StringComparison]::OrdinalIgnoreCase)) {
        return [bool]$AllowRoot
    }
    return $NormalizedPath.StartsWith(
        $NormalizedRoot + [IO.Path]::DirectorySeparatorChar,
        [StringComparison]::OrdinalIgnoreCase
    )
}

function Assert-NoReparsePointsInPath([string]$Path) {
    $FullPath = [IO.Path]::GetFullPath($Path)
    $CurrentPath = [IO.Path]::GetPathRoot($FullPath)
    $RemainingPath = $FullPath.Substring($CurrentPath.Length)
    foreach ($Segment in ($RemainingPath -split '[\\/]')) {
        if ([string]::IsNullOrWhiteSpace($Segment)) { continue }
        $CurrentPath = Join-Path $CurrentPath $Segment
        if (!(Test-Path -LiteralPath $CurrentPath)) { break }
        $Item = Get-Item -LiteralPath $CurrentPath -Force -ErrorAction Stop
        if (($Item.Attributes -band [IO.FileAttributes]::ReparsePoint) -ne 0) {
            throw "Refusing to use a path containing a junction or symbolic link: '$CurrentPath'."
        }
    }
}

function Resolve-ContainedPath([string]$Path, [string]$Root, [string]$Description, [switch]$AllowRoot) {
    if ([string]::IsNullOrWhiteSpace($Path)) { throw "$Description path is empty." }
    $FullPath = [IO.Path]::GetFullPath($Path)
    if (!(Test-PathWithinRoot -Path $FullPath -Root $Root -AllowRoot:$AllowRoot)) {
        throw "$Description escapes the disposable fixture root: '$FullPath'."
    }
    Assert-NoReparsePointsInPath $FullPath
    $ResolvedPath = $FullPath
    if (Test-Path -LiteralPath $FullPath) {
        $ResolvedPath = (Resolve-Path -LiteralPath $FullPath -ErrorAction Stop).ProviderPath
    }
    $ResolvedPath = [IO.Path]::GetFullPath($ResolvedPath)
    if (!(Test-PathWithinRoot -Path $ResolvedPath -Root $Root -AllowRoot:$AllowRoot)) {
        throw "Resolved $Description path escapes the disposable fixture root: '$ResolvedPath'."
    }
    return $ResolvedPath
}

function Assert-NoReparsePointsInTree([string]$Path) {
    Assert-NoReparsePointsInPath $Path
    foreach ($Item in (Get-ChildItem -LiteralPath $Path -Force -Recurse -ErrorAction Stop)) {
        if (($Item.Attributes -band [IO.FileAttributes]::ReparsePoint) -ne 0) {
            throw "Refusing cleanup because the fixture contains a junction or symbolic link: '$($Item.FullName)'."
        }
    }
}

function Remove-ContainedTree([string]$Path, [string]$Root, [string]$Description) {
    $FullPath = [IO.Path]::GetFullPath($Path)
    if (!(Test-PathWithinRoot -Path $FullPath -Root $Root)) {
        throw "$Description escapes the disposable fixture root: '$FullPath'."
    }
    Assert-NoReparsePointsInPath $FullPath
    if (!(Test-Path -LiteralPath $FullPath)) { return }
    $ResolvedPath = Resolve-ContainedPath -Path $Path -Root $Root -Description $Description
    Assert-NoReparsePointsInTree $ResolvedPath
    Remove-Item -LiteralPath $ResolvedPath -Recurse -Force
    Assert-NoReparsePointsInPath $ResolvedPath
    if (Test-Path -LiteralPath $ResolvedPath) {
        throw "Cleanup did not remove the disposable $Description at '$ResolvedPath'."
    }
}

function Write-Utf8NoBom([string]$Path, [string]$Contents) {
    [IO.File]::WriteAllText($Path, $Contents, [System.Text.UTF8Encoding]::new($false))
}

function Get-FixtureLogPath([string]$Name) {
    return (Resolve-ContainedPath `
        -Path (Join-Path $TestRoot $Name) `
        -Root $TestRoot `
        -Description 'installer log')
}

function Get-ComparablePath([string]$Path) {
    return [IO.Path]::GetFullPath($Path).TrimEnd([char[]]@('\', '/'))
}

function Invoke-IsolatedInstaller([string]$Executable, [string]$Arguments) {
    $ExecutablePath = Resolve-ContainedPath -Path $Executable -Root $TestRoot -Description 'installer executable'
    $Process = Start-Process -FilePath $ExecutablePath -ArgumentList $Arguments -WindowStyle Hidden -Wait -PassThru
    if ($Process.ExitCode -ne 0) { throw "Installer process exited $($Process.ExitCode). See the fixture logs." }
}

function Install-Isolated([string]$LogName) {
    $LogPath = Get-FixtureLogPath $LogName
    $Arguments = '/VERYSILENT /SUPPRESSMSGBOXES /NORESTART /CURRENTUSER'
    if (!$UseDefaultDirectory) {
        $Arguments += ' /DIR="' + $Target + '"'
    }
    $Arguments += ' /LOG="' + $LogPath + '"'
    Invoke-IsolatedInstaller $Installer $Arguments
    $InstalledDirectory = Resolve-ContainedPath -Path $Target -Root $TestRoot -Description 'installed application directory'
    $InstallMarker = Resolve-ContainedPath `
        -Path (Join-Path $InstalledDirectory 'cleantext-installed') `
        -Root $TestRoot `
        -Description 'installation marker'
    if (!(Test-Path -LiteralPath $InstallMarker -PathType Leaf)) {
        throw 'The candidate installation is missing its installation marker.'
    }
}

function Invoke-InstallerPromptPersistence([string]$Phase) {
    $HelperPath = Join-Path $PSScriptRoot 'verify-installer-persistence.mjs'
    $HelperPath = [IO.Path]::GetFullPath($HelperPath)
    if (!(Test-PathWithinRoot -Path $HelperPath -Root $Workspace)) {
        throw 'The Prompt Studio persistence helper must remain in this worktree.'
    }
    Assert-NoReparsePointsInPath $HelperPath
    $HelperPath = (Resolve-Path -LiteralPath $HelperPath -ErrorAction Stop).ProviderPath
    $HelperPath = [IO.Path]::GetFullPath($HelperPath)
    if (!(Test-PathWithinRoot -Path $HelperPath -Root $Workspace)) {
        throw 'The resolved Prompt Studio persistence helper escapes this worktree.'
    }

    $NodeCommand = Get-Command 'node.exe' -ErrorAction SilentlyContinue
    if (!$NodeCommand) {
        throw 'Node.js is required to exercise Prompt Studio through the installed WebView2 UI.'
    }

    $ContainedInstall = Resolve-ContainedPath -Path $Target -Root $TestRoot -Description 'installed application directory'
    $ContainedExecutable = Resolve-ContainedPath -Path $TargetApp -Root $TestRoot -Description 'installed application executable'
    $ContainedProfile = Resolve-ContainedPath -Path $Profile -Root $TestRoot -Description 'Windows profile fixture'
    Assert-NoReparsePointsInTree $ContainedProfile

    $NodeArguments = @($HelperPath, $Phase, $ContainedExecutable, $TestRoot, $ContainedInstall, $ContainedProfile)
    for ($Attempt = 1; $Attempt -le 2; $Attempt++) {
        $NodeOutput = @(& $NodeCommand.Source @NodeArguments 2>&1)
        $NodeExitCode = $LASTEXITCODE
        foreach ($OutputLine in $NodeOutput) { Write-Output $OutputLine }
        if ($NodeExitCode -eq 0) { break }

        $NodeFailureText = ($NodeOutput | ForEach-Object { $_.ToString() }) -join [Environment]::NewLine
        $WebViewStartupTimedOut = $NodeFailureText -match "Timed out waiting for the installed application's WebView2 debugging endpoint"
        if ($Attempt -eq 1 -and $WebViewStartupTimedOut) {
            Write-Output 'The isolated WebView2 endpoint missed its first startup window. Retrying this persistence phase once.'
            Start-Sleep -Seconds 2
            continue
        }

        throw "Prompt Studio persistence phase '$Phase' failed with Node exit code $NodeExitCode.`n$NodeFailureText"
    }

    $ContainedProfile = Resolve-ContainedPath -Path $Profile -Root $TestRoot -Description 'Windows profile fixture'
    Assert-NoReparsePointsInTree $ContainedProfile
}

function Remove-IsolatedRegistration([string]$Hive) {
    if ($null -eq $Target) { return }
    $UninstallRoot = Join-Path $Hive 'Software\Microsoft\Windows\CurrentVersion\Uninstall'
    $RegistrationPath = Join-Path $UninstallRoot ($ExpectedAppId + '_is1')
    if (!(Test-Path -LiteralPath $RegistrationPath)) { return }

    $Registration = Get-ItemProperty -LiteralPath $RegistrationPath -ErrorAction Stop
    if ([string]::IsNullOrWhiteSpace($Registration.InstallLocation)) {
        throw "Refusing failure cleanup because the diagnostic registration in $Hive has no install location."
    }
    $RegisteredDirectory = Resolve-ContainedPath -Path $Registration.InstallLocation -Root $TestRoot -Description 'registered diagnostic install directory'
    $VerifiedTarget = Resolve-ContainedPath -Path $Target -Root $TestRoot -Description 'diagnostic install directory'
    if ((Get-ComparablePath $RegisteredDirectory) -ine (Get-ComparablePath $VerifiedTarget)) {
        throw "Refusing failure cleanup because the diagnostic registration in $Hive does not point to this fixture case."
    }
    if (!(Test-Path -LiteralPath $RegisteredDirectory -PathType Container)) {
        throw "The diagnostic registration in $Hive points to a missing fixture directory."
    }
    $RegisteredUninstaller = Resolve-ContainedPath -Path (Join-Path $RegisteredDirectory 'unins000.exe') -Root $TestRoot -Description 'registered fixture uninstaller'
    if (!(Test-Path -LiteralPath $RegisteredUninstaller -PathType Leaf)) {
        throw "The diagnostic registration in $Hive has no uninstaller in its verified fixture directory."
    }

    $CleanupLog = Get-FixtureLogPath 'failure-cleanup.log'
    Invoke-IsolatedInstaller $RegisteredUninstaller ('/VERYSILENT /SUPPRESSMSGBOXES /NORESTART /LOG="' + $CleanupLog + '"')
    if (Test-Path -LiteralPath $RegistrationPath) {
        throw "The diagnostic uninstall registration survived failure cleanup in $Hive."
    }
}

Assert-NoReparsePointsInPath $AllowedFixtureRoot
$RequestedTestRoot = [IO.Path]::GetFullPath($FixtureRoot)
if (!(Test-PathWithinRoot -Path $RequestedTestRoot -Root $AllowedFixtureRoot)) {
    throw "FixtureRoot must be a case-specific directory beneath '$AllowedFixtureRoot'."
}
$TestRoot = Resolve-ContainedPath -Path $RequestedTestRoot -Root $AllowedFixtureRoot -Description 'fixture root'
if (!(Test-Path -LiteralPath $TestRoot -PathType Container)) {
    throw 'FixtureRoot must already exist and contain the diagnostic package.'
}

$FormalAppGuid = [Guid]::Parse('A8A01C8C-7B35-4F18-9C14-72CAEE75A811')
if ($AppGuid -eq [Guid]::Empty -or $AppGuid -eq $FormalAppGuid) {
    throw 'Installer verification requires a non-formal application ID reserved for isolated diagnostics.'
}
$CanonicalAppGuid = $AppGuid.ToString('D').ToUpperInvariant()
$ExpectedAppId = '{' + $CanonicalAppGuid + '}'
$ExpectedShortcutGroup = 'CleanText Studio Test ' + $CanonicalAppGuid.Substring(0, 8)
if ($ShortcutGroup -and $ShortcutGroup -cne $ExpectedShortcutGroup) {
    throw "The isolated shortcut group must be '$ExpectedShortcutGroup' for AppId $ExpectedAppId."
}
$ShortcutGroup = $ExpectedShortcutGroup

$Installer = Resolve-ContainedPath -Path $Installer -Root $TestRoot -Description 'diagnostic installer'
if (!(Test-Path -LiteralPath $Installer -PathType Leaf)) { throw 'The diagnostic installer file does not exist.' }
$IdentityPath = Resolve-ContainedPath `
    -Path (Join-Path (Split-Path -Parent $Installer) 'DIAGNOSTIC-BUILD-IDENTITY.json') `
    -Root $TestRoot `
    -Description 'diagnostic package identity'
if (!(Test-Path -LiteralPath $IdentityPath -PathType Leaf)) {
    throw 'The diagnostic package must include identity metadata from build-installer.ps1.'
}
    $Identity = Get-Content -Raw -LiteralPath $IdentityPath | ConvertFrom-Json
if ($Identity.diagnostic -ne $true -or $Identity.app_id -cne $ExpectedAppId) {
    throw 'The package is not a diagnostic build with the supplied isolated AppId.'
}
if ($Identity.app_id_compile_define -cne ('/DAppGuid=' + $ExpectedAppId)) {
    throw 'The diagnostic build metadata does not record the isolated AppId compiler define.'
}
if ($Identity.compiled_app_id_identity -cne ('CTS AppId=' + $ExpectedAppId)) {
    throw 'The diagnostic package metadata does not match its embedded compiled AppId identity.'
}
if ($Identity.diagnostic_app_id_compile_define -cne ('/DDiagnosticAppGuid=' + $ExpectedAppId)) {
    throw 'The diagnostic build metadata does not record the matching AppId compile-time guard.'
}
if ($Identity.native_executable_sha256 -notmatch '^[0-9a-fA-F]{64}$' -or
    $Identity.native_executable_size_bytes -le 0) {
    throw 'The diagnostic package identity does not contain a valid native payload identity.'
}
$NativeExecutablePath = Join-Path $Workspace 'web\src-tauri\target\release\cleantext-studio.exe'
if (!(Test-Path -LiteralPath $NativeExecutablePath -PathType Leaf)) {
    throw 'The current native executable is required to verify the diagnostic package payload identity.'
}
$NativeExecutableHash = (Get-FileHash -Algorithm SHA256 -LiteralPath $NativeExecutablePath).Hash.ToLowerInvariant()
if ($Identity.native_executable_sha256.ToLowerInvariant() -cne $NativeExecutableHash -or
    $Identity.native_executable_size_bytes -ne (Get-Item -LiteralPath $NativeExecutablePath).Length) {
    throw 'The diagnostic installer identity does not match the current native executable.'
}
if ($Identity.build_label -notmatch '^\d+\.\d+\.\d+(?:-rc\.\d+)?$') {
    throw 'The diagnostic package identity contains an invalid build label.'
}
$VersionParts = [regex]::Match($Identity.build_label, '^(\d+)\.(\d+)\.(\d+)(?:-rc\.(\d+))?$')
$ExpectedFileVersion = '{0}.{1}.{2}.{3}' -f $VersionParts.Groups[1].Value, $VersionParts.Groups[2].Value,
    $VersionParts.Groups[3].Value, $(if ($VersionParts.Groups[4].Success) { $VersionParts.Groups[4].Value } else { '0' })
if ($Identity.file_version -cne $ExpectedFileVersion) {
    throw 'The diagnostic package file-version metadata does not match its build label.'
}
$ExpectedInstallerName = 'CleanText-Studio-v' + $Identity.build_label + '-DIAGNOSTIC-Windows-x64-Setup.exe'
if ($Identity.setup_file -cne $ExpectedInstallerName -or (Split-Path -Leaf $Installer) -cne $ExpectedInstallerName) {
    throw 'The diagnostic package filename does not match the build metadata.'
}
if ($Identity.shortcut_group -cne $ExpectedShortcutGroup) {
    throw 'The diagnostic package shortcut metadata does not match the supplied test AppId.'
}
if ($Identity.setup_sha256 -notmatch '^[0-9a-fA-F]{64}$') {
    throw 'The diagnostic package identity contains an invalid setup checksum.'
}
$InstallerHash = (Get-FileHash -Algorithm SHA256 -LiteralPath $Installer).Hash.ToLowerInvariant()
if ($Identity.setup_sha256.ToLowerInvariant() -cne $InstallerHash) {
    throw 'The diagnostic package checksum does not match the exact installer file being verified.'
}
$InstallerVersionInfo = [Diagnostics.FileVersionInfo]::GetVersionInfo($Installer)
$EmbeddedTextVersion = $InstallerVersionInfo.FileVersion.Trim()
$EmbeddedProductVersion = $InstallerVersionInfo.ProductVersion.Trim()
$EmbeddedNumericVersion = '{0}.{1}.{2}.{3}' -f $InstallerVersionInfo.FileMajorPart,
    $InstallerVersionInfo.FileMinorPart, $InstallerVersionInfo.FileBuildPart, $InstallerVersionInfo.FilePrivatePart
if ($EmbeddedTextVersion -cne $Identity.build_label -or $EmbeddedProductVersion -cne $Identity.build_label) {
    throw "The installer text version '$EmbeddedTextVersion' and product version '$EmbeddedProductVersion' do not match '$($Identity.build_label)'."
}
if ($EmbeddedNumericVersion -cne $ExpectedFileVersion) {
    throw "The installer numeric file version '$EmbeddedNumericVersion' does not match '$ExpectedFileVersion'."
}
$ExpectedIdentityCompany = 'CTS AppId=' + $ExpectedAppId
if ($InstallerVersionInfo.CompanyName.Trim() -cne $ExpectedIdentityCompany) {
    throw "The compiled installer does not embed the expected AppId identity '$ExpectedIdentityCompany'."
}

$Profile = Resolve-ContainedPath -Path (Join-Path $TestRoot 'profile') -Root $TestRoot -Description 'disposable Windows profile'
if (Test-Path -LiteralPath $Profile) {
    throw "The disposable profile already exists: '$Profile'. Use a fresh fixture root."
}
$Target = $null
$UninstallRoot = 'Software\Microsoft\Windows\CurrentVersion\Uninstall\'
$UninstallKey = $UninstallRoot + $ExpectedAppId + '_is1'
$ProtectedAppIds = @($ExpectedAppId)
foreach ($Hive in 'HKCU:', 'HKLM:') {
    foreach ($ProtectedAppId in $ProtectedAppIds) {
        $RegistrationPath = Join-Path $Hive ($UninstallRoot + $ProtectedAppId + '_is1')
        if (Test-Path -LiteralPath $RegistrationPath) {
            $Registration = Get-ItemProperty -LiteralPath $RegistrationPath
            $RegisteredDirectory = $Registration.InstallLocation
            if ([string]::IsNullOrWhiteSpace($RegisteredDirectory) -or
                !(Test-PathWithinRoot -Path $RegisteredDirectory -Root $TestRoot)) {
                throw "Refusing diagnostic installation because AppId $ProtectedAppId is already registered outside this fixture in $Hive."
            }
            throw "AppId $ProtectedAppId is already registered inside this fixture in $Hive. Use a fresh fixture root."
        }
    }
}

$EnvironmentNames = @('APPDATA', 'LOCALAPPDATA', 'TEMP', 'TMP', 'WEBVIEW2_USER_DATA_FOLDER', 'WEBVIEW2_ADDITIONAL_BROWSER_ARGUMENTS', 'CLEANTEXT_DATA_HOME', 'CLEANTEXT_CONFIG_HOME')
$OriginalEnvironment = @{}
foreach ($Name in $EnvironmentNames) {
    $OriginalEnvironment[$Name] = [Environment]::GetEnvironmentVariable($Name, 'Process')
}
$ProfileCreated = $false

try {
    $env:LOCALAPPDATA = Join-Path $TestRoot 'l'
    $env:APPDATA = Join-Path $TestRoot 'r'
    $env:CLEANTEXT_DATA_HOME = Join-Path $Profile 'LocalAppData\CleanText Studio'
    $env:CLEANTEXT_CONFIG_HOME = Join-Path $Profile 'RoamingAppData\CleanText Studio'
    $env:WEBVIEW2_USER_DATA_FOLDER = Join-Path $Profile 'WebView2'
    $env:WEBVIEW2_ADDITIONAL_BROWSER_ARGUMENTS = ''
    $env:TEMP = Join-Path $Profile 'Temp'
    $env:TMP = $env:TEMP

    $ProfileDirectories = @(
        $env:LOCALAPPDATA,
        $env:APPDATA,
        $env:CLEANTEXT_DATA_HOME,
        $env:CLEANTEXT_CONFIG_HOME,
        $env:WEBVIEW2_USER_DATA_FOLDER,
        $env:TEMP,
        (Join-Path $env:APPDATA 'Microsoft\Windows\Start Menu\Programs'),
        (Join-Path $env:CLEANTEXT_DATA_HOME 'models\qwen3.5-2b-q4km')
    )
    $ProfileCreated = $true
    foreach ($Directory in $ProfileDirectories) {
        $ContainedDirectory = Resolve-ContainedPath -Path $Directory -Root $TestRoot -Description 'profile fixture directory'
        New-Item -ItemType Directory -Path $ContainedDirectory -Force | Out-Null
    }

    if ($UseDefaultDirectory) {
        $Target = Resolve-ContainedPath `
            -Path (Join-Path $env:LOCALAPPDATA 'Programs\CleanText Studio') `
            -Root $TestRoot `
            -Description 'default disposable install directory'
    } else {
        $Target = Resolve-ContainedPath `
            -Path (Join-Path $TestRoot $InstallDirectory) `
            -Root $TestRoot `
            -Description 'disposable install directory'
    }
    if (Test-Path -LiteralPath $Target) {
        throw "The disposable install directory already exists: '$Target'. Use a fresh fixture root."
    }
    if ((Test-PathWithinRoot -Path $Target -Root $Profile -AllowRoot) -or
        (Test-PathWithinRoot -Path $Profile -Root $Target -AllowRoot)) {
        throw 'The disposable installation directory and profile fixture must be separate paths.'
    }
    $TargetApp = Join-Path $Target 'cleantext-studio.exe'

    $DataHome = $env:CLEANTEXT_DATA_HOME
    $ConfigHome = $env:CLEANTEXT_CONFIG_HOME
    $PromptFixture = Resolve-ContainedPath `
        -Path (Join-Path $ConfigHome 'prompt_templates.json') `
        -Root $TestRoot `
        -Description 'prompt-template fixture'
    $PromptFixtureContents = '{"schema_version":1,"templates":[{"id":"rc1-retention-fixture","name":"RC1 retention fixture","version":"1.0","author":"CleanText Studio test","scenario":"installer acceptance","language":"en","structure":"Preserve this diagnostic fixture."}]}'
    Write-Utf8NoBom $PromptFixture $PromptFixtureContents
    $PromptHash = (Get-FileHash -Algorithm SHA256 -LiteralPath $PromptFixture).Hash

    $ModelFixture = Resolve-ContainedPath `
        -Path (Join-Path $DataHome 'models\qwen3.5-2b-q4km\Qwen_Qwen3.5-2B-Q4_K_M.gguf') `
        -Root $TestRoot `
        -Description 'model file fixture'
    $ModelFixtureContents = 'isolated model-storage retention fixture'
    Write-Utf8NoBom $ModelFixture $ModelFixtureContents
    $ModelHash = (Get-FileHash -Algorithm SHA256 -LiteralPath $ModelFixture).Hash
    $ModelRegistry = [ordered]@{
        schema_version = 1
        models = [ordered]@{
            'qwen3.5-2b-q4km' = [ordered]@{
                path = $ModelFixture
                size_bytes = [Text.Encoding]::UTF8.GetByteCount($ModelFixtureContents)
                sha256 = $ModelHash.ToLowerInvariant()
            }
        }
    }
    $ModelRegistryFixture = Resolve-ContainedPath `
        -Path (Join-Path $DataHome 'models.json') `
        -Root $TestRoot `
        -Description 'model registry fixture'
    Write-Utf8NoBom $ModelRegistryFixture ($ModelRegistry | ConvertTo-Json -Depth 6)
    $ModelRegistryHash = (Get-FileHash -Algorithm SHA256 -LiteralPath $ModelRegistryFixture).Hash

    $StartMenu = Join-Path $env:APPDATA 'Microsoft\Windows\Start Menu\Programs'
    $ShortcutDirectory = Resolve-ContainedPath `
        -Path (Join-Path $StartMenu $ShortcutGroup) `
        -Root $TestRoot `
        -Description 'Start Menu shortcut directory'
    $ShortcutLink = Join-Path $ShortcutDirectory ($ShortcutGroup + '.lnk')
    if (Test-Path -LiteralPath $ShortcutDirectory) {
        throw "The isolated Start Menu shortcut group already exists: '$ShortcutDirectory'. Use a fresh fixture root."
    }

    Install-Isolated 'fresh-install.log'
    $CurrentUserRegistration = 'HKCU:\' + $UninstallKey
    $LocalMachineRegistration = 'HKLM:\' + $UninstallKey
    if (!(Test-Path -LiteralPath $CurrentUserRegistration)) {
        throw 'The isolated per-user uninstall registration was not created.'
    }
    if (Test-Path -LiteralPath $LocalMachineRegistration) {
        throw 'The diagnostic installer unexpectedly created a machine-wide uninstall registration.'
    }
    $Registration = Get-ItemProperty -LiteralPath $CurrentUserRegistration
    if ((Get-ComparablePath $Registration.InstallLocation) -ine (Get-ComparablePath $Target)) {
        throw "The registered install location '$($Registration.InstallLocation)' did not match '$Target'."
    }
    $Uninstaller = Resolve-ContainedPath -Path (Join-Path $Target 'unins000.exe') -Root $TestRoot -Description 'isolated uninstaller'
    if (!(Test-Path -LiteralPath $Uninstaller -PathType Leaf)) { throw 'The selected installation folder is missing its uninstaller.' }
    $ShortcutLink = Resolve-ContainedPath -Path $ShortcutLink -Root $TestRoot -Description 'Start Menu shortcut'
    if (!(Test-Path -LiteralPath $ShortcutLink -PathType Leaf)) {
        throw "The exact isolated Start Menu shortcut was not created at '$ShortcutLink'."
    }
    $Shell = New-Object -ComObject WScript.Shell
    $ShortcutTarget = [IO.Path]::GetFullPath($Shell.CreateShortcut($ShortcutLink).TargetPath)
    if ($ShortcutTarget -ine [IO.Path]::GetFullPath($TargetApp)) {
        throw "The isolated Start Menu shortcut points to '$ShortcutTarget', not '$TargetApp'."
    }

    $TargetApp = Resolve-ContainedPath -Path $TargetApp -Root $TestRoot -Description 'installed application executable'
    Invoke-InstallerPromptPersistence 'seed'

    Install-Isolated 'reinstall.log'
    $MatchingRegistrations = @(Get-ChildItem 'HKCU:\Software\Microsoft\Windows\CurrentVersion\Uninstall' |
        Where-Object { $_.PSChildName -like ($ExpectedAppId + '*') })
    if ($MatchingRegistrations.Count -ne 1) {
        throw 'Reinstall created duplicate per-user uninstall registrations.'
    }
    Invoke-InstallerPromptPersistence 'verify'

    $Uninstaller = Resolve-ContainedPath -Path (Join-Path $Target 'unins000.exe') -Root $TestRoot -Description 'isolated uninstaller'
    Invoke-IsolatedInstaller $Uninstaller ('/VERYSILENT /SUPPRESSMSGBOXES /NORESTART /LOG="' + (Get-FixtureLogPath 'uninstall.log') + '"')
    $TargetApp = Resolve-ContainedPath -Path (Join-Path $Target 'cleantext-studio.exe') -Root $TestRoot -Description 'installed application executable'
    if (Test-Path -LiteralPath $TargetApp) { throw 'The application executable survived uninstallation.' }
    if (Test-Path -LiteralPath $CurrentUserRegistration) { throw 'The isolated uninstall registration survived uninstallation.' }
    $ShortcutLink = Resolve-ContainedPath -Path (Join-Path $ShortcutDirectory ($ShortcutGroup + '.lnk')) -Root $TestRoot -Description 'Start Menu shortcut'
    if (Test-Path -LiteralPath $ShortcutLink) { throw 'The exact Start Menu shortcut survived uninstallation.' }
    $PromptFixture = Resolve-ContainedPath -Path $PromptFixture -Root $TestRoot -Description 'prompt-template fixture'
    $ModelFixture = Resolve-ContainedPath -Path $ModelFixture -Root $TestRoot -Description 'model file fixture'
    $ModelRegistryFixture = Resolve-ContainedPath -Path $ModelRegistryFixture -Root $TestRoot -Description 'model registry fixture'
    Write-Output 'Fixture-only check: legacy prompt_templates.json retention.'
    if ((Get-FileHash -Algorithm SHA256 -LiteralPath $PromptFixture).Hash -cne $PromptHash) {
        throw 'The fixture-only legacy prompt_templates.json was modified or removed during uninstallation.'
    }
    Write-Output 'Fixture-only check: model file and model registry retention.'
    if ((Get-FileHash -Algorithm SHA256 -LiteralPath $ModelFixture).Hash -cne $ModelHash) {
        throw 'The fixture-only model file was modified or removed during uninstallation.'
    }
    if ((Get-FileHash -Algorithm SHA256 -LiteralPath $ModelRegistryFixture).Hash -cne $ModelRegistryHash) {
        throw 'The model registry fixture was modified or removed during uninstallation.'
    }

    Install-Isolated 'install-after-uninstall.log'
    Invoke-InstallerPromptPersistence 'verify'
    $Uninstaller = Resolve-ContainedPath -Path (Join-Path $Target 'unins000.exe') -Root $TestRoot -Description 'isolated uninstaller'
    Invoke-IsolatedInstaller $Uninstaller ('/VERYSILENT /SUPPRESSMSGBOXES /NORESTART /LOG="' + (Get-FixtureLogPath 'final-uninstall.log') + '"')
    if (Test-Path -LiteralPath $CurrentUserRegistration) { throw 'The final uninstall registration survived cleanup.' }
    $TargetApp = Resolve-ContainedPath -Path (Join-Path $Target 'cleantext-studio.exe') -Root $TestRoot -Description 'installed application executable'
    if (Test-Path -LiteralPath $TargetApp) { throw 'The application executable survived the final uninstall.' }
    $ShortcutLink = Resolve-ContainedPath -Path (Join-Path $ShortcutDirectory ($ShortcutGroup + '.lnk')) -Root $TestRoot -Description 'Start Menu shortcut'
    if (Test-Path -LiteralPath $ShortcutLink) { throw 'The Start Menu shortcut survived the final uninstall.' }
} finally {
    try {
        Remove-IsolatedRegistration 'HKCU:'
        Remove-IsolatedRegistration 'HKLM:'

        if ($null -ne $Target) {
            $Target = Resolve-ContainedPath -Path $Target -Root $TestRoot -Description 'install directory'
            $TargetApp = Join-Path $Target 'cleantext-studio.exe'
            if (Test-Path -LiteralPath $TargetApp) {
                throw "The isolated application executable survived cleanup in '$Target'."
            }
            Remove-ContainedTree -Path $Target -Root $TestRoot -Description 'install directory'
        }
        if ($ProfileCreated) {
            $Profile = Resolve-ContainedPath -Path $Profile -Root $TestRoot -Description 'Windows profile fixture'
            Remove-ContainedTree -Path $Profile -Root $TestRoot -Description 'Windows profile fixture'
        }
        foreach ($Directory in @(
            (Join-Path $TestRoot 'l'),
            (Join-Path $TestRoot 'r')
        )) {
            $ContainedDirectory = Resolve-ContainedPath -Path $Directory -Root $TestRoot -Description 'installer shell-folder fixture'
            Remove-ContainedTree -Path $ContainedDirectory -Root $TestRoot -Description 'installer shell-folder fixture'
        }
    } finally {
        foreach ($Name in $EnvironmentNames) {
            [Environment]::SetEnvironmentVariable($Name, $OriginalEnvironment[$Name], 'Process')
        }
    }
}

Write-Output 'Verified the exact diagnostic package, installed Prompt Studio IndexedDB persistence across reinstall, uninstall cleanup, fixture-only legacy prompt/model retention, and final cleanup.'
