param(
    [string]$Compiler,
    [string]$OutputDirectory,
    [string]$BuildLabel,
    [string]$TestAppGuid
)

$ErrorActionPreference = 'Stop'
$WebDirectory = (Resolve-Path -LiteralPath (Join-Path $PSScriptRoot '..')).Path
$Repository = (Resolve-Path -LiteralPath (Join-Path $WebDirectory '..')).Path
$InstallerSource = Join-Path $WebDirectory 'src-tauri\installer.iss'
$Metadata = Get-Content -Raw -LiteralPath (Join-Path $WebDirectory 'package.json') | ConvertFrom-Json
$Bundle = Get-Content -Raw -LiteralPath (Join-Path $WebDirectory 'src-tauri\tauri.conf.json') | ConvertFrom-Json
if (!$BuildLabel) { $BuildLabel = $Metadata.version }
if ($BuildLabel -notmatch '^\d+\.\d+\.\d+(?:-[0-9A-Za-z.-]+)?$') { throw 'Invalid installer build label.' }
if ($Bundle.version -ne $BuildLabel) { throw 'Tauri and web package versions must match before building an installer.' }
$VersionParts = [regex]::Match($BuildLabel, '^(\d+)\.(\d+)\.(\d+)(?:-rc\.(\d+))?$')
if (!$VersionParts.Success) { throw 'Windows installer builds require a numeric version or an RC version with a numeric sequence.' }
$AppVersionInfo = '{0}.{1}.{2}.{3}' -f $VersionParts.Groups[1].Value, $VersionParts.Groups[2].Value,
    $VersionParts.Groups[3].Value, $(if ($VersionParts.Groups[4].Success) { $VersionParts.Groups[4].Value } else { '0' })
if (!$OutputDirectory) { $OutputDirectory = Join-Path $Repository ('dist\candidates\v' + $BuildLabel) }
$PackageFolder = (New-Item -ItemType Directory -Path $OutputDirectory -Force).FullName

if (!$Compiler) {
    $Compiler = (Get-Command ISCC.exe -ErrorAction SilentlyContinue).Source
    if (!$Compiler) {
        $Compiler = @(
            (Join-Path $env:LOCALAPPDATA 'Programs\Inno Setup 6\ISCC.exe'),
            (Join-Path ([Environment]::GetFolderPath('LocalApplicationData')) 'Programs\Inno Setup 6\ISCC.exe'),
            (Join-Path ([Environment]::GetFolderPath('ProgramFilesX86')) 'Inno Setup 6\ISCC.exe'),
            (Join-Path $Repository '.tmp\installer-tools\innosetup-6.7.0-workspace-elevated\ISCC.exe')
        ) | Where-Object { Test-Path -LiteralPath $_ } | Select-Object -First 1
    }
}
if (!$Compiler) { throw 'Inno Setup 6 is required to build the Windows installer.' }

$NativeDirectory = if ($env:CARGO_TARGET_DIR) {
    Join-Path $env:CARGO_TARGET_DIR 'release'
} else {
    Join-Path $WebDirectory 'src-tauri\target\release'
}
if (!(Test-Path -LiteralPath $NativeDirectory -PathType Container)) {
    throw "The native release directory does not exist: '$NativeDirectory'. Build the Windows binary and sidecar first."
}
$NativeDirectory = (Resolve-Path -LiteralPath $NativeDirectory -ErrorAction Stop).Path
$NativeExecutable = Get-Item -LiteralPath (Join-Path $NativeDirectory 'cleantext-studio.exe') -ErrorAction Stop
$EngineExecutablePath = Join-Path $NativeDirectory 'cleantext-engine.exe'
if (!(Test-Path -LiteralPath $EngineExecutablePath -PathType Leaf)) {
    throw "The Windows sidecar executable is missing: '$EngineExecutablePath'."
}
$RuntimeDirectory = Join-Path $NativeDirectory 'cleantext-engine-runtime'
if (!(Test-Path -LiteralPath $RuntimeDirectory -PathType Container)) {
    throw "The Windows sidecar runtime directory is missing: '$RuntimeDirectory'. Build the sidecar with its complete runtime directory first."
}
$RuntimeFiles = @(Get-ChildItem -LiteralPath $RuntimeDirectory -File -Recurse -ErrorAction Stop)
if ($RuntimeFiles.Count -eq 0) {
    throw "The Windows sidecar runtime directory is empty: '$RuntimeDirectory'."
}

