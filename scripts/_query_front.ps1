# _query_front.ps1 — Lihat paragraf pertama tiap halaman fisik 1..7
param([Parameter(Mandatory=$true)][string]$DocxPath)

$ErrorActionPreference = "Stop"
$word = New-Object -ComObject Word.Application
$word.Visible = $false
$word.DisplayAlerts = 0
try {
    $doc = $word.Documents.Open($DocxPath, $false, $true)
    $doc.Repaginate()
    $lastPage = 0
    $count = 0
    foreach ($p in $doc.Paragraphs) {
        $phys = $p.Range.Information(3)
        if ($phys -ne $lastPage) {
            $lastPage = $phys
            $count = 0
            $t = ($p.Range.Text -replace "[`r`a`v`f]", "").Trim()
            Write-Output ("[p" + $phys + "] " + $t.Substring(0, [Math]::Min(70, $t.Length)))
        }
        $count++
        if ($lastPage -gt 7) { break }
    }
    # cek juga: apakah ada page break kosong?
    $doc.Close($false)
}
finally {
    $word.Quit()
    [System.Runtime.InteropServices.Marshal]::ReleaseComObject($word) | Out-Null
}
