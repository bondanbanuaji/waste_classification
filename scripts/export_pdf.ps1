# export_pdf.ps1 — Ekspor dokumen ke PDF menggunakan MS Word (layout nyata).
param(
    [Parameter(Mandatory = $true)][string]$DocxPath,
    [Parameter(Mandatory = $true)][string]$PdfPath
)

$ErrorActionPreference = "Stop"
$word = New-Object -ComObject Word.Application
$word.Visible = $false
$word.DisplayAlerts = 0

try {
    $doc = $word.Documents.Open($DocxPath, $false, $true)   # ReadOnly
    $doc.Repaginate()
    $pages = $doc.ComputeStatistics(2)   # wdStatisticPages
    # 17 = wdExportFormatPDF
    $doc.ExportAsFixedFormat($PdfPath, 17)
    Write-Output "[DONE] PDF dibuat: $PdfPath | total halaman: $pages"
    $doc.Close($false)
}
finally {
    $word.Quit()
    [System.Runtime.InteropServices.Marshal]::ReleaseComObject($word) | Out-Null
}
