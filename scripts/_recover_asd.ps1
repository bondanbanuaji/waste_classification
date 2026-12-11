# _recover_asd.ps1 — Buka file AutoRecover .asd via Word, simpan sebagai .docx sementara
param(
    [Parameter(Mandatory=$true)][string]$AsdPath,
    [Parameter(Mandatory=$true)][string]$OutPath
)

$ErrorActionPreference = "Stop"
$word = New-Object -ComObject Word.Application
$word.Visible = $false
$word.DisplayAlerts = 0
try {
    $doc = $word.Documents.Open($AsdPath, $false, $true)
    Write-Output ("[OPEN] paragraphs=" + $doc.Paragraphs.Count)
    $doc.SaveAs2($OutPath, 16)   # wdFormatXMLDocument = .docx
    Write-Output "[SAVED] $OutPath"
    $doc.Close($false)
}
finally {
    $word.Quit()
    [System.Runtime.InteropServices.Marshal]::ReleaseComObject($word) | Out-Null
}
