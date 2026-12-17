param(
    [string]$InputDocx = "$PSScriptRoot\..\output\Paper_VoxCampus_JCosine.docx",
    [string]$OutputPdf = "$PSScriptRoot\..\output\Paper_VoxCampus_JCosine.pdf"
)

$inFull = (Resolve-Path $InputDocx).Path
$outFull = [System.IO.Path]::GetFullPath($OutputPdf)

$word = $null
$doc = $null
try {
    $word = New-Object -ComObject Word.Application
    $word.Visible = $false
    $word.DisplayAlerts = 0
    $doc = $word.Documents.Open($inFull, $false, $true)
    $doc.Repaginate()
    $pages = $doc.ComputeStatistics(2) # wdStatisticPages = 2
    # ExportAsFixedFormat(OutputFileName, ExportFormat=17 PDF)
    $doc.ExportAsFixedFormat($outFull, 17)
    Write-Output "PDF tersimpan : $outFull"
    Write-Output "Jumlah halaman: $pages"
} finally {
    if ($doc -ne $null) { $doc.Close($false) }
    if ($word -ne $null) { $word.Quit() }
}
