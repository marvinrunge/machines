# nah.ps1 <out> <file:x:y:w>...: square crops (pixels of the 2048 picture) side by side, 700 px each, without a Blender start
Add-Type -AssemblyName System.Drawing
$o = $args[0]; $l = @($args[1..($args.Count - 1)]); $b = New-Object Drawing.Bitmap (700 * $l.Count), 700; $g = [Drawing.Graphics]::FromImage($b); $g.InterpolationMode = 'HighQualityBicubic'; $i = 0
foreach ($q in $l) { $f, $x, $y, $w = $q -split ';'; $s = [Drawing.Image]::FromFile("C:\Projekte\machines\renders\hd-parts\rad\bild\hand-knight3-$f.png")
  $g.DrawImage($s, (New-Object Drawing.Rectangle (700 * $i), 0, 700, 700), (New-Object Drawing.Rectangle ([int]$x), ([int]$y), ([int]$w), ([int]$w)), 'Pixel'); $s.Dispose(); $i++ }
$b.Save($o); $b.Dispose()
