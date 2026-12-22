$ErrorActionPreference='Stop'
Add-Type -AssemblyName System.Drawing
$w=New-Object -ComObject Word.Application
try{
 $w.Visible=$false
 $w.DisplayAlerts=0
 $d=$w.Documents.Open((Join-Path $PSScriptRoot 'proof.docx'),$false,$true,$false)
 $d.ActiveWindow.View.Type=3
 $d.Repaginate()
 $pages=$d.ActiveWindow.Panes.Item(1).Pages
 Write-Output $pages.Count
 for($i=1;$i -le $pages.Count;$i++){
  $page=$pages.Item($i)
  $mem=[System.IO.MemoryStream]::new([byte[]]$page.EnhMetaFileBits)
  $img=[System.Drawing.Imaging.Metafile]::new($mem)
  $bmp=[System.Drawing.Bitmap]::new(1488,2105)
  $g=[System.Drawing.Graphics]::FromImage($bmp)
  $g.Clear([System.Drawing.Color]::White)
  $g.DrawImage($img,0,0,1488,2105)
  $bmp.Save((Join-Path $PSScriptRoot "page$i.png"),[System.Drawing.Imaging.ImageFormat]::Png)
  $g.Dispose()
  $bmp.Dispose()
  $img.Dispose()
  $mem.Dispose()
 }
}finally{
 if($d){$d.Close(0)}
 $w.Quit()
}
