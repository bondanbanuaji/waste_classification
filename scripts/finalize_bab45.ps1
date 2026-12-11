# finalize_bab45.ps1 — section break untuk Bab IV/V + header/footer + update field
# Dijalankan SETELAH _insert_bab45.py.
param([Parameter(Mandatory = $true)][string]$DocxPath)

$ErrorActionPreference = "Stop"
$word = New-Object -ComObject Word.Application
$word.Visible = $false
$word.DisplayAlerts = 0
$doc = $null

function Clear-Hf($hf) {
    $rng = $hf.Range
    $end = $rng.End - 1
    if ($end -gt $rng.Start) { $rng.End = $end; $rng.Text = "" }
}

try {
    $doc = $word.Documents.Open($DocxPath, $false, $false)
    $doc.Repaginate()

    # --- section break (Next Page) sebelum Evaluation, lalu Modeling (urutan mundur) ---
    foreach ($bt in @("Evaluation", "Modeling")) {
        $found = $null
        foreach ($p in $doc.Paragraphs) {
            if ($p.Range.Tables.Count -ne 0) { continue }
            if ((($p.Range.Text -replace "[`r`a`v`f]", "").Trim()) -eq $bt) { $found = $p; break }
        }
        if ($null -eq $found) { throw "heading '$bt' tidak ditemukan" }
        $r = $doc.Range($found.Range.Start, $found.Range.Start)
        $r.InsertBreak(2)
        Write-Output "[OK] section break sebelum '$bt'"
    }
    if ($doc.Sections.Count -ne 8) { throw "section = $($doc.Sections.Count) (harus 8)" }
    Write-Output "[OK] 8 section (Bab IV & V masing-masing section tersendiri)"

    # --- konfigurasi section 6 (Modeling) & 7 (Evaluation) mengikuti section 5 (Bab III) ---
    for ($i = 6; $i -le 7; $i++) {
        $s = $doc.Sections.Item($i)
        $s.PageSetup.OddAndEvenPagesHeaderFooter = 0

        $hh = $s.Headers.Item(1)
        try { $hh.LinkToPrevious = $false } catch {}
        Clear-Hf $hh
        $fr = $hh.Range.Duplicate
        $fr.Collapse(1)
        $null = $fr.Fields.Add($fr, 33)          # wdFieldPage
        $hh.Range.ParagraphFormat.Alignment = 2  # kanan

        $ff = $s.Footers.Item(1)
        try { $ff.LinkToPrevious = $false } catch {}
        Clear-Hf $ff

        $hf1 = $s.Headers.Item(2)
        try { $hf1.LinkToPrevious = $false } catch {}
        Clear-Hf $hf1

        $ff1 = $s.Footers.Item(2)
        try { $ff1.LinkToPrevious = $false } catch {}
        Clear-Hf $ff1
        $fr1 = $ff1.Range.Duplicate
        $fr1.Collapse(1)
        $null = $fr1.Fields.Add($fr1, 33)
        $ff1.Range.ParagraphFormat.Alignment = 1  # tengah

        # set TERAKHIR (PageNumbers.Add/Field.Add dapat mereset different-first)
        $s.PageSetup.DifferentFirstPageHeaderFooter = -1

        $pn = $ff.PageNumbers
        $pn.NumberStyle = 0                       # arab
        $pn.RestartNumberingAtSection = $false    # lanjut dari Bab III
        Write-Output "[OK] sec#${i}: Arab lanjut, first=bawah tengah, other=atas kanan"
    }

    # --- update field: TOC + seluruh TOF + SEQ, dua pass agar nomor stabil ---
    $doc.Repaginate()
    $null = $doc.Fields.Update()
    for ($i = 1; $i -le $doc.TablesOfContents.Count; $i++) {
        $doc.TablesOfContents.Item($i).Update() | Out-Null
    }
    $doc.Repaginate()
    $null = $doc.Fields.Update()
    for ($i = 1; $i -le $doc.TablesOfContents.Count; $i++) {
        $doc.TablesOfContents.Item($i).Update() | Out-Null
    }
    for ($i = 1; $i -le $doc.TablesOfFigures.Count; $i++) {
        $doc.TablesOfFigures.Item($i).Update() | Out-Null
    }
    $doc.Save()

    Write-Output ""
    Write-Output "========== RINGKASAN =========="
    Write-Output ("pages={0} sections={1} toc={2} tof={3}" -f `
        $doc.ComputeStatistics(2), $doc.Sections.Count, `
        $doc.TablesOfContents.Count, $doc.TablesOfFigures.Count)
    Write-Output "--- TOC ---"
    foreach ($line in ($doc.TablesOfContents.Item(1).Range.Text -split "`r")) {
        if ($line.Trim()) { Write-Output ("  " + $line) }
    }
    Write-Output "--- field TOC \c (TOF) ---"
    foreach ($fld in $doc.Fields) {
        if ($fld.Code.Text -match '\\c\s+"(Tabel|Gambar)') {
            $n = ($fld.Result.Text -split "`r" | Where-Object { $_.Trim() -ne "" }).Count
            Write-Output ("  " + $fld.Code.Text.Trim() + " -> $n entri")
        }
    }
    Write-Output "--- SEQ ---"
    $seq = 0
    foreach ($fld in $doc.Fields) {
        if ($fld.Code.Text -match '^\s*SEQ\s+(Tabel|Gambar)') { $seq++ }
    }
    Write-Output "  jumlah SEQ = $seq"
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
