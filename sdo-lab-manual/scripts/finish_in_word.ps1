# Opens SDO-Lab-Manual.docx in Word, updates the fields (page numbers in the footer),
# saves it, and exports a PDF copy.
# Run these commands in a PowerShell window (Microsoft Word must be installed).
$docx = (Resolve-Path "$PSScriptRoot\..\SDO-Lab-Manual.docx").Path
$pdf = [IO.Path]::ChangeExtension($docx, ".pdf")

$word = New-Object -ComObject Word.Application
$word.Visible = $false
$word.DisplayAlerts = 0
try {
    $doc = $word.Documents.Open($docx)
    $doc.Repaginate()
    [void]$doc.Fields.Update()
    $doc.Save()
    $doc.ExportAsFixedFormat($pdf, 17)  # 17 = PDF
    Write-Output "Pages: $($doc.ComputeStatistics(2))"
    $doc.Close()
} finally {
    $word.Quit()
}
Write-Output "Updated $docx and wrote $pdf"
