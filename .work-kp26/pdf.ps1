$ErrorActionPreference='Stop'
$root=(Resolve-Path .work-kp26).Path
$word=New-Object -ComObject Word.Application
$zero=0
$word.Visible=$false
$word.DisplayAlerts=0
try {
 $doc=$word.Documents.Open("$root\Proposal-NAWALA.docx",$false,$true,$false)
 $doc.Repaginate()
 $doc.ExportAsFixedFormat("$root\Proposal-NAWALA.pdf",17)
 $doc.Close([ref]$zero)
} finally { $word.Quit([ref]$zero) }
