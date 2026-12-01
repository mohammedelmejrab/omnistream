param([string]$In, [string]$OutDocx, [string]$OutPdf, [string]$EqFile)
$ErrorActionPreference = "Stop"
$eqs = Get-Content -LiteralPath $EqFile -Encoding UTF8 | Where-Object { $_.Trim() -ne "" }
$word = New-Object -ComObject Word.Application
$word.Visible = $false
$word.DisplayAlerts = 0
try {
    $doc = $word.Documents.Open($In, $false, $false)
    # convert UnicodeMath paragraphs to Word equations
    $converted = 0
    foreach ($p in @($doc.Paragraphs)) {
        $t = $p.Range.Text.TrimEnd([char]13, [char]7)
        if ($eqs -contains $t) {
            $r = $p.Range
            $r.MoveEnd(1, -1) | Out-Null   # exclude paragraph mark
            $om = $doc.OMaths.Add($r)
            $om.OMaths.Item(1).BuildUp()
            $converted++
        }
    }
    Write-Output "equations converted: $converted of $($eqs.Count)"
    $doc.Fields.Update() | Out-Null
    foreach ($toc in $doc.TablesOfContents) { $toc.Update() }
    foreach ($tof in $doc.TablesOfFigures) { $tof.Update() }
    $doc.Fields.Update() | Out-Null
    $doc.SaveAs2($OutDocx, 16)
    $doc.ExportAsFixedFormat($OutPdf, 17)
    Write-Output "pages: $($doc.ComputeStatistics(2))"
    $doc.Close($false)
} finally {
    $word.Quit()
}
