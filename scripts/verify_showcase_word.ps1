#requires -Version 5.1
# Windows PowerShell: powershell.exe -NoProfile -NonInteractive -STA -File scripts/verify_showcase_word.ps1
# This smoke test accepts only the five generated field-notes outputs. It never
# attaches to a running Word session and never changes Word.Options.
$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
$showcase = Join-Path $root 'reports/showcase'
$report = Join-Path $root 'reports/engine/word.json'
$checks = [ordered]@{
    status = 'NOT_VERIFIED'
    startedUtc = [DateTime]::UtcNow.ToString('o')
    reader = 'Microsoft Word COM'
    scope = 'Read-only structural acceptance. No save, repair, editing or visual layout check.'
    word = $null
    documents = @()
    closed = $false
}
# Results are scoped to this run; no prior reports are merged.

function Get-ShowcaseHash([string]$Path) {
    return (Get-FileHash -LiteralPath $Path -Algorithm SHA256).Hash.ToLowerInvariant()
}

function Confirm-StaticWordPackage([string]$Path) {
    # Block linked content before opening, without changing the user's
    # update-on-open preference. A static hyperlink is never followed.
    $zip = [IO.Compression.ZipFile]::OpenRead($Path)
    try {
        $settings = New-Object System.Xml.XmlReaderSettings
        $settings.DtdProcessing = [System.Xml.DtdProcessing]::Prohibit
        $settings.XmlResolver = $null
        $settings.MaxCharactersInDocument = 4000000
        foreach ($entry in $zip.Entries) {
            if ($entry.FullName -match '(\.bin$|activeX/|embeddings/|vbaProject)') {
                throw 'Active content is not a showcase input.'
            }
            if ($entry.FullName -notmatch '\.(xml|rels)$') { continue }
            $stream = $entry.Open()
            try {
                $xml = [System.Xml.XmlReader]::Create($stream, $settings)
                try {
                    while ($xml.Read()) {
                        if ($xml.NodeType -ne [System.Xml.XmlNodeType]::Element) { continue }
                        if ($xml.LocalName -in @('instrText','fldChar','updateFields','altChunk')) {
                            throw 'Unexpected linked or dynamic field in showcase.'
                        }
                        if ($xml.LocalName -eq 'fldSimple' -and
                            $xml.GetAttribute('instr', 'http://schemas.openxmlformats.org/wordprocessingml/2006/main') -ne 'PAGE') {
                            throw 'Only a static page-number field is expected.'
                        }
                        if ($xml.LocalName -eq 'Relationship' -and $xml.GetAttribute('TargetMode') -eq 'External') {
                            if ($xml.GetAttribute('Type') -ne 'http://schemas.openxmlformats.org/officeDocument/2006/relationships/hyperlink' -or
                                $xml.GetAttribute('Target') -ne 'https://example.org/run?trial=7') {
                                throw 'Unexpected external relationship in showcase.'
                            }
                        }
                    }
                } finally { $xml.Dispose() }
            } finally { $stream.Dispose() }
        }
    } finally { $zip.Dispose() }
}

function Read-ShowcaseWordDocument($Application, $Item) {
    $path = Join-Path $showcase $Item.file
    $document = $null
    [object]$discard = 0
    try {
        if ($Application.Visible -or $Application.Documents.Count -ne 0) {
            throw 'Word automation instance is no longer isolated.'
        }
        $document = [ShowcaseWordReader]::Open($Application, [string]$path)
        $Item.readOnly = [bool]$document.ReadOnly
        $Item.tables = [int]$document.Tables.Count
        $Item.equations = [int]$document.OMaths.Count
        if ($Item.tables -ne 1) { throw 'Expected exactly one native Word table.' }
        $table = $document.Tables.Item(1)
        $Item.rows = [int]$table.Rows.Count
        $Item.columns = [int]$table.Columns.Count
        if ($Item.rows -ne 3 -or $Item.columns -ne 3) { throw 'Expected a 3 x 3 Word table.' }
        $Item.tableEquations = [int]$table.Range.OMaths.Count
        $Item.formulaCells = @(
            [int]$table.Cell(2, 2).Range.OMaths.Count
            [int]$table.Cell(3, 2).Range.OMaths.Count
        )
        # A Word cell ends with a paragraph mark and a cell terminator.
        $Item.inlineCode = $table.Cell(2, 3).Range.Text.TrimEnd([char[]]@(13, 7))
        $Item.measurement = $table.Cell(3, 3).Range.Text.TrimEnd([char[]]@(13, 7))
        $Item.codeLiteral = $document.Content.Text.Contains('flags = "A|B"  # $not_math$')
        if (-not $Item.readOnly -or $Item.equations -ne 3 -or $Item.tableEquations -ne 2 -or
            $Item.formulaCells[0] -ne 1 -or $Item.formulaCells[1] -ne 1 -or
            $Item.inlineCode -cne 'a|b' -or $Item.measurement -cne '0.025 mg' -or -not $Item.codeLiteral) {
            throw 'Native formula ownership, read-only flag or literal fidelity mismatch.'
        }
        $Item.status = 'PASS'
    } catch {
        $Item.status = 'FAIL'
        $Item.error = $_.Exception.Message.Replace($root, '<repo>')
    } finally {
        if ($null -ne $document) {
            $document.Close([ref]$discard)
            [void][Runtime.InteropServices.Marshal]::FinalReleaseComObject($document)
        }
        $Item.sha256After = Get-ShowcaseHash $path
        if ($Item.sha256After -ne $Item.sha256) { throw 'Input document changed during verification.' }
    }
}

