# _query_tail.ps1 — Paragraf pertama tiap halaman fisik 16..30
param([Parameter(Mandatory=$true)][string]$DocxPath)

$ErrorActionPreference = "Stop"
$word = New-Object -ComObject Word.Application
$word.Visible = $false
$word.DisplayAlerts = 0
try {
    $doc = $word.Documents.Open($DocxPath, $false, $true)
    $doc.Repaginate()
    $lastPage = 0
    $blank = 0
    foreach ($p in $doc.Paragraphs) {
        $phys = $p.Range.Information(3)
        if ($phys -ne $lastPage) {
            $lastPage = $phys
            $t = ($p.Range.Text -replace "[`r`a`v`f]", "").Trim()
            if ($t.Length -eq 0) { $t = "(kosong)" }
            if ($phys -ge 16) {
                Write-Output ("[p" + $phys + "] " + $t.Substring(0, [Math]::Min(65, $t.Length)))
            }
        }
    }
    $doc.Close($false)
}
finally {
    $word.Quit()
    [System.Runtime.InteropServices.Marshal]::ReleaseComObject($word) | Out-Null
}
