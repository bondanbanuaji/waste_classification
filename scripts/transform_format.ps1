# transform_format.ps1 — Fase 2 (Word COM): transformasi menyeluruh PCD_Kelompok1_Revisi1.docx
# A. definisi ulang gaya Heading 1/2/3 + TOC Heading (TNR 12 hitam)
# B. terapkan gaya heading/judul daftar (capture -> apply -> restore; tampilan identik)
# C. caption Tabel/Gambar -> field SEQ ber-label (Tabel/Gambar) dgn reset per bab
# D. hapus 21 entri daftar manual (posisi dicatat)
# E. sisipkan field TOF (Gambar, Tabel) + TOC otomatis level 1-3 (hyperlink)
# F. section break Next Page sebelum Data Understanding / Data Preparation / Sumber Referensi
# G. header/footer per section: cover tanpa nomor; daftar romawi bawah-tengah;
#    bab: halaman pertama bawah-tengah, sisanya atas-kanan; Link to Previous dimatikan
# H. gaya TOC 1/2/3 (TNR 12) + tab stop kanan berleader
# I. Repaginate + Update seluruh field + Update TOC/TOF + simpan
param([Parameter(Mandatory = $true)][string]$DocxPath)

$ErrorActionPreference = "Stop"
$word = New-Object -ComObject Word.Application
$word.Visible = $false
$word.DisplayAlerts = 0
$word.ScreenUpdating = $false
$doc = $null

function Log([string]$m) { Write-Output $m }

# bersihkan isi header/footer (pertahankan paragraph mark terakhir)
function Clear-Hf($hf) {
    $rng = $hf.Range
    $end = $rng.End - 1
    if ($end -gt $rng.Start) {
        $rng.End = $end
        $rng.Text = ""
    }
}

