# tafel.ps1 <out> <columns> <px> <names,comma> [crop x,y,w,h as parts of 1]: sheet of rad/bild/hand-tausch-<name>.png without Blender
param([string]$out,[int]$c,[int]$s,[string]$names,[string]$crop="0;0;1;1")
Add-Type -AssemblyName System.Drawing; $o="C:/Projekte/machines/renders/hd-parts/rad/bild/hand-tausch-"; $L=$names.Split(","); $q=$crop.Split(";")|%{[double]::Parse($_,[Globalization.CultureInfo]::InvariantCulture)}
$r=[math]::Ceiling($L.Count/$c); $b=New-Object Drawing.Bitmap ($c*$s),($r*$s); $g=[Drawing.Graphics]::FromImage($b); $g.Clear([Drawing.Color]::White); $g.InterpolationMode="HighQualityBicubic"
for($i=0;$i -lt $L.Count;$i++){ $p=[Drawing.Image]::FromFile($o+$L[$i]+".png"); $src=New-Object Drawing.RectangleF ([single]($q[0]*$p.Width)),([single]($q[1]*$p.Height)),([single]($q[2]*$p.Width)),([single]($q[3]*$p.Height)); $dst=New-Object Drawing.RectangleF ([single](($i%$c)*$s)),([single]([math]::Floor($i/$c)*$s)),([single]$s),([single]$s); $g.DrawImage($p,$dst,$src,[Drawing.GraphicsUnit]::Pixel); $p.Dispose() }
$b.Save($o+$out+".png"); $g.Dispose(); $b.Dispose()
