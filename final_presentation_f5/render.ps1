param([string]$pptx, [string]$pdf)
$app = New-Object -ComObject PowerPoint.Application
$p = $app.Presentations.Open($pptx, $true, $false, $false)
$p.SaveAs($pdf, 32)
$p.Close()
$app.Quit()
