# -Mirror <in> <out>: top-right cell mirrored into the bottom-right one; -Split <in> <dir>: front, side, back, other side
param($Mode,$In,$Out)
Add-Type -AssemblyName System.Drawing
$s=[Drawing.Bitmap]::new((Resolve-Path $In).Path); $h=[int]($s.Width/2)
$side=$s.Clone([Drawing.Rectangle]::new($h,0,$h,$h),'Format24bppRgb'); $m=$side.Clone(); $m.RotateFlip('RotateNoneFlipX')
if($Mode -eq 'mirror'){ $o=[Drawing.Bitmap]::new($s.Width,$s.Height); $g=[Drawing.Graphics]::FromImage($o); $g.DrawImage($s,0,0,$s.Width,$s.Height); $g.DrawImage($m,$h,$h,$h,$h); $g.Dispose(); $o.Save("$PWD\$Out") }
else { $s.Clone([Drawing.Rectangle]::new(0,0,$h,$h),'Format24bppRgb').Save("$PWD\$Out\front.png"); $side.Save("$PWD\$Out\side-a.png"); $s.Clone([Drawing.Rectangle]::new(0,$h,$h,$h),'Format24bppRgb').Save("$PWD\$Out\back.png"); $m.Save("$PWD\$Out\side-b.png") }
