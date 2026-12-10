param(
    [string]$Executable = (Join-Path $PSScriptRoot "../src-tauri/target/release/cleantext-studio.exe"),
    [string]$ScreenshotDirectory = (Join-Path $PSScriptRoot "../../reports/screenshots/v3.0.0-candidate")
)

$ErrorActionPreference = "Stop"
Add-Type -AssemblyName System.Drawing
Add-Type -AssemblyName UIAutomationClient
Add-Type -AssemblyName UIAutomationTypes
Add-Type -AssemblyName System.Windows.Forms
Add-Type -TypeDefinition @'
using System;
using System.Drawing;
using System.Runtime.InteropServices;
public static class CleanTextWindowCapture {
    [StructLayout(LayoutKind.Sequential)]
    public struct Rectangle { public int Left; public int Top; public int Right; public int Bottom; }
    [DllImport("user32.dll", SetLastError = true)]
    public static extern bool GetWindowRect(IntPtr window, out Rectangle rectangle);
    [DllImport("user32.dll")]
    public static extern bool PrintWindow(IntPtr window, IntPtr deviceContext, uint flags);
    [DllImport("user32.dll")]
    public static extern bool ShowWindow(IntPtr window, int command);
    [DllImport("user32.dll")]
    public static extern bool SetForegroundWindow(IntPtr window);
}
'@

function Get-NamedElement($Root, [string]$Name, [bool]$RequireEnabled = $false, [bool]$Button = $false) {
    $elements = $Root.FindAll(
        [System.Windows.Automation.TreeScope]::Descendants,
        [System.Windows.Automation.Condition]::TrueCondition
    )
    for ($index = 0; $index -lt $elements.Count; $index++) {
        $element = $elements.Item($index)
        if ($element.Current.Name -eq $Name -and (-not $RequireEnabled -or $element.Current.IsEnabled) -and
            (-not $Button -or $element.Current.ControlType -eq [System.Windows.Automation.ControlType]::Button)) {
            return $element
        }
    }
    return $null
}

function Invoke-WorkbenchControl($Root, [string[]]$Names) {
    $deadline = (Get-Date).AddSeconds(6)
    do {
        $element = $null
        foreach ($name in $Names) {
            $element = Get-NamedElement $Root $name $true $true
            if ($null -ne $element) { break }
        }
        if ($null -ne $element) {
            $pattern = $null
            if ($element.TryGetCurrentPattern([System.Windows.Automation.InvokePattern]::Pattern, [ref]$pattern)) {
                $pattern.Invoke()
                return
            }
            if ($element.TryGetCurrentPattern([System.Windows.Automation.TogglePattern]::Pattern, [ref]$pattern)) {
                $pattern.Toggle()
                return
            }
            if ($element.Current.IsKeyboardFocusable) {
                $element.SetFocus()
                [System.Windows.Forms.SendKeys]::SendWait(" ")
                return
            }
        }
        Start-Sleep -Milliseconds 100
    } while ((Get-Date) -lt $deadline)
    foreach ($name in $Names) {
        $fallback = Get-NamedElement $Root $name $true
        if ($null -ne $fallback -and $fallback.Current.IsKeyboardFocusable) {
            $fallback.SetFocus()
            [System.Windows.Forms.SendKeys]::SendWait(" ")
            return
        }
    }
    throw ("The workbench control could not be activated. Expected " + ($Names -join " or "))
}

function Save-WindowScreenshot([IntPtr]$Handle, [string]$Path) {
    $rectangle = New-Object CleanTextWindowCapture+Rectangle
    if (-not [CleanTextWindowCapture]::GetWindowRect($Handle, [ref]$rectangle)) {
        throw "Could not read the Tauri window bounds."
    }
    $bitmap = New-Object System.Drawing.Bitmap(($rectangle.Right - $rectangle.Left), ($rectangle.Bottom - $rectangle.Top))
    $graphics = [System.Drawing.Graphics]::FromImage($bitmap)
    try {
        $deviceContext = $graphics.GetHdc()
        try {
            $captured = [CleanTextWindowCapture]::PrintWindow($Handle, $deviceContext, 2)
        } finally {
            $graphics.ReleaseHdc($deviceContext)
        }
        if (-not $captured) {
            $graphics.CopyFromScreen($rectangle.Left, $rectangle.Top, 0, 0, $bitmap.Size)
        }
        $bitmap.Save($Path, [System.Drawing.Imaging.ImageFormat]::Png)
    } finally {
        $graphics.Dispose()
        $bitmap.Dispose()
    }
}