$word = $null
$owned = $false
try {
    Add-Type -AssemblyName System.IO.Compression.FileSystem
    # Office 15 interop exposes Documents.Open with ref Object parameters.
    # Compile the typed call so that named Boolean arguments are marshalled
    # by the installed Word interop assembly instead of the PowerShell binder.
    $interop = [Reflection.Assembly]::LoadWithPartialName('Microsoft.Office.Interop.Word')
    if (-not $interop) { throw 'Microsoft Word primary interop assembly not found.' }
    Add-Type -ReferencedAssemblies $interop.Location -TypeDefinition @'
using Word = Microsoft.Office.Interop.Word;
public static class ShowcaseWordReader {
    public static Word.Document Open(Word.Application application, string fileName) {
        return application.Documents.Open(
            FileName: fileName, ConfirmConversions: false, ReadOnly: true,
            AddToRecentFiles: false, Revert: false, Visible: false,
            OpenAndRepair: false, NoEncodingDialog: true
        );
    }
}
'@
    $cli = Get-Content -LiteralPath (Join-Path $showcase 'automation/evidence.json') -Encoding UTF8 -Raw | ConvertFrom-Json
    $desktop = Get-Content -LiteralPath (Join-Path $showcase 'desktop/desktop.json') -Encoding UTF8 -Raw | ConvertFrom-Json
    $expected = [ordered]@{
        'automation/direct.docx' = $cli.verified_word_files.'direct.docx'.sha256
        'automation/agent.docx' = $cli.verified_word_files.'agent.docx'.sha256
        'automation/cleaned.docx' = $cli.verified_word_files.'cleaned.docx'.sha256
        'desktop/desktop.docx' = $desktop.export.sha256
        'web-field-notes.docx' = $null
    }
    foreach ($file in $expected.Keys) {
        $path = Join-Path $showcase $file
        $hash = Get-ShowcaseHash $path
        if ($file -ne 'web-field-notes.docx' -and $hash -ne $expected[$file]) {
            throw "Input hash disagrees with producer evidence: $file"
        }
        Confirm-StaticWordPackage $path
        $checks.documents += [ordered]@{
            file = $file
            sha256 = $hash
            producerHash = $expected[$file]
            status = 'NOT_RUN'
        }
    }
    if (@(Get-Process -Name WINWORD -ErrorAction SilentlyContinue).Count -ne 0) {
        throw 'Word was already running. No application was opened or modified.'
    }
    $started = Get-Date
    $word = New-Object -ComObject Word.Application
    $processes = @(Get-Process -Name WINWORD -ErrorAction Stop)
    if ($processes.Count -ne 1 -or $processes[0].StartTime -lt $started -or
        $word.Visible -or $word.Documents.Count -ne 0) {
        throw 'Could not establish ownership of a fresh hidden Word instance.'
    }
    $owned = $true
    $word.Visible = $false
    $word.DisplayAlerts = 0
    $word.AutomationSecurity = 3
    if ([int]$word.AutomationSecurity -ne 3) { throw 'Unable to disable macros for this instance.' }
    $checks.word = [ordered]@{
        version = [string]$word.Version
        build = [string]$word.Build
        isolated = $true
        forceDisableMacros = $true
        addToRecentFiles = $false
        openAndRepair = $false
        linkedContent = 'Rejected before open. Static example.org hyperlinks not followed.'
    }
    foreach ($item in $checks.documents) {
        Read-ShowcaseWordDocument $word $item
    }
    $checks.status = 'PASS'
    foreach ($item in $checks.documents) {
        if ($item.status -ne 'PASS') { $checks.status = 'FAIL' }
    }
} catch {
    $checks.error = $_.Exception.Message.Replace($root, '<repo>')
} finally {
    if ($null -ne $word) {
        try {
            if ($owned -and -not $word.Visible -and $word.Documents.Count -eq 0) {
                [object]$discard = 0
                $word.Quit([ref]$discard)
            }
        } catch {
            $checks.cleanupError = $_.Exception.Message
        } finally {
            [void][Runtime.InteropServices.Marshal]::FinalReleaseComObject($word)
            $word = $null
        }
        [GC]::Collect()
        [GC]::WaitForPendingFinalizers()
        if ($owned) {
            $checks.closed = $processes[0].WaitForExit(20000)
            if (-not $checks.closed) { $checks.status = 'NOT_VERIFIED' }
        }
    }
    [void][IO.Directory]::CreateDirectory((Split-Path -Parent $report))
    [IO.File]::WriteAllText($report, ($checks | ConvertTo-Json -Depth 8) + [Environment]::NewLine, [Text.UTF8Encoding]::new($false))
}
Write-Output ("Word COM {0}: {1} documents, instance closed={2}" -f $checks.status, $checks.documents.Count, $checks.closed)
if ($checks.status -ne 'PASS') { exit 1 }
