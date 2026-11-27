# Opens FSD-Lab-Manual.docx in Word, updates the PAGEREF fields in the
# List of Experiments (page numbers), saves it, and exports a PDF copy.
# Run these commands in a PowerShell window (Microsoft Word must be installed).
$docx = (Resolve-Path "$PSScriptRoot\..\FSD-Lab-Manual.docx").Path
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
