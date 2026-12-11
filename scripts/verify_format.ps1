# verify_format.ps1 — verifikasi read-only hasil transform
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
    $doc = $word.Documents.Open($DocxPath, $false, $true)
    $doc.Repaginate()

    Write-Output ("total halaman fisik: {0}" -f $doc.ComputeStatistics(2))
    Check "jumlah section" ($doc.Sections.Count -eq 6) "=$($doc.Sections.Count)"

    # ---- struktur section ----
    for ($i = 1; $i -le 6; $i++) {
        $s = $doc.Sections.Item($i)
        $df = $s.PageSetup.DifferentFirstPageHeaderFooter
        $oe = $s.PageSetup.OddAndEvenPagesHeaderFooter
        $h1 = $s.Headers.Item(1); $f1 = $s.Footers.Item(1)
        $h2 = $s.Headers.Item(2); $f2 = $s.Footers.Item(2)
        $ns = $f1.PageNumbers.NumberStyle
        $rs = $f1.PageNumbers.RestartNumberingAtSection
        $st = $f1.PageNumbers.StartingNumber
        Write-Output ("sec#{0}: diffFirst={1} oddEven={2} numStyle={3} restart={4} start={5}" -f `
            $i, $df, $oe, $ns, $rs, $st)
        Write-Output ("       H1(link={0},al={1},f={2}) F1(link={3},al={4},f={5}) H2(ex={6},link={7},f={8}) F2(ex={9},link={10},al={11},f={12})" -f `
            $h1.LinkToPrevious, $h1.Range.ParagraphFormat.Alignment, $h1.Range.Fields.Count, `
            $f1.LinkToPrevious, $f1.Range.ParagraphFormat.Alignment, $f1.Range.Fields.Count, `
            $h2.Exists, $h2.LinkToPrevious, $h2.Range.Fields.Count, `
            $f2.Exists, $f2.LinkToPrevious, $f2.Range.ParagraphFormat.Alignment, $f2.Range.Fields.Count)
        if ($i -eq 2) {
            Check "S2 romawi" ($ns -eq 2) "style=$ns"
            Check "S2 restart i" ($rs -eq $true -and $st -eq 1) "restart=$rs start=$st"
            Check "S2 footer ada nomor" ($f1.Range.Fields.Count -ge 1) "f=$($f1.Range.Fields.Count)"
            Check "S2 footer tengah" ($f1.Range.ParagraphFormat.Alignment -eq 1) "al=$($f1.Range.ParagraphFormat.Alignment)"
        }
        if ($i -ge 3) {
            Check "sec#$i diffFirst" ($df -eq -1) "=$df"
            Check "sec#$i arabic" ($ns -eq 0) "style=$ns"
            if ($i -eq 3) { Check "S3 restart 1" ($rs -eq $true -and $st -eq 1) "restart=$rs start=$st" }
            else { Check "sec#$i lanjut" ($rs -eq $false) "restart=$rs" }
            Check "sec#$i header utama kanan+PAGE" ($h1.Range.Fields.Count -ge 1 -and $h1.Range.ParagraphFormat.Alignment -eq 2) "al=$($h1.Range.ParagraphFormat.Alignment) f=$($h1.Range.Fields.Count)"
            Check "sec#$i footer utama kosong" ($f1.Range.Fields.Count -eq 0 -and $f1.Range.Text.Trim() -eq "") "f=$($f1.Range.Fields.Count)"
            Check "sec#$i header pertama kosong" ($h2.Range.Fields.Count -eq 0) "f=$($h2.Range.Fields.Count)"
            Check "sec#$i footer pertama tengah+PAGE" ($f2.Range.Fields.Count -ge 1 -and $f2.Range.ParagraphFormat.Alignment -eq 1) "al=$($f2.Range.ParagraphFormat.Alignment) f=$($f2.Range.Fields.Count)"
        }
    }

    # ---- heading: gaya, penomoran, halaman ----
    Write-Output "---- heading ----"
    $want = @(
        @("Business Understanding", "Heading 1", "I.", 1),
        @("Data Understanding", "Heading 1", "II.", 5),
        @("Data Preparation", "Heading 1", "III.", 18),
        @("Sumber Referensi", "Heading 1", "IV.", 24)
    )
    $pBu = -1
    foreach ($w in $want) {
        $bt = $w[0]
        foreach ($p in $doc.Paragraphs) {
            if ($p.Range.Tables.Count -ne 0) { continue }
            if ((($p.Range.Text -replace "[`r`a`v`f]", "").Trim()) -eq $bt) {
                $sn = $p.Style.NameLocal
                $ls = $p.Range.ListFormat.ListString
                $pg = $p.Range.Information(1)   # halaman fisik
                $sec = $p.Range.Information(2)
                if ($bt -eq "Business Understanding") { $pBu = $pg }
                $disp = $pg - $pBu + 1
                Check "heading '$bt'" ($sn -eq $w[1] -and $ls -eq $w[2] -and $disp -eq $w[3]) `
                    "style=$sn list='$ls' tampil=hal.$disp (harus $($w[3]))"
                break
            }
        }
    }
    # contoh subbab: teks literal & halaman
    foreach ($w in @(@("1.1 Latar Belakang Masalah", 1), @("3.3 Data Issue", 20))) {
        foreach ($p in $doc.Paragraphs) {
            if ($p.Range.Tables.Count -ne 0) { continue }
            if ((($p.Range.Text -replace "[`r`a`v`f]", "").Trim()) -eq $w[0]) {
                $disp = $p.Range.Information(1) - $pBu + 1
                Check "subbab '$($w[0])'" ($disp -eq $w[1]) "hal.$disp (harus $($w[1]))"
                break
            }
        }
    }

    # ---- SEQ: semua di paragraf caption, section 3-6, terpusat ----
    Write-Output "---- field SEQ ----"
    $seqOk = 0; $seqBad = 0
    foreach ($fld in $doc.Fields) {
        if ($fld.Code.Text -match '^\s*SEQ\s+(Tabel|Gambar)') {
            $pp = $fld.Code.Paragraphs.Item(1)
            $t = ($pp.Range.Text -replace "[`r`a`v`f]", "").Trim()
            $sec = $fld.Code.Information(2)
            $al = $pp.Range.ParagraphFormat.Alignment
            if ($sec -ge 3 -and $al -eq 1 -and $t -match '^(Tabel|Gambar) \d') { $seqOk++ }
            else { $seqBad++; Write-Output ("  [SISIR] sec={0} al={1} '{2}'" -f $sec, $al, $t.Substring(0, [Math]::Min(60, $t.Length))) }
        }
    }
    Check "SEQ dalam caption" ($seqOk -eq 18 -and $seqBad -eq 0) "ok=$seqOk bad=$seqBad"

    # ---- TOC / TOF ----
    Write-Output "---- TOC/TOF ----"
    $toc = $doc.TablesOfContents.Item(1)
    $tocLines = ($toc.Range.Text -split "`r" | Where-Object { $_.Trim() -ne "" }).Count
    Check "TOC entri" ($tocLines -eq 15) "=$tocLines"
    Check "TOC hyperlink" ($toc.Range.Hyperlinks.Count -gt 0) "=$($toc.Range.Hyperlinks.Count)"
    $nTof = 0
    foreach ($fld in $doc.Fields) {
        if ($fld.Code.Text -match '\\c\s+"(Tabel|Gambar)"') {
            $nTof++
            $lab = $Matches[1]
            $lines = ($fld.Result.Text -split "`r" | Where-Object { $_.Trim() -ne "" }).Count
            $wantN = 8; if ($lab -eq "Gambar") { $wantN = 10 }
            Check "TOF $lab" ($lines -eq $wantN) "entri=$lines (harus $wantN)"
            Check "TOF $lab kode" ($fld.Code.Text -match '\\h' -and $fld.Code.Text -match '\\z') $fld.Code.Text.Trim()
        }
    }
    Check "jumlah TOF" ($nTof -eq 2) "=$nTof"

    # ---- caption: font konsisten ----
    $capChecked = 0; $capFontOk = 0
    foreach ($p in $doc.Paragraphs) {
        if ($p.Range.Tables.Count -ne 0) { continue }
        $t = ($p.Range.Text -replace "[`r`a`v`f]", "").Trim()
        if ($t -notmatch '^(Tabel|Gambar) \d') { continue }
        if ($p.Range.ParagraphFormat.Alignment -ne 1) { continue }
        $capChecked++
        if ($p.Range.Font.Name -like "Times New Roman*" -and $p.Range.Font.Size -eq 12) { $capFontOk++ }
    }
    Check "font caption" ($capChecked -ge 18 -and $capFontOk -eq $capChecked) "ok=$capFontOk/$capChecked"

    Write-Output ""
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