if ($env:OS -ne "Windows_NT") { throw "This GUI smoke check requires Windows." }
$resolvedExecutable = (Resolve-Path -LiteralPath $Executable).Path
New-Item -ItemType Directory -Force -Path $ScreenshotDirectory | Out-Null
$profileRoot = Join-Path $PSScriptRoot "../src-tauri/target/tauri-smoke-profile"
$appData = Join-Path $profileRoot "RoamingAppData"
$localAppData = Join-Path $profileRoot "LocalAppData"
$temporaryDirectory = Join-Path $profileRoot "Temp"
$webViewProfile = Join-Path $profileRoot "WebView2"
$configHome = Join-Path $appData "CleanText Studio"
$dataHome = Join-Path $localAppData "CleanText Studio"
$EnvironmentNames = @("APPDATA", "LOCALAPPDATA", "TEMP", "TMP", "WEBVIEW2_USER_DATA_FOLDER", "WEBVIEW2_ADDITIONAL_BROWSER_ARGUMENTS", "CLEANTEXT_CONFIG_HOME", "CLEANTEXT_DATA_HOME")
$OriginalEnvironment = @{}
foreach ($Name in $EnvironmentNames) {
    $OriginalEnvironment[$Name] = [Environment]::GetEnvironmentVariable($Name, "Process")
}
$process = $null

