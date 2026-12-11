# probe_sig.ps1 — introspeksi signature method Add pada TablesOfFigures / TablesOfContents
param([Parameter(Mandatory = $true)][string]$DocxPath)

$ErrorActionPreference = "Stop"
$word = New-Object -ComObject Word.Application
$word.Visible = $false
$word.DisplayAlerts = 0
$doc = $null
try {
    $doc = $word.Documents.Open($DocxPath, $false, $true)
    $m1 = Get-Member -InputObject $doc.TablesOfFigures -Name Add
    Write-Output ("TablesOfFigures.Add : " + $m1.Definition)
    $m2 = Get-Member -InputObject $doc.TablesOfContents -Name Add
    Write-Output ("TablesOfContents.Add: " + $m2.Definition)
    $m3 = Get-Member -InputObject $doc.Fields -Name Add
    Write-Output ("Fields.Add          : " + $m3.Definition)
    $m4 = Get-Member -InputObject $doc.Sections.Item(1).Footers.Item(1).PageNumbers -Name Add
    Write-Output ("PageNumbers.Add     : " + $m4.Definition)
    $doc.Close($false)
    $doc = $null
} finally {
    if ($doc -ne $null) { try { $doc.Close($false) } catch {} }
    $word.Quit()
    [System.Runtime.InteropServices.Marshal]::ReleaseComObject($word) | Out-Null
}
