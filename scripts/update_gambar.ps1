# update_gambar.ps1 — update HANYA field Daftar Gambar (TOC \c "Gambar")
# Tidak menyentuh Daftar Isi, Daftar Tabel, maupun konten lain.
param([Parameter(Mandatory = $true)][string]$DocxPath)

$ErrorActionPreference = "Stop"
$word = New-Object -ComObject Word.Application
$word.Visible = $false
$word.DisplayAlerts = 0
$doc = $null
try {
    $doc = $word.Documents.Open($DocxPath, $false, $false)
    $doc.Repaginate()

    # posisi aktual tiap caption Gambar (nomor halaman tampil, arab mulai 1 di Bab I)
    $pBu = -1
    foreach ($p in $doc.Paragraphs) {
        if ($p.Range.Tables.Count -ne 0) { continue }
        if ((($p.Range.Text -replace "[`r`a`v`f]", "").Trim()) -eq "Business Understanding") { $pBu = $p.Range.Information(1); break }
    }
    Write-Output "--- posisi aktual caption ---"
    foreach ($p in $doc.Paragraphs) {
        if ($p.Range.Tables.Count -ne 0) { continue }
        $t = ($p.Range.Text -replace "[`r`a`v`f]", "").Trim()
        if ($t -match '^Gambar \d+\.\d+ ' -and $p.Range.ParagraphFormat.Alignment -eq 1) {
            $disp = $p.Range.Information(1) - $pBu + 1
            Write-Output ("  {0}  -> hal. {1}" -f ($t -split '  ')[0], $disp)
        }
    }

    $target = $null
    foreach ($fld in $doc.Fields) {
        if ($fld.Code.Text -match '\\c\s+"Gambar"') { $target = $fld; break }
    }
    if ($null -eq $target) { throw "field Daftar Gambar (TOC \c Gambar) tidak ditemukan" }

    Write-Output "--- daftar gambar SEBELUM ---"
    foreach ($line in ($target.Result.Text -split "`r")) { if ($line.Trim()) { Write-Output ("  " + $line) } }

    $null = $target.Update()      # update entire table: entri + nomor + hyperlink
    $doc.Repaginate()
    $null = $target.Update()      # pass kedua agar nomor stabil terhadap paginasi akhir

    Write-Output "--- daftar gambar SESUDAH ---"
    foreach ($line in ($target.Result.Text -split "`r")) { if ($line.Trim()) { Write-Output ("  " + $line) } }

    $doc.Save()
    Write-Output "[OK] hanya field Daftar Gambar yang diperbarui & disimpan"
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
