# inspect_word.ps1 — Inspeksi runtime MS Word (read-only) PCD_Kelompok1_Revisi1.docx
# Dump: ListString heading, section & page setup, header/footer, API PageNumbers,
# tabel/gambar, paragraf tab (entri daftar), caption terpusat, gaya dipakai.
param([Parameter(Mandatory = $true)][string]$DocxPath)

$ErrorActionPreference = "Stop"
$word = New-Object -ComObject Word.Application
$word.Visible = $false
$word.DisplayAlerts = 0

try {
    $doc = $word.Documents.Open($DocxPath, $false, $true)
    $doc.Repaginate()

    Write-Output "========== A. HEADING / SUBHEADING (ListString + halaman) =========="
    $heads = @(
        "Business Understanding", "Latar Belakang Masalah", "Tujuan", "Solusi", "Pengguna",
        "Data Understanding", "2.1 Sumber Data", "2.2 Deskripsi Data", "2.3 Explore Data",
        "2.4 Kualitas Data", "Data Preparation", "3.1 Pemilihan Data", "3.2 Data Preprocessing",
        "3.3 Data Issue", "Sumber Referensi",
        "DAFTAR ISI", "DAFTAR TABEL", "DAFTAR GAMBAR"
    )
    foreach ($p in $doc.Paragraphs) {
        $t = ($p.Range.Text -replace "[`r`a`v`f]", "").Trim()
        if ($heads -contains $t) {
            $ls = $p.Range.ListFormat.ListString
            $pgAdj = $p.Range.Information(1)
            $pgPhys = $p.Range.Information(3)
            $sec = $p.Range.Information(2)
            $sty = ""
            try { $sty = $p.Style.NameLocal } catch { $sty = "?" }
            Write-Output ("  {0,-24} list={1,-6} sec={2} pgAdj={3} pgPhys={4} style={5}" -f $t, $ls, $sec, $pgAdj, $pgPhys, $sty)
        }
    }

    Write-Output ""
    Write-Output "========== B. SECTIONS =========="
    Write-Output ("  jumlah section: {0}" -f $doc.Sections.Count)
    for ($i = 1; $i -le $doc.Sections.Count; $i++) {
        $s = $doc.Sections.Item($i)
        $start = $s.Range.Start
        $firstP = $s.Range.Paragraphs.Item(1)
        $ft = ($firstP.Range.Text -replace "[`r`a`v`f]", "").Trim()
        if ($ft.Length -gt 40) { $ft = $ft.Substring(0, 40) }
        $ps = $s.PageSetup
        Write-Output ("  sec#{0} start={1} '{2}'" -f $i, $start, $ft)
        Write-Output ("       DifferentFirst={0} OddEven={1} SectionStart={2}" -f `
            $ps.DifferentFirstPageHeaderFooter, $ps.OddAndEvenPagesHeaderFooter, $ps.SectionStart)
        foreach ($hfIdx in @(1, 2, 3)) {
            $hfName = @{ 1 = "primary"; 2 = "first"; 3 = "even" }[$hfIdx]
            $h = $s.Headers.Item($hfIdx)
            $f = $s.Footers.Item($hfIdx)
            $hTxt = ($h.Range.Text -replace "[`r`a`v`f]", "").Trim()
            $fTxt = ($f.Range.Text -replace "[`r`a`v`f]", "").Trim()
            $fAl = "n/a"; try { $fAl = $f.Range.ParagraphFormat.Alignment } catch {}
            $hAl = "n/a"; try { $hAl = $h.Range.ParagraphFormat.Alignment } catch {}
            Write-Output ("       [{0}] H exist={1} link={2} al={3} txt='{4}'" -f $hfName, $h.Exists, $h.LinkToPrevious, $hAl, $hTxt)
            Write-Output ("       [{0}] F exist={1} link={2} al={3} txt='{4}'" -f $hfName, $f.Exists, $f.LinkToPrevious, $fAl, $fTxt)
        }
    }

    Write-Output ""
    Write-Output "========== C. API PageNumbers (Get-Member) =========="
    $s1 = $doc.Sections.Item(1)
    $pn = $s1.Footers.Item(1).PageNumbers
    try {
        $props = Get-Member -InputObject $pn -MemberType Property | ForEach-Object { $_.Name }
        Write-Output ("  PageNumbers props: " + ($props -join ", "))
    } catch {
        Write-Output ("  Get-Member gagal: " + $_.Exception.Message)
    }
    for ($i = 1; $i -le $doc.Sections.Count; $i++) {
        $s = $doc.Sections.Item($i)
        foreach ($hfIdx in @(1, 2)) {
            $pn = $s.Headers.Item($hfIdx).PageNumbers
            $pnf = $s.Footers.Item($hfIdx).PageNumbers
            try {
                Write-Output ("  sec#{0} HF{1}: H{{n={2},restart={3},start={4}}} F{{n={5},restart={6},start={7}}}" -f `
                    $i, $hfIdx, $pn.NumberStyle, $pn.RestartNumberingAtSection, $pn.StartingNumber, `
                    $pnf.NumberStyle, $pnf.RestartNumberingAtSection, $pnf.StartingNumber)
            } catch {
                Write-Output ("  sec#{0} HF{1}: ERR {2}" -f $i, $hfIdx, $_.Exception.Message)
            }
        }
    }

    Write-Output ""
    Write-Output "========== D. GAYA (Normal / Heading / TOC / Caption) =========="
    foreach ($n in @("Normal", "Heading 1", "Heading 2", "Heading 3", "Caption", "TOC Heading", "TOC 1", "TOC 2", "TOC 3")) {
        try {
            $st = $doc.Styles.Item($n)
            $f = $st.Font
            $pf = $st.ParagraphFormat
            Write-Output ("  {0,-12} font={1} sz={2} bold={3} color={4} italic={5} jc={6} before={7} after={8}" -f `
                $n, $f.Name, $f.Size, $f.Bold, $f.Color, $f.Italic, $pf.Alignment, $pf.SpaceBefore, $pf.SpaceAfter)
        } catch {
            Write-Output ("  {0,-12} TIDAK ADA ({1})" -f $n, $_.Exception.Message)
        }
    }

    Write-Output ""
    Write-Output "========== E. TABEL & GAMBAR =========="
    Write-Output ("  doc.Tables: {0} | InlineShapes: {1} | Shapes: {2}" -f `
        $doc.Tables.Count, $doc.InlineShapes.Count, $doc.Shapes.Count)
    for ($i = 1; $i -le $doc.Tables.Count; $i++) {
        $tb = $doc.Tables.Item($i)
        $pg = $tb.Range.Information(1)
        $prev = $tb.Range.Previous(1, 1)
        $prevT = ""
        try { $prevT = ($prev.Text -replace "[`r`a`v`f]", "").Trim() } catch {}
        if ($prevT.Length -gt 55) { $prevT = $prevT.Substring(0, 55) }
        Write-Output ("  tabel#{0} pg={1} sebelumnya='{2}'" -f $i, $pg, $prevT)
    }
    for ($i = 1; $i -le $doc.InlineShapes.Count; $i++) {
        $sh = $doc.InlineShapes.Item($i)
        $pg = $sh.Range.Information(1)
        $anc = ""
        try { $anc = ($sh.Range.Paragraphs.Item(1).Range.Text -replace "[`r`a`v`f]", "").Trim() } catch {}
        if ($anc.Length -gt 50) { $anc = $anc.Substring(0, 50) }
        Write-Output ("  inline#{0} pg={1} type={2} para='{3}'" -f $i, $pg, $sh.Type, $anc)
    }
    for ($i = 1; $i -le $doc.Shapes.Count; $i++) {
        $sh = $doc.Shapes.Item($i)
        $pg = "?"
        try { $pg = $sh.Anchor.Information(1) } catch {}
        Write-Output ("  shape#{0} pg={1} type={2} name={3}" -f $i, $pg, $sh.Type, $sh.Name)
    }

    Write-Output ""
    Write-Output "========== F. PARAGRAF BER-TAB (kandidat entri daftar) =========="
    $n = 0
    foreach ($p in $doc.Paragraphs) {
        $full = $p.Range.Text
        if ($full -notmatch "`t") { continue }
        $n++
        $clean = ($full -replace "[`r`a`v`f]", "")
        if ($clean.Length -gt 95) { $clean = $clean.Substring(0, 95) }
        $pg = $p.Range.Information(1)
        $al = $p.Range.ParagraphFormat.Alignment
        Write-Output ("  [{0}] pg={1} al={2} '{3}'" -f $n, $pg, $al, $clean)
    }

    Write-Output ""
    Write-Output "========== G. CAPTION TERPUSAT (kandidat SEQ) =========="
    foreach ($p in $doc.Paragraphs) {
        $t = ($p.Range.Text -replace "[`r`a`v`f]", "").Trim()
        if ($t -match "^(Tabel|Gambar) \d+(\.\d+)? ") {
            $al = $p.Range.ParagraphFormat.Alignment   # 1=center
            if ($al -eq 1) {
                $pg = $p.Range.Information(1)
                $sec = $p.Range.Information(2)
                Write-Output ("  pg={0} sec={1} {2}" -f $pg, $sec, $t)
            }
        }
    }

    Write-Output ""
    Write-Output "========== H. BATAS SECTION (paragraf pertama tiap section) =========="
    $lastSec = 0
    $pi = 0
    foreach ($p in $doc.Paragraphs) {
        $pi++
        $sec = $p.Range.Information(2)
        if ($sec -ne $lastSec) {
            $t = ($p.Range.Text -replace "[`r`a`v`f]", "").Trim()
            if ($t.Length -gt 50) { $t = $t.Substring(0, 50) }
            Write-Output ("  paraWord#{0} -> sec#{1} pg={2} '{3}'" -f $pi, $sec, $p.Range.Information(1), $t)
            $lastSec = $sec
        }
    }

    Write-Output ""
    Write-Output "========== I. TOTAL HALAMAN =========="
    Write-Output ("  Pages: {0} | Words: {1}" -f $doc.ComputeStatistics(2), $doc.ComputeStatistics(0))

    $doc.Close($false)
}
finally {
    $word.Quit()
    [System.Runtime.InteropServices.Marshal]::ReleaseComObject($word) | Out-Null
}
