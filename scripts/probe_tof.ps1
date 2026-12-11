# probe_tof.ps1 — cari kombinasi argumen Add yang diterima Word (dibuang setelah uji)
param([Parameter(Mandatory = $true)][string]$DocxPath)

$ErrorActionPreference = "Stop"
$word = New-Object -ComObject Word.Application
$word.Visible = $false
$word.DisplayAlerts = 0
$doc = $null
try {
    # buka read-write tapi TIDAK disimpan (Close tanpa save) — uji dimodifikasi
    $doc = $word.Documents.Open($DocxPath, $false, $false)
    $r = $doc.Range(0, 0)

    try { $null = $doc.TablesOfFigures.Add($r, $false, 1, 1, $true, "Gambar", $true, $true, "", $true, $true, $false); "TOF 12 args (penuh)        : OK" }
    catch { "TOF 12 args (penuh)        : FAIL $($_.Exception.Message)" }

    $r2 = $doc.Range(0, 0)
    try { $null = $doc.TablesOfFigures.Add($r2, $false, 1, 1, $true, "Gambar", $true, $true, "", $true, $true); "TOF 11 args (tanpa terakhir): OK" }
    catch { "TOF 11 args (tanpa terakhir): FAIL $($_.Exception.Message)" }

    $r3 = $doc.Range(0, 0)
    try { $null = $doc.TablesOfFigures.Add($r3, $false, 1, 1, $true, "Gambar"); "TOF 6 args (Range..TableID) : OK" }
    catch { "TOF 6 args (Range..TableID) : FAIL $($_.Exception.Message)" }

    $r4 = $doc.Range(0, 0)
    try { $null = $doc.TablesOfFigures.Add($r4); "TOF 1 arg (Range saja)      : OK" }
    catch { "TOF 1 arg (Range saja)      : FAIL $($_.Exception.Message)" }

    $r5 = $doc.Range(0, 0)
    try { $null = $doc.TablesOfContents.Add($r5, $true, 1, 3, $false, "", $true, $true, "", $true, $true); "TOC 11 args (penuh)         : OK" }
    catch { "TOC 11 args (penuh)         : FAIL $($_.Exception.Message)" }

    $r6 = $doc.Range(0, 0)
    try { $null = $doc.TablesOfContents.Add($r6, $true, 1, 3); "TOC 4 args                  : OK" }
    catch { "TOC 4 args                  : FAIL $($_.Exception.Message)" }

    $doc.Close($false)     # BUANG semua uji
    $doc = $null
}
finally {
    if ($doc -ne $null) { try { $doc.Close($false) } catch {} }
    $word.Quit()
    [System.Runtime.InteropServices.Marshal]::ReleaseComObject($word) | Out-Null
}
