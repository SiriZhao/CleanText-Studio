param(
    [Parameter(Mandatory)][string]$Installer,
    [string]$EvidencePath
)

$ErrorActionPreference = 'Stop'
$Workspace = (Resolve-Path -LiteralPath (Join-Path $PSScriptRoot '..\..')).Path
$AllowedRoot = [IO.Path]::GetFullPath((Join-Path $Workspace '.tmp\installer-fixtures'))
$FormalAppGuid = [Guid]::Parse('A8A01C8C-7B35-4F18-9C14-72CAEE75A811')
$ExpectedAppId = '{' + $FormalAppGuid.ToString('D').ToUpperInvariant() + '}'
$UninstallSubkey = 'Software\Microsoft\Windows\CurrentVersion\Uninstall\' + $ExpectedAppId + '_is1'
$InstallerPath = (Resolve-Path -LiteralPath $Installer -ErrorAction Stop).ProviderPath
$PackageDirectory = Split-Path -Parent $InstallerPath
$IdentityPath = Join-Path $PackageDirectory 'BUILD-IDENTITY.json'
$Identity = Get-Content -Raw -LiteralPath $IdentityPath | ConvertFrom-Json
$Package = Get-Content -Raw -LiteralPath (Join-Path $Workspace 'web\package.json') | ConvertFrom-Json

if ($Identity.diagnostic -ne $false -or $Identity.app_id -cne $ExpectedAppId) {
    throw 'The release installer must use the official AppId and production build identity.'
}
if ($Identity.build_label -cne $Package.version) {
    throw 'The release installer identity does not match the Web package version.'
}
if ($Identity.setup_file -cne (Split-Path -Leaf $InstallerPath)) {
    throw 'The release installer filename does not match its build identity.'
}
if ($Identity.setup_sha256 -cne (Get-FileHash -Algorithm SHA256 -LiteralPath $InstallerPath).Hash.ToLowerInvariant()) {
    throw 'The release installer checksum does not match its build identity.'
}
if ($Identity.native_executable_sha256 -notmatch '^[0-9a-f]{64}$' -or $Identity.native_executable_size_bytes -le 0) {
    throw 'The release installer identity does not contain a valid native executable hash and size.'
}

