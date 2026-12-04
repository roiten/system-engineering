$ErrorActionPreference = "Stop"
$dir = "C:\Users\roiten\Documents\vyatsu_institute\system-engineering\Lab2\deliverables"
$idx = 0
if ($args.Count -gt 0) { $idx = [int]$args[0] }
$files = @(Get-ChildItem -Path $dir -Filter *.docx | Sort-Object Name)
$file = $files[$idx]
Write-Output ("FILE=" + $file.Name)
$app = New-Object -ComObject Word.Application
$app.Visible = $false
$app.DisplayAlerts = 0
$doc = $app.Documents.Open($file.FullName, $false, $true)
$doc.Repaginate()
$pdf = [System.IO.Path]::ChangeExtension($file.FullName, ".pdf")
Write-Output ("PDF=" + $pdf)
$doc.ExportAsFixedFormat($pdf, 17, $false, 0, 0, 0, 0, 0, $true)
Write-Output "EXPORTED"
$doc.Close(0)
$app.Quit()
Write-Output "DONE"