try {
    foreach ($Directory in @($appData, $localAppData, $temporaryDirectory, $webViewProfile, $configHome, $dataHome)) {
        New-Item -ItemType Directory -Force -Path $Directory | Out-Null
    }
    $env:APPDATA = $appData
    $env:LOCALAPPDATA = $localAppData
    $env:TEMP = $temporaryDirectory
    $env:TMP = $temporaryDirectory
    $env:WEBVIEW2_USER_DATA_FOLDER = $webViewProfile
    $env:WEBVIEW2_ADDITIONAL_BROWSER_ARGUMENTS = ""
    $env:CLEANTEXT_CONFIG_HOME = $configHome
    $env:CLEANTEXT_DATA_HOME = $dataHome
    $process = Start-Process -FilePath $resolvedExecutable -WorkingDirectory (Split-Path -Parent $resolvedExecutable) -PassThru -WindowStyle Normal

    $deadline = (Get-Date).AddSeconds(15)
    do {
        Start-Sleep -Milliseconds 250
        $process.Refresh()
        if ($process.HasExited) { throw "The Tauri application exited with code $($process.ExitCode)." }
    } while (($null -eq $process -or $process.MainWindowHandle -eq [IntPtr]::Zero) -and (Get-Date) -lt $deadline)

    if ($null -eq $process -or $process.MainWindowHandle -eq [IntPtr]::Zero) {
        throw "The Tauri application window did not appear."
    }
    $handle = $process.MainWindowHandle
    [CleanTextWindowCapture]::ShowWindow($handle, 3) | Out-Null
    [CleanTextWindowCapture]::SetForegroundWindow($handle) | Out-Null
    Start-Sleep -Milliseconds 500
    $window = [System.Windows.Automation.AutomationElement]::FromHandle($handle)
    $editorCondition = New-Object System.Windows.Automation.PropertyCondition(
        [System.Windows.Automation.AutomationElement]::AutomationIdProperty,
        "source-editor"
    )
    $deadline = (Get-Date).AddSeconds(15)
    $editor = $null
    do {
        Start-Sleep -Milliseconds 250
        $editor = $window.FindFirst([System.Windows.Automation.TreeScope]::Descendants, $editorCondition)
    } while ($null -eq $editor -and (Get-Date) -lt $deadline)
    if ($null -eq $editor) { throw "The React source editor was not found in the Tauri WebView." }

    $sample = "# A clearer way to work"
    $valuePattern = $null
    if ($editor.TryGetCurrentPattern([System.Windows.Automation.ValuePattern]::Pattern, [ref]$valuePattern)) {
        $valuePattern.SetValue($sample)
    } else {
        $editor.SetFocus()
        [System.Windows.Forms.SendKeys]::SendWait('^a')
        [System.Windows.Forms.SendKeys]::SendWait($sample)
    }
    $cleanNames = @("Clean text", "开始清洗", "清理文本", "文本清理")
    $cleanButton = $null
    $deadline = (Get-Date).AddSeconds(5)
    foreach ($name in $cleanNames) {
        do {
            $cleanButton = Get-NamedElement $window $name $true
            if ($null -eq $cleanButton) { Start-Sleep -Milliseconds 100 }
        } while ($null -eq $cleanButton -and (Get-Date) -lt $deadline)
        if ($null -ne $cleanButton) { break }
    }
    if ($null -eq $cleanButton) { throw "The Text Cleaner action was not found." }
    $cleanButton.GetCurrentPattern([System.Windows.Automation.InvokePattern]::Pattern).Invoke()

    $expected = "A clearer way to work"
    $resultPreviewCondition = New-Object System.Windows.Automation.PropertyCondition(
        [System.Windows.Automation.AutomationElement]::AutomationIdProperty,
        "result-preview"
    )
    $deadline = (Get-Date).AddSeconds(10)
    $resultPreview = $null
    do {
        Start-Sleep -Milliseconds 250
        $resultPreview = $window.FindFirst(
            [System.Windows.Automation.TreeScope]::Descendants,
            $resultPreviewCondition
        )
    } while ($null -eq $resultPreview -and (Get-Date) -lt $deadline)
    if ($null -eq $resultPreview) {
        throw "The result preview region was not exposed through Windows UI Automation."
    }

    $deadline = (Get-Date).AddSeconds(30)
    $resultElement = $null
    do {
        $resultElement = Get-NamedElement $resultPreview $expected
        if ($null -eq $resultElement) { Start-Sleep -Milliseconds 250 }
    } while ($null -eq $resultElement -and (Get-Date) -lt $deadline)
    if ($null -eq $resultElement) {
        Save-WindowScreenshot $handle (Join-Path $profileRoot "cleaner-timeout.png")
        throw "The result region did not contain the normalized text. See cleaner-timeout.png in the smoke profile."
    }
    $sourceAfter = $window.FindFirst(
        [System.Windows.Automation.TreeScope]::Descendants,
        $editorCondition
    )
    $sourceAfterValue = $null
    if ($null -ne $sourceAfter -and $sourceAfter.TryGetCurrentPattern(
        [System.Windows.Automation.ValuePattern]::Pattern,
        [ref]$sourceAfterValue
    )) {
        if ($sourceAfterValue.Current.Value -ne $sample) {
            Save-WindowScreenshot $handle (Join-Path $profileRoot "source-mismatch.png")
            throw ("Cleaning unexpectedly changed the source editor contents. Actual value: '" +
                $sourceAfterValue.Current.Value + "'.")
        }
    } else {
        throw "The source editor value could not be verified after cleaning."
    }

    Save-WindowScreenshot $handle (Join-Path $ScreenshotDirectory "desktop-cleaner-light.png")
    $translationsDir = Join-Path $PSScriptRoot "../../src/cleantext_studio/i18n/translations"
    $catalogs = (Get-ChildItem $translationsDir -Filter '*.json').FullName | ForEach-Object {
        Get-Content -LiteralPath $_ -Raw -Encoding UTF8 | ConvertFrom-Json -AsHashtable
    }
    function Invoke-WorkbenchAction([string]$Key) {
        $names = $catalogs | ForEach-Object { $_[$Key] } | Where-Object { $_ } | Select-Object -Unique
        Invoke-WorkbenchControl $window $names
    }
    function Wait-WorkbenchPage([string[]]$LoadingKeys) {
        $loadingNames = @($LoadingKeys | ForEach-Object {
            $key = $_
            $catalogs | ForEach-Object { $_[$key] }
        } | Where-Object { $_ } | Select-Object -Unique)
        $deadline = (Get-Date).AddSeconds(20)
        $loadingName = $null
        do {
            $loadingName = $null
            foreach ($name in $loadingNames) {
                if ($null -ne (Get-NamedElement $window $name)) {
                    $loadingName = $name
                    break
                }
            }
            if ($null -eq $loadingName) { return }
            Start-Sleep -Milliseconds 250
        } while ((Get-Date) -lt $deadline)
        throw "The workspace remained in its loading state ($loadingName)."
    }
    Invoke-WorkbenchAction "theme.dark"
    Start-Sleep -Milliseconds 400
    Save-WindowScreenshot $handle (Join-Path $ScreenshotDirectory "desktop-cleaner-dark.png")
    Invoke-WorkbenchAction "theme.light"
    Invoke-WorkbenchAction "workspace.conversion"
    Invoke-WorkbenchAction "conversion.convert"
    Start-Sleep -Milliseconds 500
    Save-WindowScreenshot $handle (Join-Path $ScreenshotDirectory "desktop-conversion.png")
    Invoke-WorkbenchAction "product.settings.title"
    Start-Sleep -Milliseconds 300
    Save-WindowScreenshot $handle (Join-Path $ScreenshotDirectory "desktop-settings.png")
    Invoke-WorkbenchAction "product.writing.title"
    Wait-WorkbenchPage @("product.loading")
    Save-WindowScreenshot $handle (Join-Path $ScreenshotDirectory "desktop-ai-writing.png")
    Invoke-WorkbenchAction "product.prompt.title"
    Wait-WorkbenchPage @("product.loading", "product.prompt.reading")
    Save-WindowScreenshot $handle (Join-Path $ScreenshotDirectory "desktop-prompt-studio.png")
    Invoke-WorkbenchAction "sponsor.open"
    Start-Sleep -Milliseconds 400
    Save-WindowScreenshot $handle (Join-Path $ScreenshotDirectory "desktop-sponsor.png")
    Invoke-WorkbenchAction "dialog.close"
    Invoke-WorkbenchAction "update.open"
    Invoke-WorkbenchAction "update.check"
    Start-Sleep -Milliseconds 1000
    Save-WindowScreenshot $handle (Join-Path $ScreenshotDirectory "desktop-update-check.png")

    [pscustomobject]@{
        Result = "Tauri WebView2 rendered the shared workspace and displayed Python sidecar output."
        DarkTheme = $true
        LightScreenshot = Join-Path $ScreenshotDirectory "desktop-cleaner-light.png"
        DarkScreenshot = Join-Path $ScreenshotDirectory "desktop-cleaner-dark.png"
    }
} finally {
    if ($process -and -not $process.HasExited) {
        $process.CloseMainWindow() | Out-Null
        if (-not $process.WaitForExit(2500)) { Stop-Process -Id $process.Id -Force }
    }
    foreach ($Name in $EnvironmentNames) {
        [Environment]::SetEnvironmentVariable($Name, $OriginalEnvironment[$Name], "Process")
    }
}