if (!(Test-Path -LiteralPath $AllowedRoot -PathType Container)) {
    New-Item -ItemType Directory -Path $AllowedRoot -Force | Out-Null
}
$AllowedRootItem = Get-Item -LiteralPath $AllowedRoot -Force
if (($AllowedRootItem.Attributes -band [IO.FileAttributes]::ReparsePoint) -ne 0) {
    throw 'The installer fixture root cannot be a junction or symbolic link.'
}
$CaseRoot = [IO.Path]::GetFullPath((Join-Path $AllowedRoot ('release-' + [Guid]::NewGuid().ToString('N'))))
$CasePrefix = $AllowedRoot.TrimEnd([char[]]@('\', '/')) + [IO.Path]::DirectorySeparatorChar
if (!$CaseRoot.StartsWith($CasePrefix, [StringComparison]::OrdinalIgnoreCase)) {
    throw 'The release installer fixture escaped the allowed fixture root.'
}
New-Item -ItemType Directory -Path $CaseRoot | Out-Null

function Assert-NoReparsePointsInPath([string]$Path) {
    $FullPath = [IO.Path]::GetFullPath($Path)
    $CurrentPath = [IO.Path]::GetPathRoot($FullPath)
    foreach ($Segment in ($FullPath.Substring($CurrentPath.Length) -split '[\\/]')) {
        if ([string]::IsNullOrWhiteSpace($Segment)) { continue }
        $CurrentPath = Join-Path $CurrentPath $Segment
        if (!(Test-Path -LiteralPath $CurrentPath)) { break }
        $Item = Get-Item -LiteralPath $CurrentPath -Force -ErrorAction Stop
        if (($Item.Attributes -band [IO.FileAttributes]::ReparsePoint) -ne 0) {
            throw "Refusing to use a fixture path containing a junction or symbolic link: '$CurrentPath'."
        }
    }
}

function Assert-NoReparsePointsInTree([string]$Path) {
    Assert-NoReparsePointsInPath $Path
    foreach ($Item in (Get-ChildItem -LiteralPath $Path -Force -Recurse -ErrorAction Stop)) {
        if (($Item.Attributes -band [IO.FileAttributes]::ReparsePoint) -ne 0) {
            throw "Refusing cleanup because the release fixture contains a junction or symbolic link: '$($Item.FullName)'."
        }
    }
}

function Test-PathWithinRoot([string]$Path, [string]$Root) {
    $FullPath = [IO.Path]::GetFullPath($Path).TrimEnd([char[]]@('\', '/'))
    $FullRoot = [IO.Path]::GetFullPath($Root).TrimEnd([char[]]@('\', '/'))
    return $FullPath.StartsWith($FullRoot + [IO.Path]::DirectorySeparatorChar, [StringComparison]::OrdinalIgnoreCase)
}

$Target = Join-Path $CaseRoot 'release install path with spaces'
$Profile = Join-Path $CaseRoot 'profile'
$DataHome = Join-Path $Profile 'LocalAppData\CleanText Studio'
$ConfigHome = Join-Path $Profile 'RoamingAppData\CleanText Studio'
$WebViewProfile = Join-Path $Profile 'WebView2'
$SmokeOutput = Join-Path $CaseRoot 'native-smoke'
$Uninstaller = Join-Path $Target 'unins000.exe'
$Application = Join-Path $Target 'cleantext-studio.exe'
$ProfileMarker = Join-Path $DataHome 'release-install-fixture.json'
$ProfileMarkerText = '{"source":"isolated installer release acceptance","preserve":true}'
$EnvironmentNames = @('APPDATA', 'LOCALAPPDATA', 'TEMP', 'TMP', 'WEBVIEW2_USER_DATA_FOLDER', 'CLEANTEXT_DATA_HOME', 'CLEANTEXT_CONFIG_HOME', 'CLEANTEXT_SKIP_NATIVE_CLIPBOARD')
$OriginalEnvironment = @{}
foreach ($Name in $EnvironmentNames) {
    $OriginalEnvironment[$Name] = [Environment]::GetEnvironmentVariable($Name, 'Process')
}

$Report = [ordered]@{
    status = 'NOT_RUN'
    version = $Identity.build_label
    installer = $Identity.setup_file
    installer_sha256 = $Identity.setup_sha256
    app_id = $ExpectedAppId
    directory_with_spaces = 'NOT_RUN'
    installed_application_launch = 'NOT_RUN'
    native_product_smoke = 'NOT_RUN'
    reinstall = 'NOT_RUN'
    uninstall = 'NOT_RUN'
    isolated_user_data_preserved = 'NOT_RUN'
    clipboard = 'NOT_RUN_DESKTOP_CLIPBOARD_UNAVAILABLE_IN_INSTALLER_SMOKE'
}

try {
    foreach ($Hive in 'HKCU:', 'HKLM:') {
        $Registration = Join-Path $Hive $UninstallSubkey
        if (Test-Path -LiteralPath $Registration) {
            throw "Refusing to run release-installer acceptance because the official AppId is already registered in $Hive."
        }
    }

    foreach ($Directory in @($Target, $DataHome, $ConfigHome, $WebViewProfile, (Join-Path $Profile 'Temp'), (Join-Path $Profile 'RoamingAppData\Microsoft\Windows\Start Menu\Programs'))) {
        if (!(Test-PathWithinRoot $Directory $CaseRoot)) {
            throw "A generated installer fixture path escaped its case root: '$Directory'."
        }
        Assert-NoReparsePointsInPath $Directory
        New-Item -ItemType Directory -Path $Directory -Force | Out-Null
    }
    [IO.File]::WriteAllText($ProfileMarker, $ProfileMarkerText, [Text.UTF8Encoding]::new($false))
    $ProfileMarkerHash = (Get-FileHash -Algorithm SHA256 -LiteralPath $ProfileMarker).Hash

    $env:APPDATA = Join-Path $Profile 'RoamingAppData'
    $env:LOCALAPPDATA = Join-Path $Profile 'LocalAppData'
    $env:TEMP = Join-Path $Profile 'Temp'
    $env:TMP = $env:TEMP
    $env:WEBVIEW2_USER_DATA_FOLDER = $WebViewProfile
    $env:CLEANTEXT_DATA_HOME = $DataHome
    $env:CLEANTEXT_CONFIG_HOME = $ConfigHome
    $env:CLEANTEXT_SKIP_NATIVE_CLIPBOARD = '1'

    $InstallLog = Join-Path $CaseRoot 'release-install.log'
    $InstallArguments = '/VERYSILENT /SUPPRESSMSGBOXES /NORESTART /CURRENTUSER /DIR="' + $Target + '" /LOG="' + $InstallLog + '"'
    $Process = Start-Process -FilePath $InstallerPath -ArgumentList $InstallArguments -WindowStyle Hidden -Wait -PassThru
    if ($Process.ExitCode -ne 0) { throw "The release installer returned $($Process.ExitCode). See its fixture log." }
    $Report.directory_with_spaces = 'PASS'

    $CurrentUserRegistration = 'HKCU:\' + $UninstallSubkey
    $MachineRegistration = 'HKLM:\' + $UninstallSubkey
    if (!(Test-Path -LiteralPath $CurrentUserRegistration) -or (Test-Path -LiteralPath $MachineRegistration)) {
        throw 'The release installer did not create exactly one per-user uninstall registration.'
    }
    $RegistrationInfo = Get-ItemProperty -LiteralPath $CurrentUserRegistration
    if ([IO.Path]::GetFullPath($RegistrationInfo.InstallLocation).TrimEnd('\') -ine $Target.TrimEnd('\')) {
        throw 'The release installer registered a path different from the selected directory.'
    }
    if ($RegistrationInfo.DisplayVersion -cne $Identity.build_label) {
        throw 'The release installer registry version does not match the build identity.'
    }
    if (!(Test-Path -LiteralPath $Application -PathType Leaf) -or !(Test-Path -LiteralPath $Uninstaller -PathType Leaf)) {
        throw 'The installed package is missing its application executable or uninstaller.'
    }
    if ((Get-FileHash -Algorithm SHA256 -LiteralPath $Application).Hash.ToLowerInvariant() -cne $Identity.native_executable_sha256) {
        throw 'The installed application executable does not match the build identity.'
    }

    $NativeSmokeScript = Join-Path $PSScriptRoot 'verify-product-native-non-ai.mjs'
    $Node = (Get-Command node -ErrorAction Stop).Source
    & $Node $NativeSmokeScript $Application $DataHome $SmokeOutput
    if ($LASTEXITCODE -ne 0) { throw "Installed-product native smoke exited with $LASTEXITCODE." }
    $SmokeReportPath = Join-Path $SmokeOutput 'native-non-ai-acceptance.json'
    $SmokeReport = Get-Content -Raw -LiteralPath $SmokeReportPath | ConvertFrom-Json
    if ($SmokeReport.status -cne 'PASS' -or $SmokeReport.executableSha256 -cne $Identity.native_executable_sha256) {
        throw 'The installed-product smoke report does not match the release installer executable.'
    }
    $Report.installed_application_launch = 'PASS'
    $Report.native_product_smoke = 'PASS'
    $Report.installed_executable_sha256 = $SmokeReport.executableSha256
    $Report.native_smoke_startup_ms = $SmokeReport.startupMs

    $ReinstallLog = Join-Path $CaseRoot 'release-reinstall.log'
    $Process = Start-Process -FilePath $InstallerPath `
        -ArgumentList ($InstallArguments.Replace($InstallLog, $ReinstallLog)) `
        -WindowStyle Hidden -Wait -PassThru
    if ($Process.ExitCode -ne 0 -or !(Test-Path -LiteralPath $Application -PathType Leaf)) {
        throw 'Reinstalling the release package did not preserve its installed application.'
    }
    if ((Get-FileHash -Algorithm SHA256 -LiteralPath $ProfileMarker).Hash -cne $ProfileMarkerHash) {
        throw 'Reinstalling the release package changed isolated user data.'
    }
    $Report.reinstall = 'PASS'

    $UninstallLog = Join-Path $CaseRoot 'release-uninstall.log'
    $Process = Start-Process -FilePath $Uninstaller `
        -ArgumentList ('/VERYSILENT /SUPPRESSMSGBOXES /NORESTART /LOG="' + $UninstallLog + '"') `
        -WindowStyle Hidden -Wait -PassThru
    if ($Process.ExitCode -ne 0 -or (Test-Path -LiteralPath $Application) -or (Test-Path -LiteralPath $CurrentUserRegistration)) {
        throw 'Uninstall did not remove the application and its exact per-user registration.'
    }
    if ((Get-FileHash -Algorithm SHA256 -LiteralPath $ProfileMarker).Hash -cne $ProfileMarkerHash) {
        throw 'Uninstall changed isolated user data outside the installation directory.'
    }
    $Report.uninstall = 'PASS'
    $Report.isolated_user_data_preserved = 'PASS'
    $Report.status = 'PASS'
} catch {
    $Report.status = 'FAIL'
    $Report.failure = $_.Exception.Message
    throw
} finally {
    foreach ($Hive in 'HKCU:', 'HKLM:') {
        $RegistrationPath = Join-Path $Hive $UninstallSubkey
        if (Test-Path -LiteralPath $RegistrationPath) {
            $RegistrationInfo = Get-ItemProperty -LiteralPath $RegistrationPath
            $RegisteredPath = $RegistrationInfo.InstallLocation
            if ([string]::IsNullOrWhiteSpace($RegisteredPath) -or !(Test-PathWithinRoot $RegisteredPath $CaseRoot)) {
                throw "Refusing cleanup because the official AppId now points outside this fixture in $Hive."
            }
            $CleanupUninstaller = Join-Path $RegisteredPath 'unins000.exe'
            if (Test-Path -LiteralPath $CleanupUninstaller -PathType Leaf) {
                Start-Process -FilePath $CleanupUninstaller `
                    -ArgumentList '/VERYSILENT /SUPPRESSMSGBOXES /NORESTART' `
                    -WindowStyle Hidden -Wait -PassThru | Out-Null
            }
            if (Test-Path -LiteralPath $RegistrationPath) {
                Remove-Item -LiteralPath $RegistrationPath -Recurse -Force
            }
        }
    }
    foreach ($Name in $EnvironmentNames) {
        [Environment]::SetEnvironmentVariable($Name, $OriginalEnvironment[$Name], 'Process')
    }
    if ($EvidencePath) {
        $EvidenceDirectory = Split-Path -Parent $EvidencePath
        if (!(Test-Path -LiteralPath $EvidenceDirectory -PathType Container)) {
            New-Item -ItemType Directory -Path $EvidenceDirectory -Force | Out-Null
        }
        $Report | ConvertTo-Json -Depth 8 | Set-Content -Encoding utf8 -LiteralPath $EvidencePath
    }
    if (Test-Path -LiteralPath $CaseRoot) {
        Assert-NoReparsePointsInTree $CaseRoot
        Remove-Item -LiteralPath $CaseRoot -Recurse -Force
    }
}

if ($Report.status -cne 'PASS') { throw 'Release installer acceptance did not reach PASS.' }
Write-Output ($Report | ConvertTo-Json -Depth 8)
