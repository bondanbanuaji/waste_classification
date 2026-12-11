# fix_final.ps1 — perbaiki alignment header/footer + recheck SEQ via range paragraf
param([Parameter(Mandatory = $true)][string]$DocxPath)

$ErrorActionPreference = "Stop"
$word = New-Object -ComObject Word.Application
$word.Visible = $false
$word.DisplayAlerts = 0
$doc = $null
$fail = 0
function Check([string]$label, [bool]$cond, [string]$detail) {
    if ($cond) { Write-Output ("[PASS] {0} {1}" -f $label, $detail) }
    else { Write-Output ("[FAIL] {0} {1}" -f $label, $detail); $script:fail++ }
}
try {
    $doc = $word.Documents.Open($DocxPath, $false, $false)

    # S2 footer: tengah
    $f2s = $doc.Sections.Item(2).Footers.Item(1)
    $f2s.Range.ParagraphFormat.Alignment = 1
    Check "S2 footer tengah" ($f2s.Range.ParagraphFormat.Alignment -eq 1) "al=$($f2s.Range.ParagraphFormat.Alignment)"

    # S3-S6 header utama: kanan
    for ($i = 3; $i -le 6; $i++) {
        $hh = $doc.Sections.Item($i).Headers.Item(1)
        $hh.Range.ParagraphFormat.Alignment = 2
        Check "sec#$i header utama kanan" ($hh.Range.ParagraphFormat.Alignment -eq 2) "al=$($hh.Range.ParagraphFormat.Alignment)"
    }

    # recheck SEQ: section via PARAGRAF (bukan Code.Information)
    $seqOk = 0; $seqBad = 0
    foreach ($fld in $doc.Fields) {
        if ($fld.Code.Text -match '^\s*SEQ\s+(Tabel|Gambar)') {
            $pp = $fld.Code.Paragraphs.Item(1)
            $t = ($pp.Range.Text -replace "[`r`a`v`f]", "").Trim()
            $tClean = $t -replace 'SEQ\s+(Tabel|Gambar)(\s+\\r\s+1)?', ''
            $sec = $pp.Range.Information(2)
            $pg = $pp.Range.Information(1)
            $al = $pp.Range.ParagraphFormat.Alignment
            if ($sec -ge 3 -and $al -eq 1 -and $tClean -match '^(Tabel|Gambar)\s*\d') { $seqOk++ }
            else {
                $seqBad++
                Write-Output ("  [SISIR] sec={0} pg={1} al={2} '{3}'" -f $sec, $pg, $al, $t.Substring(0, [Math]::Min(70, $t.Length)))
            }
        }
    }
    Check "SEQ dalam caption" ($seqOk -eq 18 -and $seqBad -eq 0) "ok=$seqOk bad=$seqBad"

    $doc.Save()
    Write-Output ("halaman: {0}" -f $doc.ComputeStatistics(2))
    if ($fail -eq 0) { Write-Output "=== SEMUA PASS ===" } else { Write-Output "=== FAIL: $fail ===" }
    $doc.Close($false)
    $doc = $null
}
catch {
    Write-Output "[GAGAL] $($_.Exception.Message)"
    if ($doc -ne $null) { try { $doc.Close($false) } catch {} }
    throw
}
finally {
    $word.Quit()
    [System.Runtime.InteropServices.Marshal]::ReleaseComObject($word) | Out-Null
}
