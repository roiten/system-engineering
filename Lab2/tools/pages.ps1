$ErrorActionPreference = "Stop"
$dir = "C:\Users\roiten\Documents\vyatsu_institute\system-engineering\Lab2\deliverables"
$app = New-Object -ComObject Word.Application
$app.Visible = $false
$app.DisplayAlerts = 0
$lines = @()
Get-ChildItem -Path $dir -Filter *.docx | Sort-Object Name | ForEach-Object {
    try {
        $doc = $app.Documents.Open($_.FullName, $false, $true)
        $doc.Repaginate()
        $lines += "$($_.Name)|pages=$($doc.ComputeStatistics(2))"
        $doc.Close(0)
    } catch {
        $lines += "$($_.Name)|ERROR|$($_.Exception.Message)"
    }
}
$app.Quit()
$lines | Set-Content -Path (Join-Path $dir "pages.txt") -Encoding UTF8
