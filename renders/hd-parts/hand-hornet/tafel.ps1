# tafel.ps1 <out> <tile px> <columns> <heading> <picture>=<label>[=<metres wide>]...   pictures under rad/bild (without .png) with labels; metres: all such tiles in one scale, standing on the same line
Add-Type -AssemblyName System.Drawing
$W = "C:\Projekte\machines\renders\hd-parts\rad\bild\"; $s = [int]$args[1]; $c = [int]$args[2]; $L = $args[4..($args.Count - 1)]; $r = [math]::Ceiling($L.Count / $c); $t = 50; $h = 70
$o = New-Object System.Drawing.Bitmap ($c * $s), ([int]($r * ($s + $t) + $h)); $g = [System.Drawing.Graphics]::FromImage($o); $g.Clear([System.Drawing.Color]::White); $g.InterpolationMode = 'HighQualityBicubic'; $g.TextRenderingHint = 'AntiAliasGridFit'
$F = New-Object System.Drawing.Font "Segoe UI", 20; $F2 = New-Object System.Drawing.Font "Segoe UI Semibold", 28; $b = [System.Drawing.Brushes]::Black; $m = New-Object System.Drawing.StringFormat; $m.Alignment = 'Center'; $g.DrawString($args[3], $F2, $b, [single]20, [single]10); $k = 0
$most = ($L | ForEach-Object { $q = $_.Split('='); if ($q.Count -gt 2) { [double]::Parse($q[2], [Globalization.CultureInfo]::InvariantCulture) } } | Measure-Object -Maximum).Maximum
foreach ($j in $L) {
  $p = $j.Split('='); $x = ($k % $c) * $s; $y = $h + [math]::Floor($k / $c) * ($s + $t); $k++
  if ($p[0]) {
    $i = [System.Drawing.Image]::FromFile($W + $p[0] + '.png')
    if ($p.Count -gt 2) {
      $n = 400; $e = New-Object System.Drawing.Bitmap $i, $n, $n; $x0 = $n; $x1 = 0; $y0 = $n; $y1 = 0
      for ($u = 0; $u -lt $n; $u++) { for ($v = 0; $v -lt $n; $v++) { $q = $e.GetPixel($u, $v); if ($q.A -gt 40 -and ($q.R + $q.G + $q.B) -lt 690) { if ($u -lt $x0) { $x0 = $u }; if ($u -gt $x1) { $x1 = $u }; if ($v -lt $y0) { $y0 = $v }; if ($v -gt $y1) { $y1 = $v } } } }
      $z = $i.Width / $n; $src = New-Object System.Drawing.RectangleF ([single](($x0 - 1) * $z)), ([single](($y0 - 1) * $z)), ([single](($x1 - $x0 + 3) * $z)), ([single](($y1 - $y0 + 3) * $z)); $w_ = [double]::Parse($p[2], [Globalization.CultureInfo]::InvariantCulture) / $most * $s * .74; $h_ = $w_ * $src.Height / $src.Width; $e.Dispose()
      $dst = New-Object System.Drawing.RectangleF ([single]($x + ($s - $w_) / 2)), ([single]($y + $s - 20 - $h_)), ([single]$w_), ([single]$h_)
    } else { $src = New-Object System.Drawing.RectangleF 0, 0, $i.Width, $i.Height; $f_ = [math]::Min($s / $i.Width, $s / $i.Height); $dst = New-Object System.Drawing.RectangleF ([single]($x + ($s - $i.Width * $f_) / 2)), ([single]$y), ([single]($i.Width * $f_)), ([single]($i.Height * $f_)) }
    $g.DrawImage($i, $dst, $src, [System.Drawing.GraphicsUnit]::Pixel); $i.Dispose()
  }
  $g.DrawString($p[1], $F, $b, [single]($x + $s / 2), [single]($y + $s + 4), $m)
}
$o.Save($W + $args[0] + ".png"); $o.Dispose()
