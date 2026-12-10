param(
    [Parameter(Mandatory)][string]$Installer,
    [Parameter(Mandatory)][string]$FixtureRoot,
    [Parameter(Mandatory)][Guid]$AppGuid
)

$ErrorActionPreference = 'Stop'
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
        throw "Resolved $Description path escapes the disposable fixture root: '$FullPath'."
    }
    return $FullPath
}

function Get-RegistrationLocation([string]$Path) {
    if (!(Test-Path -LiteralPath $Path)) { return $null }
    $Registration = Get-ItemProperty -LiteralPath $Path -ErrorAction Stop
    return [string]$Registration.InstallLocation
}

function Get-ComparableRegistrationPath([string]$Value) {
    if ([string]::IsNullOrWhiteSpace($Value)) { return '' }
    return [IO.Path]::GetFullPath($Value.Trim('"')).TrimEnd('\')
}

function Get-RegistrationUninstallerPath([string]$Value) {
    if ([string]::IsNullOrWhiteSpace($Value)) { return '' }
    $Trimmed = $Value.Trim()
    if ($Trimmed.StartsWith('"')) {
        $Closing = $Trimmed.IndexOf('"', 1)
        if ($Closing -gt 1) {
            return [IO.Path]::GetFullPath($Trimmed.Substring(1, $Closing - 1)).TrimEnd('\')
        }
    }
    $FirstToken = ($Trimmed -split '\s+')[0]
    return [IO.Path]::GetFullPath($FirstToken.Trim('"')).TrimEnd('\')
}

function Remove-FixtureRegistration([string]$Path, [string]$Root) {
    if (!(Test-Path -LiteralPath $Path)) { return }
    $Location = Get-RegistrationLocation $Path
    if ([string]::IsNullOrWhiteSpace($Location) -or !(Test-PathWithinRoot $Location $Root)) {
        throw "Refusing to remove a diagnostic registration that points outside this fixture: '$Location'."
    }
    Remove-Item -LiteralPath $Path -Recurse -Force
}

function Remove-FixtureTree([string]$Path, [string]$Root, [string]$Description) {
    if (!(Test-PathWithinRoot $Path $Root)) {
        throw "$Description escapes the disposable fixture root: '$Path'."
    }
    Assert-NoReparsePointsInPath $Path
    if (!(Test-Path -LiteralPath $Path)) { return }
    foreach ($Item in (Get-ChildItem -LiteralPath $Path -Force -Recurse -ErrorAction Stop)) {
        if (($Item.Attributes -band [IO.FileAttributes]::ReparsePoint) -ne 0) {
            throw "Refusing cleanup because $Description contains a junction or symbolic link: '$($Item.FullName)'."
        }
    }
    Remove-Item -LiteralPath $Path -Recurse -Force
    if (Test-Path -LiteralPath $Path) { throw "Could not remove disposable $Description '$Path'." }
}

function Invoke-FixtureUninstaller([string]$Path, [string]$Root) {
    $Uninstaller = Resolve-ContainedPath $Path $Root 'fixture uninstaller'
    if (!(Test-Path -LiteralPath $Uninstaller -PathType Leaf)) { return }
    $LogPath = Resolve-ContainedPath (Join-Path $Root 'unexpected-install-cleanup.log') $Root 'fixture cleanup log'
    $Process = Start-Process -FilePath $Uninstaller `
        -ArgumentList ('/VERYSILENT /SUPPRESSMSGBOXES /NORESTART /LOG="' + $LogPath + '"') `
        -WindowStyle Hidden -Wait -PassThru
    if ($Process.ExitCode -ne 0) {
        throw "The unexpected diagnostic installation could not be uninstalled. Exit code $($Process.ExitCode)."
    }
}

$TestRoot = [IO.Path]::GetFullPath($FixtureRoot)
if (!(Test-PathWithinRoot $TestRoot $AllowedFixtureRoot)) {
    throw "FixtureRoot must be a case-specific directory beneath '$AllowedFixtureRoot'."
}
Assert-NoReparsePointsInPath $AllowedFixtureRoot
$TestRoot = Resolve-ContainedPath $TestRoot $AllowedFixtureRoot 'fixture root'
if (!(Test-Path -LiteralPath $TestRoot -PathType Container)) {
    throw 'FixtureRoot must already exist and contain a diagnostic package.'
}

$FormalAppGuid = [Guid]::Parse('A8A01C8C-7B35-4F18-9C14-72CAEE75A811')
if ($AppGuid -eq [Guid]::Empty -or $AppGuid -eq $FormalAppGuid) {
    throw 'Relocation safety verification requires a random diagnostic AppId.'
}
$ExpectedAppId = '{' + $AppGuid.ToString('D').ToUpperInvariant() + '}'
$Installer = Resolve-ContainedPath $Installer $TestRoot 'diagnostic installer'
$IdentityPath = Resolve-ContainedPath (Join-Path (Split-Path -Parent $Installer) 'DIAGNOSTIC-BUILD-IDENTITY.json') $TestRoot 'diagnostic identity'
if (!(Test-Path -LiteralPath $IdentityPath -PathType Leaf)) { throw 'Diagnostic identity metadata is missing.' }
$Identity = Get-Content -Raw -LiteralPath $IdentityPath | ConvertFrom-Json
if ($Identity.diagnostic -ne $true -or $Identity.app_id -cne $ExpectedAppId) {
    throw 'The installer identity does not match the isolated diagnostic AppId.'
}
if ($Identity.setup_sha256 -cne (Get-FileHash -Algorithm SHA256 -LiteralPath $Installer).Hash.ToLowerInvariant()) {
    throw 'The diagnostic installer checksum does not match its identity metadata.'
}

$UninstallRelativeKey = 'Software\Microsoft\Windows\CurrentVersion\Uninstall\' + $ExpectedAppId + '_is1'
$CurrentUserRegistration = 'HKCU:\' + $UninstallRelativeKey
$MachineRegistration = 'HKLM:\' + $UninstallRelativeKey
if ((Test-Path -LiteralPath $CurrentUserRegistration) -or (Test-Path -LiteralPath $MachineRegistration)) {
    throw "The isolated diagnostic AppId is already registered. Choose a fresh package AppId."
}

$ProtectedDirectory = Resolve-ContainedPath (Join-Path $TestRoot 'stale-protected-install') $TestRoot 'stale prior install'
$MarkerPath = Join-Path $ProtectedDirectory 'fixture-data-preservation.txt'
$LocalAppData = Resolve-ContainedPath (Join-Path $TestRoot 'installer-localappdata') $TestRoot 'installer local app data'
$AppData = Resolve-ContainedPath (Join-Path $TestRoot 'installer-appdata') $TestRoot 'installer roaming app data'
$Temporary = Resolve-ContainedPath (Join-Path $TestRoot 'installer-temp') $TestRoot 'installer temporary directory'
$DefaultTarget = Join-Path $LocalAppData 'Programs\CleanText Studio'
$RecoveryTarget = Resolve-ContainedPath (Join-Path $TestRoot 'recovered custom location with spaces') $TestRoot 'protected-path recovery target'
$LogPath = Resolve-ContainedPath (Join-Path $TestRoot 'stale-location-install.log') $TestRoot 'installer log'
$RecoveryLogPath = Resolve-ContainedPath (Join-Path $TestRoot 'protected-path-recovery.log') $TestRoot 'recovery installer log'
foreach ($Path in @($ProtectedDirectory, $LocalAppData, $AppData, $Temporary, $DefaultTarget, $RecoveryTarget)) {
    if (Test-Path -LiteralPath $Path) { throw "Fixture path already exists. Use a fresh case directory: '$Path'." }
}

$EnvironmentNames = @('APPDATA', 'LOCALAPPDATA', 'TEMP', 'TMP')
$OriginalEnvironment = @{}
foreach ($Name in $EnvironmentNames) {
    $OriginalEnvironment[$Name] = [Environment]::GetEnvironmentVariable($Name, 'Process')
}
$OriginalAcl = $null
$AclChanged = $false
$RegistrationCreated = $false

try {
    New-Item -ItemType Directory -Path $ProtectedDirectory -Force | Out-Null
    New-Item -ItemType Directory -Path $LocalAppData,$AppData,$Temporary -Force | Out-Null
    $MarkerContents = 'Disposable stale-install fixture. It must remain unchanged.'
    [IO.File]::WriteAllText($MarkerPath, $MarkerContents, [Text.UTF8Encoding]::new($false))
    $MarkerHash = (Get-FileHash -Algorithm SHA256 -LiteralPath $MarkerPath).Hash

    $env:LOCALAPPDATA = $LocalAppData
    $env:APPDATA = $AppData
    $env:TEMP = $Temporary
    $env:TMP = $Temporary

    New-Item -Path $CurrentUserRegistration -Force | Out-Null
    New-ItemProperty -LiteralPath $CurrentUserRegistration -Name InstallLocation -Value $ProtectedDirectory -PropertyType String -Force | Out-Null
    New-ItemProperty -LiteralPath $CurrentUserRegistration -Name DisplayName -Value 'CleanText Studio isolated stale-path fixture' -PropertyType String -Force | Out-Null
    New-ItemProperty -LiteralPath $CurrentUserRegistration -Name DisplayVersion -Value '2.5.5-fixture' -PropertyType String -Force | Out-Null
    New-ItemProperty -LiteralPath $CurrentUserRegistration -Name UninstallString -Value (Join-Path $ProtectedDirectory 'unins000.exe') -PropertyType String -Force | Out-Null
    $RegistrationCreated = $true

    $OriginalAcl = Get-Acl -LiteralPath $ProtectedDirectory
    $ProtectedAcl = Get-Acl -LiteralPath $ProtectedDirectory
    $CurrentSid = [Security.Principal.WindowsIdentity]::GetCurrent().User
    $DenyCreateFiles = [Security.AccessControl.FileSystemAccessRule]::new(
        $CurrentSid,
        [Security.AccessControl.FileSystemRights]::CreateFiles,
        [Security.AccessControl.AccessControlType]::Deny
    )
    $ProtectedAcl.AddAccessRule($DenyCreateFiles)
    Set-Acl -LiteralPath $ProtectedDirectory -AclObject $ProtectedAcl
    $AclChanged = $true

    $WriteProbe = Join-Path $ProtectedDirectory 'write-permission-probe.tmp'
    $WriteWasDenied = $false
    try {
        [IO.File]::WriteAllText($WriteProbe, 'permission probe', [Text.UTF8Encoding]::new($false))
    } catch {
        $WriteWasDenied = $true
    }
    if (Test-Path -LiteralPath $WriteProbe) {
        Remove-Item -LiteralPath $WriteProbe -Force
    }
    if (!$WriteWasDenied) {
        throw 'The fixture ACL did not prevent file creation in the stale installation directory.'
    }

    $Arguments = '/VERYSILENT /SUPPRESSMSGBOXES /NORESTART /CURRENTUSER /LOG="' + $LogPath + '"'
    $Process = Start-Process -FilePath $Installer -ArgumentList $Arguments -WindowStyle Hidden -Wait -PassThru
    if ($Process.ExitCode -eq 0) {
        throw 'Setup unexpectedly succeeded while a stale installation record pointed to a protected directory.'
    }

    if (Test-Path -LiteralPath (Join-Path $DefaultTarget 'cleantext-studio.exe')) {
        throw 'Setup installed into the default path while the stale registration required a safe refusal.'
    }
    if ((Get-FileHash -Algorithm SHA256 -LiteralPath $MarkerPath).Hash -cne $MarkerHash) {
        throw 'The prior-install fixture data changed during the refused installation.'
    }
    if (Test-Path -LiteralPath (Join-Path $ProtectedDirectory 'unins000.exe')) {
        throw 'Setup created or replaced files in the protected prior-install directory.'
    }
    $Registration = Get-ItemProperty -LiteralPath $CurrentUserRegistration -ErrorAction Stop
    if ((Get-ComparableRegistrationPath $Registration.InstallLocation) -cne (Get-ComparableRegistrationPath $ProtectedDirectory) -or
        $Registration.DisplayVersion -cne '2.5.5-fixture' -or
        (Get-ComparableRegistrationPath $Registration.UninstallString) -cne (Get-ComparableRegistrationPath (Join-Path $ProtectedDirectory 'unins000.exe'))) {
        throw 'The old uninstall registration changed during the refused installation.'
    }
    if (Test-Path -LiteralPath $MachineRegistration) {
        throw 'The refused per-user install created an all-users registration.'
    }

    $RecoveryArguments = '/VERYSILENT /SUPPRESSMSGBOXES /NORESTART /CURRENTUSER /ACCEPTPROTECTEDPATHRECOVERY=yes /DIR="' + $RecoveryTarget + '" /LOG="' + $RecoveryLogPath + '"'
    $RecoveryProcess = Start-Process -FilePath $Installer -ArgumentList $RecoveryArguments -WindowStyle Hidden -Wait -PassThru
    if ($RecoveryProcess.ExitCode -ne 0) {
        throw "Setup did not accept explicit recovery into the writable selected folder. Exit code $($RecoveryProcess.ExitCode)."
    }
    if (!(Test-Path -LiteralPath (Join-Path $RecoveryTarget 'cleantext-studio.exe') -PathType Leaf) -or
        !(Test-Path -LiteralPath (Join-Path $RecoveryTarget 'cleantext-engine.exe') -PathType Leaf)) {
        throw 'Explicit recovery did not install the application and engine into the selected writable folder.'
    }
    if ((Get-FileHash -Algorithm SHA256 -LiteralPath $MarkerPath).Hash -cne $MarkerHash) {
        throw 'The previous protected installation data changed during accepted recovery.'
    }
    if (Test-Path -LiteralPath (Join-Path $ProtectedDirectory 'unins000.exe')) {
        throw 'Accepted recovery created or replaced files in the previous protected installation directory.'
    }
    $RecoveredRegistration = Get-ItemProperty -LiteralPath $CurrentUserRegistration -ErrorAction Stop
    if ((Get-ComparableRegistrationPath $RecoveredRegistration.InstallLocation) -cne (Get-ComparableRegistrationPath $RecoveryTarget) -or
        (Get-RegistrationUninstallerPath $RecoveredRegistration.UninstallString) -cne (Get-ComparableRegistrationPath (Join-Path $RecoveryTarget 'unins000.exe'))) {
        $diagnostics = @(
            'Registration mismatch after accepted recovery.'
            ('InstallLocation raw: [' + $RecoveredRegistration.InstallLocation + ']')
            ('UninstallString raw: [' + $RecoveredRegistration.UninstallString + ']')
            ('Expected install directory: [' + $RecoveryTarget + ']')
        )
        if (Test-Path -LiteralPath $RecoveryLogPath) {
            $diagnostics += '--- recovery installer log tail ---'
            $diagnostics += (Get-Content -LiteralPath $RecoveryLogPath -Tail 40)
        }
        throw ($diagnostics -join [Environment]::NewLine)
    }

    [ordered]@{
        diagnostic_app_id = $ExpectedAppId
        installer_sha256 = (Get-FileHash -Algorithm SHA256 -LiteralPath $Installer).Hash.ToLowerInvariant()
        stale_location = $ProtectedDirectory
        recovery_target = $RecoveryTarget
        stale_location_was_unwritable = $WriteWasDenied
        setup_exit_code = $Process.ExitCode
        recovery_exit_code = $RecoveryProcess.ExitCode
        registration_unchanged_after_refusal = $true
        recovery_registration_points_to_new_install = $true
        previous_fixture_data_preserved = $true
        recovery_install_created = $true
    } | ConvertTo-Json | Set-Content -Encoding utf8 -LiteralPath (Join-Path $TestRoot 'relocation-safety-result.json')
} finally {
    try {
        if ($AclChanged -and $null -ne $OriginalAcl -and (Test-Path -LiteralPath $ProtectedDirectory)) {
            Set-Acl -LiteralPath $ProtectedDirectory -AclObject $OriginalAcl
        }

        if ($RegistrationCreated -and (Test-Path -LiteralPath $CurrentUserRegistration)) {
            $CurrentLocation = Get-RegistrationLocation $CurrentUserRegistration
            if ([string]::IsNullOrWhiteSpace($CurrentLocation) -or !(Test-PathWithinRoot $CurrentLocation $TestRoot)) {
                throw "Refusing cleanup because the diagnostic registration points outside this fixture: '$CurrentLocation'."
            }
            $InstalledUninstaller = Join-Path $CurrentLocation 'unins000.exe'
            if (Test-Path -LiteralPath $InstalledUninstaller -PathType Leaf) {
                Invoke-FixtureUninstaller $InstalledUninstaller $TestRoot
            }
            Remove-FixtureRegistration $CurrentUserRegistration $TestRoot
        }
        Remove-FixtureTree $ProtectedDirectory $TestRoot 'stale installation fixture'
        Remove-FixtureTree $LocalAppData $TestRoot 'installer local app data fixture'
        Remove-FixtureTree $AppData $TestRoot 'installer roaming app data fixture'
        Remove-FixtureTree $Temporary $TestRoot 'installer temporary fixture'
        Remove-FixtureTree $RecoveryTarget $TestRoot 'protected-path recovery fixture'
    } finally {
        foreach ($Name in $EnvironmentNames) {
            [Environment]::SetEnvironmentVariable($Name, $OriginalEnvironment[$Name], 'Process')
        }
    }

}

Get-Content -LiteralPath (Join-Path $TestRoot 'relocation-safety-result.json')
