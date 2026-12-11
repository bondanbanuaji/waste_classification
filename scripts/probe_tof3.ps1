# probe_tof3.ps1 — pinpoint argumen bermasalah (posisi 5/6) pada Add TOF/TOC
param([Parameter(Mandatory = $true)][string]$DocxPath)

$ErrorActionPreference = "Stop"
$word = New-Object -ComObject Word.Application
$word.Visible = $false
$word.DisplayAlerts = 0
$doc = $null
try {
    $doc = $word.Documents.Open($DocxPath, $false, $false)

    $cases = @(
        @("TOF($false,1,1,`$true)            ", { param($r) $doc.TablesOfFigures.Add($r, $false, 1, 1, $true) }),
        @("TOF($false,1,1,`$false)           ", { param($r) $doc.TablesOfFigures.Add($r, $false, 1, 1, $false) }),
        @("TOF($false,1,1,`$true,'')         ", { param($r) $doc.TablesOfFigures.Add($r, $false, 1, 1, $true, "") }),
        @("TOF($false,1,1,`$false,'Gambar')  ", { param($r) $doc.TablesOfFigures.Add($r, $false, 1, 1, $false, "Gambar") }),
        @("TOC(`$true,1,3,`$true,'Gambar')   ", { param($r) $doc.TablesOfContents.Add($r, $true, 1, 3, $true, "Gambar") }),
        @("TOC(`$true,1,3,`$false,'Gambar')  ", { param($r) $doc.TablesOfContents.Add($r, $true, 1, 3, $false, "Gambar") }),
        @("TOF($false,1,1,`$true,'Gambar',`$true)", { param($r) $doc.TablesOfFigures.Add($r, $false, 1, 1, $true, "Gambar", $true) })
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
