$ErrorActionPreference = "Stop"
$dir = "C:\Users\roiten\Documents\vyatsu_institute\system-engineering\Lab2\deliverables"
$path = (Get-ChildItem -Path $dir -Filter "05_*.docx" | Select-Object -First 1).FullName
$app = New-Object -ComObject Word.Application
$app.Visible = $false
$app.DisplayAlerts = 0
$doc = $app.Documents.Open($path, $false, $false)
Write-Output ("TOC_COUNT=" + $doc.TablesOfContents.Count)
foreach ($toc in $doc.TablesOfContents) { $toc.Update() }
Write-Output "TOC_UPDATED"
$doc.Fields.Update() | Out-Null
Write-Output "FIELDS_UPDATED"
$doc.Repaginate()
$doc.Save()
Write-Output ("SAVED pages=" + $doc.ComputeStatistics(2))
$doc.Close(0)
$app.Quit()
Write-Output "DONE"
