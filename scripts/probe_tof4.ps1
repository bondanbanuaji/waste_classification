# probe_tof4.ps1 — cari bentuk pemanggilan TOF yang valid + uji fallback Fields.Add TOC \c
param([Parameter(Mandatory = $true)][string]$DocxPath)

$ErrorActionPreference = "Stop"
$word = New-Object -ComObject Word.Application
$word.Visible = $false
$word.DisplayAlerts = 0
$doc = $null
try {
    $doc = $word.Documents.Open($DocxPath, $false, $false)

    $cases = @(
        @("TOF($false,1,1,1,1)               ", { param($r) $doc.TablesOfFigures.Add($r, $false, 1, 1, 1, 1) }),
        @("TOF($false,1,1,`$true,1)          ", { param($r) $doc.TablesOfFigures.Add($r, $false, 1, 1, $true, 1) }),
        @("TOF($false,1,1,1,'Gambar')        ", { param($r) $doc.TablesOfFigures.Add($r, $false, 1, 1, 1, "Gambar") }),
        @("TOF($false,1,1,1,1,1,1,1)         ", { param($r) $doc.TablesOfFigures.Add($r, $false, 1, 1, 1, 1, 1, 1, 1) }),
        @("TOF(`$false,1,1,`$true,'Gambar',`$true,`$true,'',`$true,`$true,`$true)", { param($r) $doc.TablesOfFigures.Add($r, $false, 1, 1, $true, "Gambar", $true, $true, "", $true, $true, $true) })
    )
    foreach ($c in $cases) {
        $label = $c[0]; $fn = $c[1]
        $r = $doc.Range(0, 0)
        try { $null = & $fn $r; "$label : OK" }
        catch { "$label : FAIL $($_.Exception.Message)" }
    }

    # --- fallback: Fields.Add dengan kode field TOC \c (persis hasil Insert Table of Figures) ---
    Write-Output "--- fallback Fields.Add ---"
    $rF = $doc.Range(0, 0)
    try {
        $fld = $doc.Fields.Add($rF, -1, 'TOC \h \z \c "Gambar"', $false)
        Write-Output ("Fields.Add TOC \\c : OK; TablesOfFigures.Count = {0}" -f $doc.TablesOfFigures.Count)
        $fld.Update() | Out-Null
        Write-Output ("  setelah Update: TOF.Count={0}, isi field (120 char): {1}" -f `
            $doc.TablesOfFigures.Count, ($fld.Result.Text.Substring(0, [Math]::Min(120, $fld.Result.Text.Length)) -replace "`r", " / "))
        # apakah TablesOfFigures menyimpannya?
        if ($doc.TablesOfFigures.Count -gt 0) {
            $t0 = $doc.TablesOfFigures.Item(1)
            Write-Output ("  TablesOfFigures[1] ada; UseHeadingStyles={0} TableID='{1}'" -f `
                $t0.UseHeadingStyles, $t0.TableID)
        }
    } catch { Write-Output ("Fields.Add TOC \\c : FAIL " + $_.Exception.Message) }

    $doc.Close($false)
    $doc = $null
}
finally {
    if ($doc -ne $null) { try { $doc.Close($false) } catch {} }
    $word.Quit()
    [System.Runtime.InteropServices.Marshal]::ReleaseComObject($word) | Out-Null
}
