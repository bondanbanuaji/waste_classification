# probe_format.ps1 — Probe read-only: format efektif heading/judul daftar/caption
param([Parameter(Mandatory = $true)][string]$DocxPath)

$ErrorActionPreference = "Stop"
$word = New-Object -ComObject Word.Application
$word.Visible = $false
$word.DisplayAlerts = 0

try {
    $doc = $word.Documents.Open($DocxPath, $false, $true)
    $doc.Repaginate()

    $targets = @(
        "Business Understanding", "Latar Belakang Masalah", "Tujuan",
        "Data Understanding", "2.1 Sumber Data", "2.4 Kualitas Data",
        "Data Preparation", "3.1 Pemilihan Data",
        "Sumber Referensi",
        "DAFTAR ISI", "DAFTAR TABEL", "DAFTAR GAMBAR",
        "Tabel 1 Pengguna sistem dan manfaatnya.",
        "Gambar 2.1 Halaman Dataset RealWaste pada UCI Machine Learning Repository."
    )

    foreach ($p in $doc.Paragraphs) {
        $t = ($p.Range.Text -replace "[`r`a`v`f]", "").Trim()
        if ($targets -notcontains $t) { continue }
        $f = $p.Range.Font
        $pf = $p.Range.ParagraphFormat
        $ls = $p.Range.ListFormat.ListString
        Write-Output ("{0}" -f $t)
        Write-Output ("   font={0} sz={1} bold={2} italic={3} color={4} underline={5}" -f `
            $f.Name, $f.Size, $f.Bold, $f.Italic, $f.Color, $f.Underline)
        Write-Output ("   jc={0} before={1} after={2} line={3} lineRule={4} keepNext={5} keepLines={6} pageBreakBefore={7}" -f `
            $pf.Alignment, $pf.SpaceBefore, $pf.SpaceAfter, $pf.LineSpacing, $pf.LineSpacingRule, `
            $pf.KeepWithNext, $pf.KeepTogether, $pf.PageBreakBefore)
        Write-Output ("   leftInd={0} rightInd={1} firstLine={2} list='{3}'" -f `
            $pf.LeftIndent, $pf.RightIndent, $pf.FirstLineIndent, $ls)
        $targets = $targets | Where-Object { $_ -ne $t }
    }

    Write-Output ""
    Write-Output "=== sisa target tidak ditemukan ==="
    foreach ($t in $targets) { Write-Output ("  {0}" -f $t) }

    # Gaya TOC setelah ini akan dibuat - cek juga TOC 1 tab stops default
    $doc.Close($false)
}
finally {
    $word.Quit()
    [System.Runtime.InteropServices.Marshal]::ReleaseComObject($word) | Out-Null
}
