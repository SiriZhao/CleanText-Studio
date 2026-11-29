param([switch]$SkipChecks, [switch]$LocalCandidate, [switch]$SeparateCandidateOutput)
$ErrorActionPreference = 'Stop'
if ($SeparateCandidateOutput -and -not $LocalCandidate) {
  throw 'SeparateCandidateOutput requires LocalCandidate.'
}
$Python = '.\.venv\Scripts\python.exe'
if (-not (Test-Path $Python)) {
  if ($SkipChecks) {
    $Python = 'python'
  } else {
    py -3.12 -m venv .venv
    if ($LASTEXITCODE -ne 0) { throw 'Unable to create the Python 3.12 virtual environment.' }
  }
}
$PythonVersion = & $Python -c "import sys; print(f'{sys.version_info.major}.{sys.version_info.minor}')"
if ($LASTEXITCODE -ne 0 -or $PythonVersion -ne '3.12') { throw "Python 3.12 is required; found $PythonVersion." }
if (-not $SkipChecks) {
  & .\.venv\Scripts\python -m pip install -e ".[dev]" -c requirements.lock
  if ($LASTEXITCODE -ne 0) { throw 'Dependency installation failed.' }
  & .\.venv\Scripts\ruff check .
  if ($LASTEXITCODE -ne 0) { throw 'Ruff failed.' }
  & .\.venv\Scripts\mypy src
  if ($LASTEXITCODE -ne 0) { throw 'MyPy failed.' }
  $env:QT_QPA_PLATFORM='offscreen'; & .\.venv\Scripts\pytest
  if ($LASTEXITCODE -ne 0) { throw 'Pytest failed.' }
}
$Version = & $Python -c "from cleantext_studio import __version__; print(__version__)"
if ($LASTEXITCODE -ne 0 -or [string]::IsNullOrWhiteSpace($Version)) { throw 'Unable to read package version.' }
New-Item 'dist\logs' -ItemType Directory -Force | Out-Null
Remove-Item build, 'dist\CleanText Studio' -Recurse -Force -ErrorAction SilentlyContinue
$PyInstallerProcess = Start-Process $Python -ArgumentList @('-m', 'PyInstaller', '--clean', '-y', 'cleantext-studio.spec') -Wait -PassThru -NoNewWindow -RedirectStandardOutput 'dist\logs\pyinstaller.log' -RedirectStandardError 'dist\logs\pyinstaller-error.log'
if ($PyInstallerProcess.ExitCode -ne 0) { throw 'PyInstaller build failed; see dist/logs/pyinstaller-error.log.' }
$LicenseOutput = 'dist\CleanText Studio'
& $Python 'scripts/build_runtime_licenses.py' --output $LicenseOutput *> 'dist\logs\license-staging.log'
if ($LASTEXITCODE -ne 0) {
  Get-Content 'dist\logs\license-staging.log'
  throw 'Runtime license staging failed; release is blocked.'
}
$Executable = 'dist\CleanText Studio\CleanText Studio.exe'
if (-not (Test-Path $Executable)) { throw 'Packaged executable is missing.' }
$GplQtAssets = Get-ChildItem 'dist\CleanText Studio' -Recurse -File | Where-Object { $_.FullName -match 'qt6(canvaspainter|coap|graphs|grpc|httpserver|lottie|mqtt|networkauth(orization)?|qmlcompiler|quick3d(physics)?|quicktimeline|virtualkeyboard|waylandcompositor)|qtvirtualkeyboard|virtualkeyboard' }
if ($GplQtAssets) { throw 'GPL-only Qt module files were found in the desktop bundle.' }
$Process = Start-Process $Executable -PassThru
Start-Sleep -Seconds 5
if ($Process.HasExited) { throw 'Packaged application exited during smoke test.' }
Stop-Process -Id $Process.Id
Wait-Process -Id $Process.Id -ErrorAction SilentlyContinue
"Packaged application started and remained responsive for 5 seconds." | Set-Content 'dist\logs\smoke-test.log'
$ReleaseRoot = if ($SeparateCandidateOutput) { 'dist\candidates' } else { 'dist\release' }
$Release = Join-Path $ReleaseRoot "v$Version"
if (Test-Path $Release) { Remove-Item $Release -Recurse -Force }
New-Item $Release -ItemType Directory -Force | Out-Null
$Stage = "dist\portable"
Remove-Item $Stage -Recurse -Force -ErrorAction SilentlyContinue
New-Item $Stage -ItemType Directory -Force | Out-Null
Copy-Item 'dist\CleanText Studio' "$Stage\CleanText Studio" -Recurse
Copy-Item LICENSE, README.md "$Stage"
Copy-Item docs\USER_GUIDE.md "$Stage"
$PythonLicense = & $Python -c "import sys; from pathlib import Path; print(Path(sys.base_prefix, 'LICENSE.txt'))"
if (Test-Path $PythonLicense) { Copy-Item $PythonLicense "$Stage\PYTHON_LICENSE.txt" }
$Zip = "$Release\CleanText-Studio-v$Version-Windows-x64-Portable.zip"
Remove-Item $Zip -Force -ErrorAction SilentlyContinue
Add-Type -AssemblyName System.IO.Compression.FileSystem
for ($Attempt = 1; $Attempt -le 3; $Attempt++) {
  try {
    if (Test-Path $Zip) { Remove-Item $Zip -Force }
    [System.IO.Compression.ZipFile]::CreateFromDirectory((Resolve-Path $Stage), (Resolve-Path '.').Path + '\\' + $Zip, [System.IO.Compression.CompressionLevel]::Optimal, $false)
    break
  } catch {
    if ($Attempt -eq 3) { throw "Portable ZIP creation failed: $($_.Exception.Message)" }
    Start-Sleep -Seconds 2
  }
}
if (-not (Test-Path $Zip) -or (Get-Item $Zip).Length -lt 1MB) { throw 'Portable ZIP is missing or incomplete.' }
"Created $Zip" | Set-Content 'dist\logs\portable-package.log'
$Iscc = Get-Command iscc -ErrorAction SilentlyContinue
if (-not $Iscc) {
  $LocalIscc = Join-Path $env:LOCALAPPDATA 'Programs\Inno Setup 6\ISCC.exe'
  if (Test-Path $LocalIscc) { $Iscc = $LocalIscc }
}
if ($Iscc) {
  $InnoProcess = Start-Process $Iscc -ArgumentList @("/DAppVersion=$Version", "/DReleaseDir=$Release", 'installer.iss') -Wait -PassThru -NoNewWindow -RedirectStandardOutput 'dist\logs\inno-setup.log' -RedirectStandardError 'dist\logs\inno-setup-error.log'
  if ($InnoProcess.ExitCode -ne 0) { throw 'Inno Setup build failed; see dist/logs/inno-setup-error.log.' }
  $Installer = Join-Path $Release "CleanText-Studio-v$Version-Windows-x64-Setup.exe"
  if (-not (Test-Path $Installer)) { throw 'Inno Setup did not produce the expected installer.' }
  $SmokeRoot = Join-Path (Resolve-Path 'dist').Path ('installer-smoke-' + [guid]::NewGuid().ToString('N'))
  $AppProcess = $null
  try {
    $InstallArgs = '/VERYSILENT /SUPPRESSMSGBOXES /NORESTART /SP- /DIR="' + $SmokeRoot + '"'
    $InstallProcess = Start-Process $Installer -ArgumentList $InstallArgs -Wait -PassThru
    if ($InstallProcess.ExitCode -ne 0) { throw "Installer exited with code $($InstallProcess.ExitCode)." }
    $InstalledExecutable = Join-Path $SmokeRoot 'CleanText Studio.exe'
    if (-not (Test-Path $InstalledExecutable)) { throw 'Installed application executable is missing.' }
    $AppProcess = Start-Process $InstalledExecutable -PassThru
    Start-Sleep -Seconds 5
    if ($AppProcess.HasExited) { throw 'Installed application exited during smoke test.' }
    Stop-Process -Id $AppProcess.Id
    Wait-Process -Id $AppProcess.Id -ErrorAction SilentlyContinue
    $Uninstaller = Join-Path $SmokeRoot 'unins000.exe'
    if (-not (Test-Path $Uninstaller)) { throw 'Installed application uninstaller is missing.' }
    $UninstallProcess = Start-Process $Uninstaller -ArgumentList '/VERYSILENT /SUPPRESSMSGBOXES /NORESTART' -Wait -PassThru
    if ($UninstallProcess.ExitCode -ne 0) { throw "Uninstaller exited with code $($UninstallProcess.ExitCode)." }
    if (Test-Path $SmokeRoot) { throw 'Uninstall left files in the installation directory.' }
  } finally {
    if ($AppProcess -and -not $AppProcess.HasExited) {
      Stop-Process -Id $AppProcess.Id -Force -ErrorAction SilentlyContinue
    }
    if (Test-Path $SmokeRoot) {
      $CleanupUninstaller = Join-Path $SmokeRoot 'unins000.exe'
      if (Test-Path $CleanupUninstaller) {
        $CleanupProcess = Start-Process $CleanupUninstaller -ArgumentList '/VERYSILENT /SUPPRESSMSGBOXES /NORESTART' -Wait -PassThru
        if ($CleanupProcess.ExitCode -ne 0) { throw "Installer smoke-test cleanup exited with code $($CleanupProcess.ExitCode)." }
      }
      $DistRoot = [System.IO.Path]::GetFullPath((Resolve-Path 'dist').Path) + [System.IO.Path]::DirectorySeparatorChar
      $SmokePath = [System.IO.Path]::GetFullPath($SmokeRoot)
      if (-not $SmokePath.StartsWith($DistRoot, [System.StringComparison]::OrdinalIgnoreCase)) {
        throw 'Refusing to remove an installer smoke-test path outside dist.'
      }
      Remove-Item -LiteralPath $SmokePath -Recurse -Force
    }
  }
  'Installer, installed app, and uninstaller smoke tests passed.' | Set-Content 'dist\logs\installer-smoke-test.log'
}
$env:PYTHONIOENCODING = 'utf-8'
$Sbom = "$Release\CleanText-Studio-v$Version-Windows-x64-SBOM.cdx.json"
& $Python scripts/build_sbom.py --requirements requirements.lock --pyproject pyproject.toml --target windows --version $Version --output $Sbom
if ($LASTEXITCODE -ne 0 -or -not (Test-Path $Sbom)) { throw 'SBOM generation failed.' }
$ProvenanceArguments = @('scripts/build_provenance.py', '--target', 'windows', '--version', $Version, '--output', "$Release\CleanText-Studio-v$Version-Windows-x64-BUILD_MANIFEST.json")
if ($LocalCandidate) { $ProvenanceArguments += '--local-candidate' }
& $Python @ProvenanceArguments
if ($LASTEXITCODE -ne 0) { throw 'Build provenance generation failed.' }
Get-ChildItem $Release -File | Where-Object Name -notin @('SHA256SUMS.txt', 'release-notes.md') | ForEach-Object { "{0}  {1}" -f (Get-FileHash $_.FullName -Algorithm SHA256).Hash.ToLower(), $_.Name } | Set-Content "$Release\SHA256SUMS.txt"
Get-Content "$Release\SHA256SUMS.txt" | Set-Content 'dist\logs\checksum.log'
Copy-Item release-notes.md "$Release\release-notes.md" -Force
