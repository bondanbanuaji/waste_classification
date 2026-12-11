# _report_daftar.ps1 — Laporan verifikasi: cocokkan setiap entri DAFTAR ISI/TABEL/GAMBAR
# dengan halaman aktual hasil repaginasi Word (read-only, tanpa menyimpan).
param([Parameter(Mandatory=$true)][string]$DocxPath)

$ErrorActionPreference = "Stop"
$word = New-Object -ComObject Word.Application
$word.Visible = $false
$word.DisplayAlerts = 0
try {
    $doc = $word.Documents.Open($DocxPath, $false, $true)
    $doc.Repaginate()

    # --- peta: teks judul/caption -> halaman aktual ---
    $map = @{}
    $want = @{}
    foreach ($h in @("Business Understanding", "Data Understanding", "Data Preparation",
                     "Modeling", "Evaluation", "Deployment")) { $want[$h] = $true }

    foreach ($p in $doc.Paragraphs) {
        $t = ($p.Range.Text -replace "[`r`a`v`f]", "").Trim()
        if ($t.Length -eq 0) { continue }
        $isCaption = ($t -match "^(Tabel|Gambar) \d+(\.\d+)? ")
        if ($want.ContainsKey($t) -or $isCaption) {
            if (-not $map.ContainsKey($t)) {
                $map[$t] = $p.Range.Information(1)
            }
        }
    }
    Write-Output ("[MAP] " + $map.Count + " judul/caption terpetakan")

    # --- bandingkan setiap entri daftar ---
    $ok = 0; $bad = 0; $skip = 0
    foreach ($p in $doc.Paragraphs) {
        $full = $p.Range.Text
        if ($full -notmatch "`t") { continue }
        $clean = ($full -replace "[`r`a`v`f]", "").Trim()
        $parts = $clean -split "`t"
        $key = $null
        if ($parts.Count -ge 3 -and $parts[0] -match "^(I|II|III|IV|V|VI)\.$") {
            $key = $parts[1]
        }
        elseif ($parts[0] -match "^(Tabel|Gambar) \d+(\.\d+)? ") {
            $key = $parts[0]
        }
        if (-not $key) {
            $skip++
            Write-Output ("[SKIP] bukan entri daftar: " + $clean.Substring(0, [Math]::Min(50, $clean.Length)))
            continue
        }
        if (-not $map.ContainsKey($key)) {
            $bad++
            Write-Output ("[BROKEN] kunci tidak ditemukan: " + $key)
            continue
        }
        $tail = $parts[$parts.Count - 1]
        $actual = [string]$map[$key]
        if ($tail -eq $actual) { $ok++ }
        else {
            $bad++
            Write-Output ("[MISMATCH] " + $key + " | entri=" + $tail + " | aktual=" + $actual)
        }
    }
    Write-Output ("[RINGKASAN] cocok=" + $ok + " | rusak/salah=" + $bad + " | dilewati(non-daftar)=" + $skip)
    $doc.Close($false)
}
finally {
    $word.Quit()
    [System.Runtime.InteropServices.Marshal]::ReleaseComObject($word) | Out-Null
}
