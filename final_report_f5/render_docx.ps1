param([string]$docx, [string]$pdf)
$w = New-Object -ComObject Word.Application
$w.Visible = $false
$d = $w.Documents.Open($docx)
$d.TablesOfContents | ForEach-Object { $_.Update() }
$d.Save()
$d.SaveAs([ref]$pdf, [ref]17)
$d.Close()
$w.Quit()
