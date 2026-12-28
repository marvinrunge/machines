param($in,$out,$w)
Add-Type -AssemblyName System.Drawing
$i=[Drawing.Image]::FromFile($in); $h=[int]($i.Height*$w/$i.Width); $b=New-Object Drawing.Bitmap([int]$w,$h); $g=[Drawing.Graphics]::FromImage($b); $g.InterpolationMode='HighQualityBicubic'; $g.DrawImage($i,0,0,[int]$w,$h); $b.Save($out); $i.Dispose()
