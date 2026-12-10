param([int]$AppProcessId, [string]$Destination)
$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName UIAutomationClient
Add-Type -AssemblyName UIAutomationTypes
Add-Type -AssemblyName System.Windows.Forms
Add-Type -TypeDefinition @'
using System;
using System.Runtime.InteropServices;
using System.Text;
public static class CleanTextPickerWindow {
    [DllImport("user32.dll")] public static extern IntPtr GetForegroundWindow();
    [DllImport("user32.dll", CharSet = CharSet.Unicode)] public static extern int GetClassName(IntPtr hwnd, StringBuilder text, int capacity);
    [DllImport("user32.dll")] public static extern uint GetWindowThreadProcessId(IntPtr hwnd, out uint pid);
}
'@
if (!(Test-Path -LiteralPath (Split-Path -Parent $Destination) -PathType Container)) {
    throw 'The isolated export directory is missing.'
}
$App = Get-Process -Id $AppProcessId
$ByProcess = [System.Windows.Automation.PropertyCondition]::new([System.Windows.Automation.AutomationElement]::ProcessIdProperty, $App.Id)
$Edit = [System.Windows.Automation.PropertyCondition]::new([System.Windows.Automation.AutomationElement]::ControlTypeProperty, [System.Windows.Automation.ControlType]::Edit)
$BySaveButton = [System.Windows.Automation.PropertyCondition]::new([System.Windows.Automation.AutomationElement]::AutomationIdProperty, '1')
$Root = [System.Windows.Automation.AutomationElement]::RootElement
$Deadline = (Get-Date).AddSeconds(25)
do {
    $Windows = $Root.FindAll([System.Windows.Automation.TreeScope]::Children, $ByProcess)
    foreach ($Window in $Windows) {
        if ($Window.Current.NativeWindowHandle -eq $App.MainWindowHandle.ToInt64()) { continue }
        $Save = $Window.FindFirst([System.Windows.Automation.TreeScope]::Descendants, $BySaveButton)
        if ($null -eq $Save) { continue }
        $SavePattern = $null
        if (!$Save.TryGetCurrentPattern([System.Windows.Automation.InvokePattern]::Pattern, [ref]$SavePattern)) { continue }
        $Inputs = $Window.FindAll([System.Windows.Automation.TreeScope]::Descendants, $Edit)
        foreach ($InputField in $Inputs) {
            $Id = $InputField.Current.AutomationId
            $Label = $InputField.Current.Name
            if ($Id -notin @('1001','1148','FileNameControlHost') -and $Label -notmatch 'File name|文件名|檔案名稱') { continue }
            $Field = $null
            if (!$InputField.TryGetCurrentPattern([System.Windows.Automation.ValuePattern]::Pattern, [ref]$Field) -or $Field.Current.IsReadOnly) { continue }
            $Field.SetValue($Destination)
            $SavePattern.Invoke()
            exit 0
        }
    }
    $Foreground = [CleanTextPickerWindow]::GetForegroundWindow()
    $ClassName = New-Object System.Text.StringBuilder 64
    $OwnerId = [uint32]0
    [void][CleanTextPickerWindow]::GetClassName($Foreground, $ClassName, $ClassName.Capacity)
    [void][CleanTextPickerWindow]::GetWindowThreadProcessId($Foreground, [ref]$OwnerId)
    if ($OwnerId -eq $App.Id -and $ClassName.ToString() -eq '#32770' -and $Destination -notmatch '[+^%~(){}\[\]]') {
        [System.Windows.Forms.SendKeys]::SendWait('%n')
        [System.Windows.Forms.SendKeys]::SendWait('^a')
        [System.Windows.Forms.SendKeys]::SendWait($Destination)
        [System.Windows.Forms.SendKeys]::SendWait('{ENTER}')
        exit 0
    }
    Start-Sleep -Milliseconds 250
} while ((Get-Date) -lt $Deadline)
throw 'The native file picker did not expose the expected Save controls.'
