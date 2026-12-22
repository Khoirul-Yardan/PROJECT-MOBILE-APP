$ErrorActionPreference='Stop'
$word=New-Object -ComObject Word.Application
try{
 $word.Visible=$false
 $word.DisplayAlerts=0
 $doc=$word.Documents.Open((Join-Path $PSScriptRoot 'laporan.docx'),$false,$false,$false)
 $doc.Repaginate()
 $doc.Fields.Update()
 $doc.Repaginate()
 $doc.Fields.Update()
 $doc.Save()
 $doc.ExportAsFixedFormat((Join-Path $PSScriptRoot 'laporan.pdf'),17)
}finally{
 if($doc){$doc.Close(0)}
 $word.Quit()
}
