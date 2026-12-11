# _query_pages.ps1 — Tanya Word: jumlah halaman fisik & nomor halaman tiap heading BAB
param([Parameter(Mandatory=$true)][string]$DocxPath)

$ErrorActionPreference = "Stop"
$word = New-Object -ComObject Word.Application
$word.Visible = $false
$word.DisplayAlerts = 0
try {
    $doc = $word.Documents.Open($DocxPath, $false, $true)
    $doc.Repaginate()
    $total = $doc.ComputeStatistics(2)   # wdStatisticPages
    Write-Output ("[PAGES] total halaman fisik = " + $total)

    $want = @("Business Understanding", "Data Understanding", "Data Preparation",
              "Sumber Referensi", "DAFTAR ISI", "DAFTAR TABEL", "DAFTAR GAMBAR")
    foreach ($p in $doc.Paragraphs) {
        $t = ($p.Range.Text -replace "[`r`a`v`f]", "").Trim()
        if ($want -contains $t) {
            $adj = $p.Range.Information(1)   # adjusted page number
            $phys = $p.Range.Information(3)  # wdActiveEndPageNumber (physical)
            Write-Output ("[HEADING] " + $t + " | adjusted=" + $adj + " | physical=" + $phys)
        }
    }
    $doc.Close($false)
}
finally {
    $word.Quit()
    [System.Runtime.InteropServices.Marshal]::ReleaseComObject($word) | Out-Null
}
