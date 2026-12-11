# probe_cast.ps1 — diagnostik: tipe nilai capture & assignment per properti
param([Parameter(Mandatory = $true)][string]$DocxPath)

$ErrorActionPreference = "Stop"
$word = New-Object -ComObject Word.Application
$word.Visible = $false
$word.DisplayAlerts = 0
$doc = $null
try {
    $doc = $word.Documents.Open($DocxPath, $false, $true)
    $doc.Repaginate()
    foreach ($p in $doc.Paragraphs) {
        if ($p.Range.Tables.Count -ne 0) { continue }
        $t = ($p.Range.Text -replace "[`r`a`v`f]", "").Trim()
        if ($t -ne "DAFTAR ISI") { continue }
        $pf = $p.Range.ParagraphFormat
        $f = $p.Range.Font
        $props = @{
            Name = $f.Name; Size = $f.Size; Bold = $f.Bold; Italic = $f.Italic
            Color = $f.Color; Underline = $f.Underline
            Alignment = $pf.Alignment; SpaceBefore = $pf.SpaceBefore
            SpaceAfter = $pf.SpaceAfter; LineSpacing = $pf.LineSpacing
            LineSpacingRule = $pf.LineSpacingRule; KeepWithNext = $pf.KeepWithNext
            KeepTogether = $pf.KeepTogether; PageBreakBefore = $pf.PageBreakBefore
            WidowControl = $pf.WidowControl; LeftIndent = $pf.LeftIndent
            RightIndent = $pf.RightIndent; FirstLineIndent = $pf.FirstLineIndent
        }
        foreach ($k in $props.Keys) {
            $v = $props[$k]
            $tn = if ($null -eq $v) { "NULL" } else { $v.GetType().Name }
            Write-Output ("  {0,-18} type={1,-10} val={2}" -f $k, $tn, $v)
        }
        # coba assign ulang ke properti yang sama
        Write-Output "--- coba assign ulang ---"
        foreach ($k in @("SpaceBefore", "SpaceAfter", "LineSpacing", "LineSpacingRule",
                         "Alignment", "KeepWithNext", "WidowControl", "LeftIndent",
                         "FirstLineIndent", "PageBreakBefore", "KeepTogether")) {
            $v = $props[$k]
            try {
                $pf.$k = $v
                Write-Output ("  {0,-18} OK" -f $k)
            } catch {
                Write-Output ("  {0,-18} FAIL: {1}" -f $k, $_.Exception.Message)
            }
        }
        foreach ($k in @("Name", "Size", "Bold", "Italic", "Color", "Underline")) {
            $v = $props[$k]
            try {
                $f.$k = $v
                Write-Output ("  font.{0,-15} OK" -f $k)
            } catch {
                Write-Output ("  font.{0,-15} FAIL: {1}" -f $k, $_.Exception.Message)
            }
        }
        break
    }
    $doc.Close($false)
    $doc = $null
} finally {
    if ($doc -ne $null) { try { $doc.Close($false) } catch {} }
    $word.Quit()
    [System.Runtime.InteropServices.Marshal]::ReleaseComObject($word) | Out-Null
}
