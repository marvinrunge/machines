# x.ps1 <out> <px> <picture:x0:y0:x1:y1>...   cuttings side by side, without Blender
param([string]$out,[int]$s,[Parameter(ValueFromRemainingArguments=$true)]$c)
Add-Type -AssemblyName System.Drawing; $B='C:/Projekte/machines/renders/hd-parts/rad/bild/'
$o=New-Object Drawing.Bitmap ($s*$c.Count),$s; $g=[Drawing.Graphics]::FromImage($o); $g.Clear('White'); $g.InterpolationMode='HighQualityBicubic'; $k=0
foreach($q in $c){$v=$q.Split('|'); $f=$v[0]; if($f -notmatch ':'){$f=$B+$f+'.png'}; $i=[Drawing.Image]::FromFile($f); $r=$v[1..4]|%{[double]::Parse($_,[Globalization.CultureInfo]::InvariantCulture)}; $w=($r[2]-$r[0])*$i.Width; $h=($r[3]-$r[1])*$i.Height; $m=$s/[Math]::Max($w,$h)
$g.DrawImage($i,(New-Object Drawing.RectangleF ($k*$s),0,($w*$m),($h*$m)),(New-Object Drawing.RectangleF ($r[0]*$i.Width),($r[1]*$i.Height),$w,$h),'Pixel'); $i.Dispose(); $k++}
$o.Save($out)
