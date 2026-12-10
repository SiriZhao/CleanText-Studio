param(
    [string]$Compiler,
    [string]$StablePayload,
    [string]$PriorDiagnosticInstaller,
    [string]$ReleaseInstaller,
    [string]$ReleaseEvidencePath
)

$ErrorActionPreference = 'Stop'
if ($StablePayload -and $PriorDiagnosticInstaller) {
    throw 'Choose either StablePayload or PriorDiagnosticInstaller for the optional upgrade check.'
}
if ($ReleaseEvidencePath -and !$ReleaseInstaller) {
    throw 'ReleaseEvidencePath requires ReleaseInstaller.'
}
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

if (!(Test-Path -LiteralPath $AllowedFixtureRoot -PathType Container)) {
    New-Item -ItemType Directory -Path $AllowedFixtureRoot -Force | Out-Null
}
Assert-NoReparsePointsInPath $AllowedFixtureRoot

$CaseRoot = $null
do {
    $CaseId = [Guid]::NewGuid().ToString('N').Substring(0, 4).ToUpperInvariant()
    $CaseRoot = [IO.Path]::GetFullPath((Join-Path $AllowedFixtureRoot ('i-' + $CaseId)))
} while (Test-Path -LiteralPath $CaseRoot)
if (!(Test-PathWithinRoot $CaseRoot $AllowedFixtureRoot)) {
    throw 'The generated lifecycle fixture escaped the allowed fixture root.'
}
New-Item -ItemType Directory -Path $CaseRoot | Out-Null
Assert-NoReparsePointsInPath $CaseRoot

$DiagnosticAppGuid = [Guid]::NewGuid()
$BuildScript = Join-Path $PSScriptRoot 'build-installer.ps1'
$InstallerScript = Join-Path $PSScriptRoot 'verify-installer.ps1'
$RelocationScript = Join-Path $PSScriptRoot 'verify-installer-relocation-safety.ps1'
$StableUpgradeScript = Join-Path $PSScriptRoot 'verify-stable-upgrade.ps1'
$DiagnosticUpgradeScript = Join-Path $PSScriptRoot 'verify-diagnostic-upgrade.ps1'

& $BuildScript -Compiler $Compiler -OutputDirectory $CaseRoot -TestAppGuid $DiagnosticAppGuid.ToString('D')
$Metadata = Get-Content -Raw -LiteralPath (Join-Path $PSScriptRoot '..\package.json') | ConvertFrom-Json
$Installer = Join-Path $CaseRoot ('CleanText-Studio-v' + $Metadata.version + '-DIAGNOSTIC-Windows-x64-Setup.exe')
$IdentityPath = Join-Path $CaseRoot 'DIAGNOSTIC-BUILD-IDENTITY.json'
if (!(Test-Path -LiteralPath $Installer -PathType Leaf) -or !(Test-Path -LiteralPath $IdentityPath -PathType Leaf)) {
    throw 'The isolated diagnostic installer or its build identity is missing.'
}
$Identity = Get-Content -Raw -LiteralPath $IdentityPath | ConvertFrom-Json
$ExpectedAppId = '{' + $DiagnosticAppGuid.ToString('D').ToUpperInvariant() + '}'
if ($Identity.diagnostic -ne $true -or $Identity.app_id -cne $ExpectedAppId -or
    $Identity.setup_sha256 -cne (Get-FileHash -Algorithm SHA256 -LiteralPath $Installer).Hash.ToLowerInvariant()) {
    throw 'The diagnostic installer identity or checksum does not match this lifecycle run.'
}

& $InstallerScript `
    -Installer $Installer `
    -FixtureRoot $CaseRoot `
    -InstallDirectory 'user path with spaces' `
    -AppGuid $DiagnosticAppGuid

& $InstallerScript `
    -Installer $Installer `
    -FixtureRoot $CaseRoot `
    -UseDefaultDirectory `
    -AppGuid $DiagnosticAppGuid

$RelocationAcceptance = & $RelocationScript `
    -Installer $Installer `
    -FixtureRoot $CaseRoot `
    -AppGuid $DiagnosticAppGuid | ConvertFrom-Json
if ($RelocationAcceptance.registration_unchanged_after_refusal -ne $true -or
    $RelocationAcceptance.recovery_registration_points_to_new_install -ne $true -or
    $RelocationAcceptance.previous_fixture_data_preserved -ne $true -or
    $RelocationAcceptance.recovery_install_created -ne $true) {
    throw 'The protected-path refusal and explicit recovery checks did not both pass.'
}

if ($StablePayload) {
    & $StableUpgradeScript `
        -Compiler $Compiler `
        -StablePayload $StablePayload `
        -FixtureRoot (Join-Path $CaseRoot 'stable-upgrade')
}

if ($PriorDiagnosticInstaller) {
    $UpgradeCaseRoot = $null
    do {
        $UpgradeCaseId = [Guid]::NewGuid().ToString('N').Substring(0, 4).ToUpperInvariant()
        $UpgradeCaseRoot = [IO.Path]::GetFullPath((Join-Path $AllowedFixtureRoot ('u-' + $UpgradeCaseId)))
    } while (Test-Path -LiteralPath $UpgradeCaseRoot)
    if (!(Test-PathWithinRoot $UpgradeCaseRoot $AllowedFixtureRoot)) {
        throw 'The generated upgrade fixture escaped the allowed fixture root.'
    }
    New-Item -ItemType Directory -Path $UpgradeCaseRoot | Out-Null
    & $DiagnosticUpgradeScript `
        -Compiler $Compiler `
        -PriorInstaller $PriorDiagnosticInstaller `
        -FixtureRoot $UpgradeCaseRoot
}

$ReleaseAcceptance = $null
if ($ReleaseInstaller) {
    $ReleaseVerifier = Join-Path $PSScriptRoot 'verify-release-installer.ps1'
    $ReleaseVerifierArguments = @{ Installer = $ReleaseInstaller }
    if ($ReleaseEvidencePath) {
        $ReleaseVerifierArguments.EvidencePath = $ReleaseEvidencePath
    }
    $ReleaseAcceptance = & $ReleaseVerifier @ReleaseVerifierArguments | ConvertFrom-Json
    if ($ReleaseAcceptance.status -cne 'PASS') {
        throw 'The actual release installer did not pass install, launch, native smoke, reinstall, and uninstall verification.'
    }
}

[ordered]@{
    build_label = $Identity.build_label
    diagnostic_app_id = $ExpectedAppId
    installer_sha256 = $Identity.setup_sha256
    custom_directory_lifecycle = 'passed'
    default_user_directory_lifecycle = 'passed'
    stale_protected_path_refusal = 'passed'
    protected_path_recovery = 'passed'
    upgrade_check = $(if ($StablePayload) { 'stable_payload_upgrade_passed' } elseif ($PriorDiagnosticInstaller) { 'diagnostic_rc_upgrade_passed' } else { 'not_run_no_prior_payload_supplied' })
    release_installer = $(if ($ReleaseInstaller) { 'installed_package_and_native_smoke_passed' } else { 'not_run_no_release_installer_supplied' })
    release_installer_sha256 = $(if ($ReleaseAcceptance) { $ReleaseAcceptance.installer_sha256 } else { $null })
} | ConvertTo-Json
