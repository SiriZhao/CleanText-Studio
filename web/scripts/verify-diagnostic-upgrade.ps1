param(
    [string]$Compiler,
    [Parameter(Mandatory)][string]$PriorInstaller,
    [Parameter(Mandatory)][string]$FixtureRoot
)

$ErrorActionPreference = 'Stop'
$Workspace = (Resolve-Path -LiteralPath (Join-Path $PSScriptRoot '..\..')).Path
$AllowedFixtureRoot = [IO.Path]::GetFullPath((Join-Path $Workspace '.tmp\installer-fixtures'))

function Test-PathWithinRoot([string]$Path, [string]$Root) {
    $FullPath = [IO.Path]::GetFullPath($Path).TrimEnd([char[]]@('\', '/'))
    $FullRoot = [IO.Path]::GetFullPath($Root).TrimEnd([char[]]@('\', '/'))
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

function Resolve-ContainedPath([string]$Path, [string]$Root, [string]$Description) {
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
        throw "Resolved $Description escapes the disposable fixture root: '$FullPath'."
    }
    return $FullPath
}

function Assert-NoReparsePointsInTree([string]$Path) {
    Assert-NoReparsePointsInPath $Path
    foreach ($Item in (Get-ChildItem -LiteralPath $Path -Force -Recurse -ErrorAction Stop)) {
        if (($Item.Attributes -band [IO.FileAttributes]::ReparsePoint) -ne 0) {
            throw "Refusing cleanup because the fixture contains a junction or symbolic link: '$($Item.FullName)'."
        }
    }
}

function Remove-FixtureTree([string]$Path, [string]$Root, [string]$Description) {
    if (!(Test-PathWithinRoot $Path $Root)) { throw "$Description escapes the disposable fixture root: '$Path'." }
    Assert-NoReparsePointsInPath $Path
    if (!(Test-Path -LiteralPath $Path)) { return }
    Assert-NoReparsePointsInTree $Path
    Remove-Item -LiteralPath $Path -Recurse -Force
    if (Test-Path -LiteralPath $Path) { throw "Could not remove disposable $Description '$Path'." }
}

function Wait-FixtureShutdown([string]$Directory) {
    # The WebView host can exit before the JSONL workers finish closing stdin.
    # Windows can leave ExecutablePath null even while an image is mapped.
    $Elapsed = [Diagnostics.Stopwatch]::StartNew()
    do {
        $Active = @(Get-CimInstance Win32_Process -Filter "Name='cleantext-studio.exe' OR Name='cleantext-engine.exe'" |
            Where-Object { ($_.ExecutablePath -and (Test-PathWithinRoot $_.ExecutablePath $Directory)) -or
                ($_.CommandLine -and $_.CommandLine.Contains($Directory + '\')) })
        if (!$Active.Count) {
            try {
                # Probe the exact installed image for a remaining Windows loader lock.
                $Probe = [IO.File]::Open((Join-Path $Directory 'cleantext-engine.exe'), 'Open', 'ReadWrite', 'None')
                $Probe.Dispose()
                return $Elapsed.ElapsedMilliseconds
            } catch [IO.IOException] { }
        }
        Start-Sleep -Milliseconds 200
    } while ($Elapsed.Elapsed.TotalSeconds -lt 30)
    throw "Installed runtime is still in use after 30 seconds. Process IDs: $($Active.ProcessId -join ', ')"
}

function Invoke-FixtureInstaller([string]$Executable, [string]$Arguments, [string]$LogName) {
    $LogPath = Resolve-ContainedPath (Join-Path $TestRoot $LogName) $TestRoot 'installer log'
    $Process = Start-Process -FilePath $Executable `
        -ArgumentList ($Arguments + ' /LOG="' + $LogPath + '"') `
        -WindowStyle Hidden -Wait -PassThru
    if ($Process.ExitCode -ne 0) { throw "Installer exited $($Process.ExitCode). See '$LogPath'." }
}

Assert-NoReparsePointsInPath $AllowedFixtureRoot
$TestRoot = Resolve-ContainedPath $FixtureRoot $AllowedFixtureRoot 'upgrade fixture'
if (!(Test-Path -LiteralPath $TestRoot -PathType Container)) { throw 'FixtureRoot must already exist.' }
if (Get-ChildItem -LiteralPath $TestRoot -Force | Select-Object -First 1) {
    throw 'Use a fresh fixture root for the RC upgrade check.'
}

$PriorInstaller = Resolve-ContainedPath $PriorInstaller $AllowedFixtureRoot 'prior diagnostic installer'
if (!(Test-Path -LiteralPath $PriorInstaller -PathType Leaf)) { throw 'PriorInstaller does not exist.' }
$PriorIdentityPath = Resolve-ContainedPath `
    (Join-Path (Split-Path -Parent $PriorInstaller) 'DIAGNOSTIC-BUILD-IDENTITY.json') `
    $AllowedFixtureRoot 'prior diagnostic identity'
if (!(Test-Path -LiteralPath $PriorIdentityPath -PathType Leaf)) { throw 'Prior diagnostic identity metadata is missing.' }
$PriorIdentity = Get-Content -Raw -LiteralPath $PriorIdentityPath | ConvertFrom-Json
$PriorGuid = [Guid]::Parse(($PriorIdentity.app_id -replace '[{}]', ''))
$FormalGuid = [Guid]::Parse('A8A01C8C-7B35-4F18-9C14-72CAEE75A811')
$PriorAppId = '{' + $PriorGuid.ToString('D').ToUpperInvariant() + '}'
if ($PriorIdentity.diagnostic -ne $true -or $PriorGuid -eq [Guid]::Empty -or $PriorGuid -eq $FormalGuid -or
    $PriorIdentity.app_id -cne $PriorAppId) {
    throw 'The prior package must be a diagnostic build with a random non-formal AppId.'
}
if ($PriorIdentity.build_label -notmatch '^\d+\.\d+\.\d+(?:-rc\.\d+)?$' -or
    $PriorIdentity.setup_file -cne (Split-Path -Leaf $PriorInstaller)) {
    throw 'The prior package identity is not a named diagnostic release or candidate.'
}
if ($PriorIdentity.app_id_compile_define -cne ('/DAppGuid=' + $PriorAppId) -or
    $PriorIdentity.compiled_app_id_identity -cne ('CTS AppId=' + $PriorAppId) -or
    $PriorIdentity.diagnostic_app_id_compile_define -cne ('/DDiagnosticAppGuid=' + $PriorAppId)) {
    throw 'The prior package identity does not agree with its recorded diagnostic compiler defines.'
}
$PriorInstallerHash = (Get-FileHash -Algorithm SHA256 -LiteralPath $PriorInstaller).Hash.ToLowerInvariant()
if ($PriorIdentity.setup_sha256 -cne $PriorInstallerHash) { throw 'The prior diagnostic package checksum is invalid.' }
$PriorVersionInfo = [Diagnostics.FileVersionInfo]::GetVersionInfo($PriorInstaller)
if ($PriorVersionInfo.FileVersion.Trim() -cne $PriorIdentity.build_label -or
    $PriorVersionInfo.ProductVersion.Trim() -cne $PriorIdentity.build_label -or
    $PriorVersionInfo.CompanyName.Trim() -cne ('CTS AppId=' + $PriorAppId)) {
    throw 'The prior diagnostic package PE version or AppId identity does not match its build record.'
}

$UninstallRelativeKey = 'Software\Microsoft\Windows\CurrentVersion\Uninstall\' + $PriorAppId + '_is1'
$UninstallKey = 'HKCU:\' + $UninstallRelativeKey
$MachineUninstallKey = 'HKLM:\' + $UninstallRelativeKey
if ((Test-Path -LiteralPath $UninstallKey) -or (Test-Path -LiteralPath $MachineUninstallKey)) {
    throw 'The prior diagnostic AppId is already registered. Use a fresh RC package identity.'
}

$Metadata = Get-Content -Raw -LiteralPath (Join-Path $PSScriptRoot '..\package.json') | ConvertFrom-Json
$CurrentVersionInfo = Get-Content -Raw -LiteralPath (Join-Path $PSScriptRoot '..\src-tauri\tauri.conf.json') | ConvertFrom-Json
$VersionPattern = '^(\d+\.\d+\.\d+)(?:-rc\.(\d+))?$'
if ($Metadata.version -ne $CurrentVersionInfo.version -or $Metadata.version -notmatch $VersionPattern) {
    throw 'The candidate desktop version must match the Tauri manifest.'
}
$Prior = [regex]::Match($PriorIdentity.build_label, $VersionPattern)
$Next = [regex]::Match($Metadata.version, $VersionPattern)
$CoreOrder = ([version]$Next.Groups[1].Value).CompareTo([version]$Prior.Groups[1].Value)
if ($CoreOrder -lt 0 -or ($CoreOrder -eq 0 -and (!$Prior.Groups[2].Success -or
    ($Next.Groups[2].Success -and [int]$Next.Groups[2].Value -le [int]$Prior.Groups[2].Value)))) {
    throw 'The upgrade must advance the release version or its candidate sequence.'
}

if (!$Compiler) { $Compiler = (Get-Command ISCC.exe -ErrorAction SilentlyContinue).Source }
if (!$Compiler) {
    $Compiler = @(
        (Join-Path $env:LOCALAPPDATA 'Programs\Inno Setup 6\ISCC.exe'),
        (Join-Path ([Environment]::GetFolderPath('LocalApplicationData')) 'Programs\Inno Setup 6\ISCC.exe'),
        (Join-Path ([Environment]::GetFolderPath('ProgramFilesX86')) 'Inno Setup 6\ISCC.exe')
    ) | Where-Object { Test-Path -LiteralPath $_ } | Select-Object -First 1
}
if (!$Compiler) { throw 'Inno Setup 6 is required for the candidate upgrade build.' }
$Compiler = (Resolve-Path -LiteralPath $Compiler -ErrorAction Stop).ProviderPath

$AppGuid = $PriorGuid.ToString('D').ToUpperInvariant()
$ShortcutGroup = 'CleanText Studio Test ' + $AppGuid.Substring(0, 8)
$Target = Resolve-ContainedPath (Join-Path $TestRoot 'installed') $TestRoot 'upgrade install directory'
$Profile = Resolve-ContainedPath (Join-Path $TestRoot 'profile') $TestRoot 'isolated upgrade profile'
$OldExecutable = Join-Path $Target 'cleantext-studio.exe'
$CandidateExecutable = $OldExecutable
$CandidateBuild = Join-Path $PSScriptRoot 'build-installer.ps1'
$CandidateSetup = Join-Path $TestRoot ('CleanText-Studio-v' + $Metadata.version + '-DIAGNOSTIC-Windows-x64-Setup.exe')
$CandidateIdentityPath = Join-Path $TestRoot 'DIAGNOSTIC-BUILD-IDENTITY.json'
$StableLaunchProcess = $null
$EnvironmentNames = @('APPDATA', 'LOCALAPPDATA', 'TEMP', 'TMP', 'WEBVIEW2_USER_DATA_FOLDER',
    'WEBVIEW2_ADDITIONAL_BROWSER_ARGUMENTS', 'CLEANTEXT_DATA_HOME', 'CLEANTEXT_CONFIG_HOME', 'CLEANTEXT_SKIP_NATIVE_CLIPBOARD')
$OriginalEnvironment = @{}
foreach ($Name in $EnvironmentNames) { $OriginalEnvironment[$Name] = [Environment]::GetEnvironmentVariable($Name, 'Process') }

try {
    $env:APPDATA = Join-Path $Profile 'RoamingAppData'
    $env:LOCALAPPDATA = Join-Path $Profile 'LocalAppData'
    $env:CLEANTEXT_CONFIG_HOME = Join-Path $env:APPDATA 'CleanText Studio'
    $env:CLEANTEXT_DATA_HOME = Join-Path $env:LOCALAPPDATA 'CleanText Studio'
    $env:WEBVIEW2_USER_DATA_FOLDER = Join-Path $Profile 'WebView2'
    $env:WEBVIEW2_ADDITIONAL_BROWSER_ARGUMENTS = ''
    $env:TEMP = Join-Path $Profile 'Temp'
    $env:TMP = $env:TEMP
    foreach ($Directory in @($env:APPDATA, $env:LOCALAPPDATA, $env:CLEANTEXT_CONFIG_HOME,
            $env:CLEANTEXT_DATA_HOME, $env:WEBVIEW2_USER_DATA_FOLDER, $env:TEMP,
            (Join-Path $env:APPDATA 'Microsoft\Windows\Start Menu\Programs'))) {
        New-Item -ItemType Directory -Path (Resolve-ContainedPath $Directory $TestRoot 'profile directory') -Force | Out-Null
    }

    $DataFixture = Join-Path $env:CLEANTEXT_DATA_HOME 'retained-workspace.json'
    $DataContents = '{"schema_version":1,"workspace_id":"rc-upgrade-fixture","prompt_template":"Ship {{project_name}} for {{version}}","variables":{"project_name":"fixture","version":"3.0.0"}}'
    [IO.File]::WriteAllText($DataFixture, $DataContents, [Text.UTF8Encoding]::new($false))
    $DataHash = (Get-FileHash -Algorithm SHA256 -LiteralPath $DataFixture).Hash

    $InstallArguments = '/VERYSILENT /SUPPRESSMSGBOXES /NORESTART /CURRENTUSER /DIR="' + $Target + '"'
    Invoke-FixtureInstaller $PriorInstaller $InstallArguments 'prior-install.log'
    if (!(Test-Path -LiteralPath $UninstallKey)) { throw 'The prior build did not create its isolated per-user uninstall registration.' }
    if (Test-Path -LiteralPath $MachineUninstallKey) { throw 'The prior build unexpectedly created a machine-wide registration.' }
    $PriorRegistration = Get-ItemProperty -LiteralPath $UninstallKey -ErrorAction Stop
    if ([IO.Path]::GetFullPath($PriorRegistration.InstallLocation).TrimEnd('\') -ine $Target.TrimEnd('\')) {
        throw 'The prior build registered an unexpected installation folder.'
    }
    $PriorExecutableHash = (Get-FileHash -Algorithm SHA256 -LiteralPath $OldExecutable).Hash.ToLowerInvariant()
    if ($PriorExecutableHash -cne $PriorIdentity.native_executable_sha256.ToLowerInvariant()) {
        throw 'The installed prior build executable does not match the prior diagnostic package identity.'
    }

    & $CandidateBuild -Compiler $Compiler -OutputDirectory $TestRoot -TestAppGuid $AppGuid
    if (!(Test-Path -LiteralPath $CandidateSetup -PathType Leaf) -or
        !(Test-Path -LiteralPath $CandidateIdentityPath -PathType Leaf)) {
        throw 'The candidate diagnostic setup or its identity metadata was not created.'
    }
    $CandidateIdentity = Get-Content -Raw -LiteralPath $CandidateIdentityPath | ConvertFrom-Json
    $CandidateSetupHash = (Get-FileHash -Algorithm SHA256 -LiteralPath $CandidateSetup).Hash.ToLowerInvariant()
    if ($CandidateIdentity.diagnostic -ne $true -or $CandidateIdentity.app_id -cne $PriorAppId -or
        $CandidateIdentity.build_label -cne $Metadata.version -or
        $CandidateIdentity.setup_sha256 -cne $CandidateSetupHash) {
        throw 'The current candidate setup does not match the prior build AppId, release version, or package checksum.'
    }

    Invoke-FixtureInstaller $CandidateSetup $InstallArguments 'candidate-upgrade.log'
    $CandidateRegistration = Get-ItemProperty -LiteralPath $UninstallKey -ErrorAction Stop
    if ([IO.Path]::GetFullPath($CandidateRegistration.InstallLocation).TrimEnd('\') -ine $Target.TrimEnd('\') -or
        $CandidateRegistration.DisplayVersion -cne $Metadata.version) {
        throw 'The candidate upgrade changed its installation folder or registered the wrong version.'
    }
    $CandidateExecutableHash = (Get-FileHash -Algorithm SHA256 -LiteralPath $CandidateExecutable).Hash.ToLowerInvariant()
    if ($CandidateExecutableHash -cne $CandidateIdentity.native_executable_sha256.ToLowerInvariant()) {
        throw 'The upgraded executable does not match the current candidate payload identity.'
    }
    if ((Get-FileHash -Algorithm SHA256 -LiteralPath $DataFixture).Hash -cne $DataHash) {
        throw 'The candidate upgrade modified the user-data fixture containing prompt variables.'
    }

    $StableLaunchProcess = Start-Process -FilePath $CandidateExecutable -WorkingDirectory $Target -WindowStyle Hidden -PassThru
    Start-Sleep -Seconds 4
    if ($StableLaunchProcess.HasExited) {
        throw "The upgraded candidate exited with code $($StableLaunchProcess.ExitCode)."
    }
    if (!$StableLaunchProcess.CloseMainWindow() -or !$StableLaunchProcess.WaitForExit(15000)) {
        throw 'The upgraded application did not close normally.'
    }
    $StableLaunchProcess = $null
    $FirstShutdownMs = Wait-FixtureShutdown $Target

    $env:CLEANTEXT_SKIP_NATIVE_CLIPBOARD = '1'
    $Evidence = Join-Path $TestRoot 'installed-proof'
    if ((Get-FileHash -Algorithm SHA256 -LiteralPath (Join-Path $Target 'cleantext-engine-runtime\cleantext_studio\_native\cts_structure.dll')).Hash -cne
        (Get-FileHash -Algorithm SHA256 -LiteralPath (Join-Path $Workspace 'src\cleantext_studio\_native\cts_structure.dll')).Hash) {
        throw 'The installed Rust library differs from the source build.'
    }
    & node (Join-Path $PSScriptRoot 'verify-product-native-non-ai.mjs') $CandidateExecutable $env:CLEANTEXT_DATA_HOME $Evidence
    if ($LASTEXITCODE) { throw 'The upgraded installation failed the native document workflow.' }
    $Smoke = Get-Content -Raw -LiteralPath (Join-Path $Evidence 'native-non-ai-acceptance.json') | ConvertFrom-Json
    if ($Smoke.status -cne 'PASS' -or $Smoke.executableSha256 -cne $CandidateExecutableHash) {
        throw 'Installed workflow evidence did not match the upgraded application.'
    }

    $Uninstallers = @(Get-ChildItem -LiteralPath $Target -Filter 'unins*.exe' -File -ErrorAction SilentlyContinue |
        Sort-Object LastWriteTime -Descending)
    if ($Uninstallers.Count -eq 0) { throw 'The upgraded fixture has no uninstaller.' }
    $ShutdownWaitMs = Wait-FixtureShutdown $Target
    Invoke-FixtureInstaller $Uninstallers[0].FullName '/VERYSILENT /SUPPRESSMSGBOXES /NORESTART' 'candidate-uninstall.log'
    if (Test-Path -LiteralPath $UninstallKey) { throw 'The diagnostic registration survived candidate uninstallation.' }
    if (Test-Path -LiteralPath $CandidateExecutable) { throw 'The upgraded executable survived uninstallation.' }
    if ((Test-Path -LiteralPath (Join-Path $Target 'cleantext-engine.exe')) -or
        (Get-ChildItem -LiteralPath (Join-Path $Target 'cleantext-engine-runtime') -File -Recurse -ErrorAction SilentlyContinue)) {
        throw 'Uninstaller left part of the installed document engine behind.'
    }
    if ((Get-FileHash -Algorithm SHA256 -LiteralPath $DataFixture).Hash -cne $DataHash) {
        throw 'Uninstallation modified or removed the user-data fixture.'
    }

    [ordered]@{
        prior_version = $PriorIdentity.build_label
        candidate_version = $Metadata.version
        diagnostic_app_id = $PriorAppId
        prior_setup_sha256 = $PriorInstallerHash
        candidate_setup_sha256 = $CandidateSetupHash
        prior_executable_sha256 = $PriorExecutableHash
        candidate_executable_sha256 = $CandidateExecutableHash
        same_app_id_in_place_upgrade = $true
        candidate_launch_survived = $true
        installed_native_workflow = $Smoke.status
        installed_structure_library_matches = $true
        first_shutdown_wait_ms = $FirstShutdownMs
        shutdown_wait_ms = $ShutdownWaitMs
        installed_runtime_removed = $true
        prompt_variable_fixture_retained_after_upgrade_and_uninstall = $true
        real_data_migration_verified = $false
    } | ConvertTo-Json | Set-Content -Encoding utf8 -LiteralPath (Join-Path $TestRoot 'diagnostic-upgrade-result.json')
} finally {
    if ($null -ne $StableLaunchProcess -and !$StableLaunchProcess.HasExited) {
        Stop-Process -Id $StableLaunchProcess.Id -Force -ErrorAction SilentlyContinue
    }
    if (Test-Path -LiteralPath $UninstallKey) {
        $Registration = Get-ItemProperty -LiteralPath $UninstallKey -ErrorAction Stop
        if ([string]::IsNullOrWhiteSpace($Registration.InstallLocation) -or
            !(Test-PathWithinRoot $Registration.InstallLocation $TestRoot)) {
            throw 'Refusing cleanup because the random diagnostic AppId points outside the upgrade fixture.'
        }
        $CleanupUninstaller = Join-Path $Registration.InstallLocation 'unins000.exe'
        if (!(Test-Path -LiteralPath $CleanupUninstaller -PathType Leaf)) {
            $CleanupUninstaller = Get-ChildItem -LiteralPath $Registration.InstallLocation -Filter 'unins*.exe' -File |
                Sort-Object LastWriteTime -Descending | Select-Object -First 1 -ExpandProperty FullName
        }
        if ($CleanupUninstaller) { Invoke-FixtureInstaller $CleanupUninstaller '/VERYSILENT /SUPPRESSMSGBOXES /NORESTART' 'failure-cleanup.log' }
        if (Test-Path -LiteralPath $UninstallKey) { Remove-Item -LiteralPath $UninstallKey -Recurse -Force }
    }
    if (Test-Path -LiteralPath $Target) { Remove-FixtureTree $Target $TestRoot 'upgrade installation directory' }
    foreach ($Name in $EnvironmentNames) {
        [Environment]::SetEnvironmentVariable($Name, $OriginalEnvironment[$Name], 'Process')
    }
}

Remove-FixtureTree $Profile $TestRoot 'isolated upgrade profile'
Get-Content -LiteralPath (Join-Path $TestRoot 'diagnostic-upgrade-result.json')