$ArgsForCompiler = @( ('/DAppVersion=' + $BuildLabel), ('/DAppVersionInfo=' + $AppVersionInfo),
    ('/DBuildLabel=' + $BuildLabel), ('/DOutputPath=' + $PackageFolder),
    ('/DNativeDir=' + $NativeDirectory))
$FormalAppGuid = 'A8A01C8C-7B35-4F18-9C14-72CAEE75A811'
$InstallerAppGuid = '{' + $FormalAppGuid + '}'
$ShortcutGroup = 'CleanText Studio'
$DiagnosticSuffix = ''
if ($TestAppGuid) {
    if ($TestAppGuid -notmatch '^[0-9a-fA-F]{8}(?:-[0-9a-fA-F]{4}){3}-[0-9a-fA-F]{12}$') { throw 'Invalid isolated test application ID.' }
    $ParsedTestGuid = [Guid]::Parse($TestAppGuid)
    if ($ParsedTestGuid -eq [Guid]::Empty -or $ParsedTestGuid -eq [Guid]::Parse($FormalAppGuid)) {
        throw 'Diagnostic installer builds require an application ID reserved for isolated tests.'
    }
    $CanonicalTestGuid = $ParsedTestGuid.ToString('D').ToUpperInvariant()
    $InstallerAppGuid = '{' + $CanonicalTestGuid + '}'
    $ShortcutGroup = 'CleanText Studio Test ' + $CanonicalTestGuid.Substring(0, 8)
    $DiagnosticSuffix = '-DIAGNOSTIC'
    $ArgsForCompiler += '/DAppGuid=' + $InstallerAppGuid
    $ArgsForCompiler += '/DDiagnosticAppGuid=' + $InstallerAppGuid
    $ArgsForCompiler += '/DShortcutGroup=' + $ShortcutGroup
    $ArgsForCompiler += '/DOutputSuffix=' + $DiagnosticSuffix
    $ArgsForCompiler += '/DDiagnosticBuild=true'
}
$RepositoryTempRoot = Join-Path $Repository '.tmp'
if (!(Test-Path -LiteralPath $RepositoryTempRoot)) {
    New-Item -ItemType Directory -Path $RepositoryTempRoot | Out-Null
}
$RepositoryTempItem = Get-Item -LiteralPath $RepositoryTempRoot -Force
if (($RepositoryTempItem.Attributes -band [IO.FileAttributes]::ReparsePoint) -ne 0) {
    throw 'The repository temporary directory must not be a junction or symbolic link.'
}
$CompilerTemp = Join-Path $RepositoryTempRoot 'installer-build-temp'
if (!(Test-Path -LiteralPath $CompilerTemp)) {
    New-Item -ItemType Directory -Path $CompilerTemp | Out-Null
}
$CompilerTempItem = Get-Item -LiteralPath $CompilerTemp -Force
if (($CompilerTempItem.Attributes -band [IO.FileAttributes]::ReparsePoint) -ne 0) {
    throw 'The installer compiler temporary directory must not be a junction or symbolic link.'
}
$CompilerTemp = (Resolve-Path -LiteralPath $CompilerTemp).Path
$RepositoryRoot = [IO.Path]::GetFullPath($Repository).TrimEnd([char[]]@('\', '/'))
if (!$CompilerTemp.StartsWith($RepositoryRoot + [IO.Path]::DirectorySeparatorChar, [StringComparison]::OrdinalIgnoreCase)) {
    throw 'The installer compiler temporary directory must remain inside the repository.'
}
$OriginalTemp = $env:TEMP
$OriginalTmp = $env:TMP
try {
    $env:TEMP = $CompilerTemp
    $env:TMP = $CompilerTemp
    & $Compiler @ArgsForCompiler $InstallerSource
    $CompilerExitCode = $LASTEXITCODE
} finally {
    $env:TEMP = $OriginalTemp
    $env:TMP = $OriginalTmp
}
if ($CompilerExitCode -ne 0) { throw "Inno Setup exited with $CompilerExitCode." }
$Installer = Get-Item -LiteralPath (Join-Path $PackageFolder ('CleanText-Studio-v' + $BuildLabel + $DiagnosticSuffix + '-Windows-x64-Setup.exe'))
$Digest = (Get-FileHash -Algorithm SHA256 -LiteralPath $Installer.FullName).Hash.ToLowerInvariant()
$NativeExecutableHash = (Get-FileHash -Algorithm SHA256 -LiteralPath $NativeExecutable.FullName).Hash.ToLowerInvariant()
$Identity = [ordered]@{
    diagnostic = [bool]$TestAppGuid
    build_label = $BuildLabel
    file_version = $AppVersionInfo
    app_id = $InstallerAppGuid
    shortcut_group = $ShortcutGroup
    native_executable = $NativeExecutable.Name
    native_executable_size_bytes = $NativeExecutable.Length
    native_executable_sha256 = $NativeExecutableHash
    setup_file = $Installer.Name
    setup_sha256 = $Digest
}
if ($TestAppGuid) {
    $NativeExecutableVersion = [System.Diagnostics.FileVersionInfo]::GetVersionInfo($NativeExecutable.FullName)
    if ($NativeExecutableVersion.ProductVersion -ne $BuildLabel) {
        throw "The native payload version '$($NativeExecutableVersion.ProductVersion)' does not match '$BuildLabel'."
    }
    $InstallerVersionInfo = [System.Diagnostics.FileVersionInfo]::GetVersionInfo($Installer.FullName)
    $EmbeddedTextVersion = $InstallerVersionInfo.FileVersion.Trim()
    $EmbeddedProductVersion = $InstallerVersionInfo.ProductVersion.Trim()
    $EmbeddedNumericVersion = '{0}.{1}.{2}.{3}' -f $InstallerVersionInfo.FileMajorPart,
        $InstallerVersionInfo.FileMinorPart, $InstallerVersionInfo.FileBuildPart, $InstallerVersionInfo.FilePrivatePart
    if ($EmbeddedTextVersion -ne $BuildLabel -or $EmbeddedProductVersion -ne $BuildLabel) {
        throw "The installer embeds text version '$EmbeddedTextVersion' and product version '$EmbeddedProductVersion', expected '$BuildLabel'."
    }
    if ($EmbeddedNumericVersion -ne $AppVersionInfo) {
        throw "The installer embeds numeric file version '$EmbeddedNumericVersion', expected '$AppVersionInfo'."
    }
    $ExpectedCompiledAppIdIdentity = 'CTS AppId=' + $InstallerAppGuid
    if ($InstallerVersionInfo.CompanyName.Trim() -cne $ExpectedCompiledAppIdIdentity) {
        throw "The compiled installer AppId identity '$($InstallerVersionInfo.CompanyName)' does not match '$ExpectedCompiledAppIdIdentity'."
    }
    $Identity.compiled_app_id_identity = $ExpectedCompiledAppIdIdentity
    $Identity.app_id_compile_define = '/DAppGuid=' + $InstallerAppGuid
    $Identity.diagnostic_app_id_compile_define = '/DDiagnosticAppGuid=' + $InstallerAppGuid
}
$Identity | ConvertTo-Json | Set-Content -Encoding utf8 -LiteralPath (Join-Path $PackageFolder 'BUILD-IDENTITY.json')
if ($TestAppGuid) {
    Copy-Item -LiteralPath (Join-Path $PackageFolder 'BUILD-IDENTITY.json') `
        -Destination (Join-Path $PackageFolder 'DIAGNOSTIC-BUILD-IDENTITY.json')
}
($Digest + '  ' + $Installer.Name) | Set-Content -Encoding ascii -LiteralPath (Join-Path $PackageFolder 'SHA256SUMS.txt')
$Installer | Select-Object FullName,Length
