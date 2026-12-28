# nah.ps1 <tile px> <columns> <picture of rad/bild without .png>:<x0>:<y0>:<x1>:<y1> ...  -> rad/bild/hand-hornet-nah.png
Add-Type -AssemblyName System.Drawing
$W = "C:\Projekte\machines\renders\hd-parts\rad\bild\"; $s = [int]$args[0]; $c = [int]$args[1]; $L = $args[2..($args.Count - 1)]; $r = [math]::Ceiling($L.Count / $c)
$o = New-Object System.Drawing.Bitmap ($c * $s), ([int]$r * $s); $g = [System.Drawing.Graphics]::FromImage($o); $g.Clear([System.Drawing.Color]::White); $g.InterpolationMode = 'HighQualityBicubic'; $k = 0
foreach ($j in $L) {
  $p = $j.Split(':'); $i = [System.Drawing.Image]::FromFile($W + $p[0] + '.png'); $f = $p[1..4] | ForEach-Object { [double]::Parse($_, [Globalization.CultureInfo]::InvariantCulture) }
  $src = New-Object System.Drawing.RectangleF ([single]($f[0] * $i.Width)), ([single]($f[1] * $i.Height)), ([single](($f[2] - $f[0]) * $i.Width)), ([single](($f[3] - $f[1]) * $i.Height)); $m = [math]::Min($s / $src.Width, $s / $src.Height)
  $dst = New-Object System.Drawing.RectangleF ([single](($k % $c) * $s)), ([single]([math]::Floor($k / $c) * $s)), ([single]($src.Width * $m)), ([single]($src.Height * $m)); $g.DrawImage($i, $dst, $src, [System.Drawing.GraphicsUnit]::Pixel); $i.Dispose(); $k++
}
$n = if ($env:NAH) { $env:NAH } else { "hand-hornet-nah" }; $o.Save($W + $n + ".png"); $o.Dispose()
