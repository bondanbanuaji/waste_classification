# update_pages.ps1 — Perbarui nomor halaman pada DAFTAR ISI / TABEL / GAMBAR
# dengan membaca halaman aktual dari MS Word (pagination nyata).
# Dipanggil: powershell -ExecutionPolicy Bypass -File update_pages.ps1 <path.docx>

param(
    [Parameter(Mandatory = $true)][string]$DocxPath
)

$ErrorActionPreference = "Stop"
$word = New-Object -ComObject Word.Application
$word.Visible = $false
$word.DisplayAlerts = 0

try {
    $doc = $word.Documents.Open($DocxPath, $false, $false)
    $doc.Repaginate()

    # --- 1. Bangun peta: teks paragraf (heading & caption) -> nomor halaman ---
    $map = @{}
    $want = @{}
    foreach ($h in @(
        "Business Understanding", "Data Understanding", "Data Preparation",
        "Modeling", "Evaluation", "Deployment"
    )) { $want[$h] = $true }

    foreach ($p in $doc.Paragraphs) {
        $t = $p.Range.Text -replace "[`r`a`v`f]", ""
        $t = $t.Trim()
        if ($t.Length -eq 0) { continue }
        $isCaption = ($t -match "^(Tabel|Gambar) \d+(\.\d+)? ")
        if ($want.ContainsKey($t) -or $isCaption) {
            if (-not $map.ContainsKey($t)) {
                $page = $p.Range.Information(1)   # wdActiveEndAdjustedPageNumber
                $map[$t] = $page
            }
        }
    }
    Write-Output ("[MAP] " + $map.Count + " judul/caption terpetakan")

    # --- 2. Perbarui nomor pada setiap entri daftar (paragraf ber-tab) ---
    $updated = 0
    $skipped = 0
    foreach ($p in $doc.Paragraphs) {
        $full = $p.Range.Text
        if ($full -notmatch "`t") { continue }

        $clean = $full -replace "[`r`a`v`f]", ""
        $parts = $clean -split "`t"
        $key = $null
        if ($parts.Count -ge 3 -and $parts[0] -match "^(I|II|III|IV|V|VI)\.$") {
            $key = $parts[1]
        }
        elseif ($parts[0] -match "^(Tabel|Gambar) \d+(\.\d+)? ") {
            $key = $parts[0]
        }
        if (-not $key -or -not $map.ContainsKey($key)) { $skipped++; continue }

        $page = [string]$map[$key]
        $lastTab = $full.LastIndexOf("`t")
        $tail = $full.Substring($lastTab + 1)
        $tailDigits = ($tail -replace "[^0-9]", "")
        if ($tailDigits.Length -eq 0) { $skipped++; continue }
        # hanya ganti bila berbeda (hemat operasi)
        if ($tailDigits -eq $page) { continue }

        $start = $p.Range.Start + $lastTab + 1
        $end = $start + $tailDigits.Length
        $rng = $doc.Range($start, $end)
        $rng.Text = $page
        $updated++
    }

    $doc.Save()
    Write-Output "[DONE] entri diperbarui: $updated | dilewati: $skipped"
    $doc.Close($false)
}
finally {
    $word.Quit()
    [System.Runtime.InteropServices.Marshal]::ReleaseComObject($word) | Out-Null
}