try {
    $doc = $word.Documents.Open($DocxPath, $false, $false)
    $doc.Repaginate()

    # ================= A. definisi ulang gaya =================
    foreach ($spec in @(
        @("Heading 1", 12, 0, 0),
        @("Heading 2", 12, 0, 8),
        @("Heading 3", 12, 0, 8)
    )) {
        $st = $doc.Styles.Item($spec[0])
        $st.Font.Name = "Times New Roman"
        $st.Font.Size = $spec[1]
        $st.Font.Bold = $true
        $st.Font.Italic = $false
        $st.Font.Color = 0
        $st.ParagraphFormat.SpaceBefore = $spec[2]
        $st.ParagraphFormat.SpaceAfter = $spec[3]
        $st.ParagraphFormat.Alignment = 3          # justify; judul daftar pakai jc langsung
        $st.ParagraphFormat.KeepWithNext = $false
        $st.ParagraphFormat.KeepTogether = $false
        $st.ParagraphFormat.LeftIndent = 0
        $st.ParagraphFormat.FirstLineIndent = 0
    }
    Log "[OK] gaya Heading 1/2/3 + TOC Heading didefinisikan ulang (TNR 12 hitam)"

    # ================= B. verifikasi gaya (diterapkan via XML oleh _apply_styles.py) =================
    $h1Texts = @("Business Understanding", "Data Understanding",
                 "Data Preparation", "Sumber Referensi")
    $h2Texts = @("1.1 Latar Belakang Masalah", "1.2 Tujuan", "1.3 Solusi", "1.4 Pengguna",
                 "2.1 Sumber Data", "2.2 Deskripsi Data", "2.3 Explore Data", "2.4 Kualitas Data",
                 "3.1 Pemilihan Data", "3.2 Data Preprocessing", "3.3 Data Issue")

    $applied = @{ h1 = 0; h2 = 0 }
    foreach ($p in $doc.Paragraphs) {
        if ($p.Range.Tables.Count -ne 0) { continue }
        $t = ($p.Range.Text -replace "[`r`a`v`f]", "").Trim()
        if (($h1Texts -notcontains $t) -and ($h2Texts -notcontains $t)) { continue }

        $sn = $p.Style.NameLocal
        if ($h1Texts -contains $t) {
            if ($sn -ne "Heading 1") { throw "'$t' style=$sn (harus Heading 1)" }
            $applied.h1++
        } else {
            if ($sn -ne "Heading 2") { throw "'$t' style=$sn (harus Heading 2)" }
            $applied.h2++
        }
        # log nilai efektif utk verifikasi tampilan tidak berubah
        $f = $p.Range.Font; $pf = $p.Range.ParagraphFormat
        Log ("[cek] '{0}': style={1} size={2} align={3} before={4} after={5} line={6}" -f `
            $t, $sn, $f.Size, $pf.Alignment, $pf.SpaceBefore, $pf.SpaceAfter, $pf.LineSpacing)
    }
    if ($applied.h1 -ne 4 -or $applied.h2 -ne 11) {
        throw "verifikasi gaya: h1=$($applied.h1) h2=$($applied.h2) (harus 4/11)"
    }
    Log "[OK] gaya terverifikasi: Heading 1=$($applied.h1), Heading 2=$($applied.h2)"

    # ================= C. caption -> field SEQ ber-label =================
    $capTargets = @()
    foreach ($p in $doc.Paragraphs) {
        if ($p.Range.Tables.Count -ne 0) { continue }
        $t = ($p.Range.Text -replace "[`r`a`v`f]", "").Trim()
        if ($t -notmatch '^(Tabel|Gambar) (\d+)(?:\.(\d+))? ') { continue }
        $m = $Matches
        if ($p.Range.ParagraphFormat.Alignment -ne 1) { continue }   # hanya caption terpusat
        $capTargets += ,@($p.Range.Start, $m[1], $m[2], $m[3])
    }
    if ($capTargets.Count -ne 18) {
        throw "caption kandidat = $($capTargets.Count) (harus 18)"
    }
    $capN = 0
    # proses MUNDUR (posisi terbesar dulu) agar posisi target lain tidak bergeser
    # oleh penyisipan field (hasil field kosong mengubah panjang teks)
    foreach ($tg in ($capTargets | Sort-Object { $_[0] } -Descending)) {
        $start = $tg[0]; $label = $tg[1]; $chap = $tg[2]; $sub = $tg[3]
        if ($sub) {
            $prefixLen = "$label $chap.".Length
            $numLen = $sub.Length
            if ($sub -eq "1") { $code = " SEQ $label \r 1 " } else { $code = " SEQ $label " }
        } else {
            $prefixLen = "$label ".Length
            $numLen = $chap.Length
            $code = " SEQ $label \r 1 "
        }
        $numStart = $start + $prefixLen
        $fr = $doc.Range($numStart, $numStart + $numLen)
        $fn = $fr.Font.Name; $fs = $fr.Font.Size; $fb = $fr.Font.Bold
        $fc = $fr.Font.Color; $fi = $fr.Font.Italic
        $fr.Text = ""
        $fr2 = $doc.Range($numStart, $numStart)
        $fld = $fr2.Fields.Add($fr2, -1, $code, $false)
        try {
            $fld.Result.Font.Name = $fn
            $fld.Result.Font.Size = $fs
            $fld.Result.Font.Bold = $fb
            $fld.Result.Font.Color = $fc
            $fld.Result.Font.Italic = $fi
        } catch {}
        $capN++
    }
    Log "[OK] $capN caption dipasangi field SEQ (label Tabel/Gambar, reset \\r per bab)"

    # ================= D. hapus 21 entri daftar manual =================
    $tocPos = -1; $tblPos = -1; $figPos = -1
    $delRanges = @()
    foreach ($p in $doc.Paragraphs) {
        if ($p.Range.Information(2) -ne 2) { continue }     # hanya front matter
        $t = ($p.Range.Text -replace "[`r`a`v`f]", "")
        if ($t -match '^(I|II|III)\.\t.+\t\d+$') {
            if ($tocPos -lt 0) { $tocPos = $p.Range.Start }
            $delRanges += ,@($p.Range.Start, $p.Range.End, "toc")
        } elseif ($t -match '^Tabel \d+(\.\d+)? .*\t\d+$') {
            if ($tblPos -lt 0) { $tblPos = $p.Range.Start }
            $delRanges += ,@($p.Range.Start, $p.Range.End, "tbl")
        } elseif ($t -match '^Gambar \d+\.\d+ .*\t\d+$') {
            if ($figPos -lt 0) { $figPos = $p.Range.Start }
            $delRanges += ,@($p.Range.Start, $p.Range.End, "fig")
        }
    }
    if ($delRanges.Count -ne 21 -or $tocPos -lt 0 -or $tblPos -lt 0 -or $figPos -lt 0) {
        throw "entri daftar = $($delRanges.Count) (harus 21); toc=$tocPos tbl=$tblPos fig=$figPos"
    }
    # panjang terhapus per grup (utk koreksi posisi grup di bawahnya)
    $tocLen = 0; $tblLen = 0
    foreach ($dr in $delRanges) {
        if ($dr[2] -eq "toc") { $tocLen += ($dr[1] - $dr[0]) }
        elseif ($dr[2] -eq "tbl") { $tblLen += ($dr[1] - $dr[0]) }
    }
    foreach ($dr in ($delRanges | Sort-Object { $_[0] } -Descending)) {
        $r = $doc.Range($dr[0], $dr[1])
        $r.Delete() | Out-Null
    }
    # posisi final setelah penghapusan grup di atasnya
    $tblPos2 = $tblPos - $tocLen
    $figPos2 = $figPos - $tocLen - $tblLen
    Log "[OK] 21 entri daftar manual dihapus; posisi sisip: toc=$tocPos tbl=$tblPos2 fig=$figPos2"

    # ================= E. sisipkan TOF + TOC otomatis =================
    # TOF via Fields.Add dgn kode field PERSIS hasil Insert Table of Figures
    # (TOC \c "label"); TablesOfFigures.Add gagal bind argumen di build Word ini.
    $rngFig = $doc.Range($figPos2, $figPos2)
    $fldFig = $doc.Fields.Add($rngFig, -1, 'TOC \h \z \c "Gambar"', $false)
    $rngTbl = $doc.Range($tblPos2, $tblPos2)
    $fldTbl = $doc.Fields.Add($rngTbl, -1, 'TOC \h \z \c "Tabel"', $false)
    $rngToc = $doc.Range($tocPos, $tocPos)
    $toc = $doc.TablesOfContents.Add($rngToc, $true, 1, 3, $false, "",
        $true, $true, "", $true, $true)
    Log "[OK] field TOF Gambar + TOF Tabel + TOC (Heading 1-3, hyperlink) disisipkan"

    # ================= F. section break Next Page per bab =================
    foreach ($bt in @("Sumber Referensi", "Data Preparation", "Data Understanding")) {
        $found = $null
        foreach ($p in $doc.Paragraphs) {
            if ($p.Range.Tables.Count -ne 0) { continue }
            if ((($p.Range.Text -replace "[`r`a`v`f]", "").Trim()) -eq $bt) { $found = $p; break }
        }
        if (-not $found) { throw "heading '$bt' tidak ditemukan" }
        $r = $doc.Range($found.Range.Start, $found.Range.Start)
        $r.InsertBreak(2)      # wdSectionBreakNextPage
        Log "[OK] section break (Next Page) sebelum '$bt'"
    }
    if ($doc.Sections.Count -ne 6) { throw "section = $($doc.Sections.Count) (harus 6)" }

    # verifikasi cepat: heading masuk section yang benar
    $checks = @()
    $checks += ,@("Data Understanding", 4)
    $checks += ,@("Data Preparation", 5)
    $checks += ,@("Sumber Referensi", 6)
    foreach ($chk in $checks) {
        $bt = $chk[0]; $wantSec = $chk[1]
        foreach ($p in $doc.Paragraphs) {
            if ($p.Range.Tables.Count -ne 0) { continue }
            if ((($p.Range.Text -replace "[`r`a`v`f]", "").Trim()) -eq $bt) {
                $gotSec = $p.Range.Information(2)
                if ($gotSec -ne $wantSec) { throw "'$bt' di section $gotSec (harus $wantSec)" }
                break
            }
        }
    }
    Log "[OK] 6 section; Bab II/III/Sumber Referensi pada section 4/5/6"

    # ================= G. header/footer & penomoran =================
    # S1 cover: sengaja dibiarkan (tanpa isi footer -> tanpa nomor halaman)
    $s1 = $doc.Sections.Item(1)
    $s1.PageSetup.OddAndEvenPagesHeaderFooter = 0
    Log "[OK] sec#1 cover: footer kosong (tanpa nomor halaman)"

    # S2 front matter: romawi kecil, bawah tengah, mulai i
    $s2 = $doc.Sections.Item(2)
    $s2.PageSetup.DifferentFirstPageHeaderFooter = 0
    $s2.PageSetup.OddAndEvenPagesHeaderFooter = 0
    $h = $s2.Headers.Item(1)
    try { $h.LinkToPrevious = $false } catch {}
    Clear-Hf $h
    $f = $s2.Footers.Item(1)
    try { $f.LinkToPrevious = $false } catch {}
    Clear-Hf $f
    $null = $f.PageNumbers.Add(1, $true)                 # center
    $f.PageNumbers.NumberStyle = 2                       # lowerRoman (i, ii, iii)
    $f.PageNumbers.RestartNumberingAtSection = $true
    $f.PageNumbers.StartingNumber = 1
    Log "[OK] sec#2 daftar: nomor romawi kecil bawah tengah, mulai i"

    # S3..S6 isi/bab: halaman pertama bawah tengah, sisanya atas kanan
    for ($i = 3; $i -le 6; $i++) {
        $s = $doc.Sections.Item($i)
        $s.PageSetup.OddAndEvenPagesHeaderFooter = 0

        $hh = $s.Headers.Item(1)                          # non-pertama: atas kanan
        try { $hh.LinkToPrevious = $false } catch {}
        Clear-Hf $hh
        $null = $hh.PageNumbers.Add(2, $true)             # right

        $ff = $s.Footers.Item(1)                          # non-pertama: tanpa nomor
        try { $ff.LinkToPrevious = $false } catch {}
        Clear-Hf $ff

        $hf1 = $s.Headers.Item(2)                         # pertama: tanpa nomor
        try { $hf1.LinkToPrevious = $false } catch {}
        Clear-Hf $hf1

        $ff1 = $s.Footers.Item(2)                         # pertama: bawah tengah
        try { $ff1.LinkToPrevious = $false } catch {}
        Clear-Hf $ff1
        # PageNumbers.Add tidak didukung pada footer halaman-pertama (BADINDEX):
        # sisip field PAGE langsung, lalu pusatkan paragraf
        $frng = $ff1.Range.Duplicate
        $frng.Collapse(1)                                 # wdCollapseStart
        $null = $frng.Fields.Add($frng, 33)               # wdFieldPage
        $ff1.Range.ParagraphFormat.Alignment = 1          # center

        # Different First Page di-set TERAKHIR (PageNumbers.Add bisa meresetnya)
        $s.PageSetup.DifferentFirstPageHeaderFooter = -1  # True

        $pn = $ff.PageNumbers                              # properti level-section (footer utama)
        $pn.NumberStyle = 0                               # arabic
        if ($i -eq 3) {
            $pn.RestartNumberingAtSection = $true
            $pn.StartingNumber = 1
        } else {
            $pn.RestartNumberingAtSection = $false        # lanjut, bukan restart
        }
        Log "[OK] sec#$i bab: pertama=bawah tengah, lainnya=atas kanan, arabic"
    }

    # ================= H. gaya TOC 1/2/3 =================
    $psF = $doc.Sections.Item(2).PageSetup
    $tabW = $psF.PageWidth - $psF.LeftMargin - $psF.RightMargin
    foreach ($n in @("TOC 1", "TOC 2", "TOC 3")) {
        try {
            $st = $doc.Styles.Item($n)
            $st.Font.Name = "Times New Roman"
            $st.Font.Size = 12
            $st.Font.Bold = $false
            $st.Font.Italic = $false
            $st.Font.Color = 0
            $hasRight = $false
            foreach ($ts in $st.ParagraphFormat.TabStops) {
                if ($ts.Alignment -eq 2) { $hasRight = $true; break }
            }
            if (-not $hasRight) {
                $null = $st.ParagraphFormat.TabStops.Add($tabW, 2, 1)  # right + dot leader
            }
        } catch { Log "[INFO] gaya '$n': $($_.Exception.Message)" }
    }
    Log "[OK] gaya TOC 1/2/3 (TNR 12, tab kanan berleader)"

    # ================= I. update field + simpan =================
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
    Log "[OK] dokumen disimpan: $DocxPath"

    # ================= ringkasan =================
    Log ""
    Log "========== RINGKASAN =========="
    Log ("pages={0} sections={1} toc={2} tof={3}" -f `
        $doc.ComputeStatistics(2), $doc.Sections.Count, `
        $doc.TablesOfContents.Count, $doc.TablesOfFigures.Count)
    for ($i = 1; $i -le $doc.Sections.Count; $i++) {
        $s = $doc.Sections.Item($i)
        $h1 = $s.Headers.Item(1); $f1 = $s.Footers.Item(1)
        $h2 = $s.Headers.Item(2); $f2 = $s.Footers.Item(2)
        $ns1 = "n/a"; $rs1 = "n/a"; $sn1 = "n/a"
        $ns2 = "n/a"
        try {
            $ns1 = $f1.PageNumbers.NumberStyle
            $rs1 = $f1.PageNumbers.RestartNumberingAtSection
            $sn1 = $f1.PageNumbers.StartingNumber
        } catch {}
        try { $ns2 = $f2.PageNumbers.NumberStyle } catch {}
        Log ("sec#{0}: diffFirst={1} oddEven={2} H1{{ex={3},link={4},al={5},f={6}}} F1{{ex={7},link={8},al={9},f={10}}} H2{{ex={11},link={12}}} F2{{ex={13},link={14},al={15},f={16}}} numF1{{style={17},restart={18},start={19}}} numF2style={20}" -f `
            $i, $s.PageSetup.DifferentFirstPageHeaderFooter, $s.PageSetup.OddAndEvenPagesHeaderFooter, `
            $h1.Exists, $h1.LinkToPrevious, $h1.Range.ParagraphFormat.Alignment, $h1.Range.Fields.Count, `
            $f1.Exists, $f1.LinkToPrevious, $f1.Range.ParagraphFormat.Alignment, $f1.Range.Fields.Count, `
            $h2.Exists, $h2.LinkToPrevious, `
            $f2.Exists, $f2.LinkToPrevious, $f2.Range.ParagraphFormat.Alignment, $f2.Range.Fields.Count, `
            $ns1, $rs1, $sn1, $ns2)
    }
    Log ""
    Log "----- isi TOC -----"
    $tocTxt = $doc.TablesOfContents.Item(1).Range.Text
    foreach ($line in ($tocTxt -split "`r")) { if ($line.Trim()) { Log ("  " + $line) } }
    Log ""
    Log "----- kode field TOF (TOC \c) & isi -----"
    foreach ($fld in $doc.Fields) {
        $code = $fld.Code.Text
        if ($code -match '\\c\s+"(Tabel|Gambar)"') {
            Log ("  [" + $code.Trim() + "]")
            foreach ($line in ($fld.Result.Text -split "`r")) {
                if ($line.Trim()) { Log ("    " + $line) }
            }
        }
    }
    Log ""
    Log "----- kode field SEQ -----"
    $seqN = 0
    foreach ($fld in $doc.Fields) {
        $code = $fld.Code.Text
        if ($code -match '^\s*SEQ\s') { $seqN++; Log ("  " + $code.Trim()) }
    }
    Log ("jumlah SEQ: $seqN (harus 18)")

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
