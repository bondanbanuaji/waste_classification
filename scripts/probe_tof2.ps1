# probe_tof2.ps1 — isolasi posisi argumen bermasalah pada TablesOfFigures.Add
param([Parameter(Mandatory = $true)][string]$DocxPath)

$ErrorActionPreference = "Stop"
$word = New-Object -ComObject Word.Application
$word.Visible = $false
$word.DisplayAlerts = 0
$doc = $null
try {
    $doc = $word.Documents.Open($DocxPath, $false, $false)

    $cases = @(
        @("TOF(Range, `$false)          ", { param($r) $doc.TablesOfFigures.Add($r, $false) }),
        @("TOF(Range, `$true)           ", { param($r) $doc.TablesOfFigures.Add($r, $true) }),
        @("TOF(Range, 'Gambar')         ", { param($r) $doc.TablesOfFigures.Add($r, "Gambar") }),
        @("TOF(Range, `$false, 1)       ", { param($r) $doc.TablesOfFigures.Add($r, $false, 1) }),
        @("TOF(Range, `$false, 1, 1)    ", { param($r) $doc.TablesOfFigures.Add($r, $false, 1, 1) }),
        @("TOF(Range, 1, 1)             ", { param($r) $doc.TablesOfFigures.Add($r, 1, 1) }),
        @("TOC(Range, `$false)          ", { param($r) $doc.TablesOfContents.Add($r, $false) })
    )
    foreach ($c in $cases) {
        $label = $c[0]; $fn = $c[1]
        $r = $doc.Range(0, 0)
        try { $null = & $fn $r; "$label : OK" }
        catch { "$label : FAIL $($_.Exception.Message)" }
    }

    $doc.Close($false)
    $doc = $null
}
finally {
    if ($doc -ne $null) { try { $doc.Close($false) } catch {} }
    $word.Quit()
    [System.Runtime.InteropServices.Marshal]::ReleaseComObject($word) | Out-Null
}
