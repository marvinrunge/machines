# tafel.ps1 <out.png> <columns> <px> <list file>: lines  picture|label|x;y;w;h (parts of 1, optional)   -> one sheet
param([string]$out,[int]$c,[int]$s,[string]$list)
Add-Type -AssemblyName System.Drawing; $inv=[Globalization.CultureInfo]::InvariantCulture; $L=@(Get-Content -Encoding UTF8 $list | ?{$_.Trim()}); $h=[int]($s*.09); $lab=($L|?{$_.Split("|").Count -gt 1 -and $_.Split("|")[1]}).Count -gt 0; if(!$lab){$h=0}
$r=[math]::Ceiling($L.Count/$c); $b=New-Object Drawing.Bitmap ($c*$s),($r*($s+$h)); $g=[Drawing.Graphics]::FromImage($b); $g.Clear([Drawing.Color]::White); $g.InterpolationMode="HighQualityBicubic"; $g.TextRenderingHint="AntiAlias"
$f=New-Object Drawing.Font "Segoe UI",([single]($s*.042)),([Drawing.FontStyle]::Bold),([Drawing.GraphicsUnit]::Pixel); $sf=New-Object Drawing.StringFormat; $sf.Alignment="Center"; $sf.LineAlignment="Center"
for($i=0;$i -lt $L.Count;$i++){ $w=$L[$i].Split("|"); $q=@(0,0,1,1); if($w.Count -gt 2 -and $w[2]){$q=$w[2].Split(";")|%{[double]::Parse($_,$inv)}}; $p=[Drawing.Image]::FromFile($w[0]); $x=($i%$c)*$s; $y=[math]::Floor($i/$c)*($s+$h)
 $sw=$q[2]*$p.Width; $sh=$q[3]*$p.Height; $m=[math]::Min($s/$sw,$s/$sh); $dw=$sw*$m; $dh=$sh*$m; $src=New-Object Drawing.RectangleF ([single]($q[0]*$p.Width)),([single]($q[1]*$p.Height)),([single]$sw),([single]$sh); $dst=New-Object Drawing.RectangleF ([single]($x+($s-$dw)/2)),([single]($y+$h+($s-$dh)/2)),([single]$dw),([single]$dh); $g.DrawImage($p,$dst,$src,[Drawing.GraphicsUnit]::Pixel); $p.Dispose()
 if($h){ $g.DrawString($w[1],$f,[Drawing.Brushes]::Black,(New-Object Drawing.RectangleF ([single]$x),([single]$y),([single]$s),([single]$h)),$sf) } }
$b.Save($out); $g.Dispose(); $b.Dispose()
