# blatt.ps1 <out name> <columns> <tile px> <picture>[@x0,y0,x1,y1]=<label_with_underscores>...   labelled sheet without Blender: every picture is cut to its machine (white rim off) and fitted into its tile
Add-Type -AssemblyName System.Drawing
$B = 'C:\Projekte\machines\renders\hd-parts\rad\bild\'; $n = [int]$args[1]; $s = [int]$args[2]; $L = 70; $tiles = @($args | Select-Object -Skip 3); $r = [Math]::Ceiling($tiles.Count / $n)
$O = New-Object Drawing.Bitmap ($n * $s), ([int]$r * ($s + $L)); $g = [Drawing.Graphics]::FromImage($O); $g.Clear([Drawing.Color]::White); $g.InterpolationMode = 'HighQualityBicubic'; $g.TextRenderingHint = 'AntiAliasGridFit'
for ($k = 0; $k -lt $tiles.Count; $k++) {
    $f, $t = $tiles[$k] -split '=', 2; $f, $c = $f -split '@', 2; $f = $f.TrimStart(); if ($f -notmatch ':') { $f = $B + $f + '.png' }
    $q = New-Object Drawing.Bitmap $f; if ($c) { $c = $c -split ',' | ForEach-Object { [double]::Parse($_, [Globalization.CultureInfo]::InvariantCulture) } } else { $c = 0, 0, 1, 1 }
    $x0 = [int]($c[0] * $q.Width); $y0 = [int]($c[1] * $q.Height); $x1 = [int]($c[2] * $q.Width) - 1; $y1 = [int]($c[3] * $q.Height) - 1
    # the rim is looked for on a small copy
    $m = 256; $z = New-Object Drawing.Bitmap $m, $m; $h = [Drawing.Graphics]::FromImage($z); $h.Clear([Drawing.Color]::White); $h.DrawImage($q, (New-Object Drawing.Rectangle 0, 0, $m, $m), $x0, $y0, ($x1 - $x0 + 1), ($y1 - $y0 + 1), 'Pixel'); $h.Dispose(); $a = $m; $b2 = $m; $d = 0; $e = 0
    for ($y = 0; $y -lt $m; $y++) { for ($x = 0; $x -lt $m; $x++) { $p = $z.GetPixel($x, $y); if ([Math]::Min($p.R, [Math]::Min($p.G, $p.B)) -lt 235) { if ($x -lt $a) { $a = $x }; if ($x -gt $d) { $d = $x }; if ($y -lt $b2) { $b2 = $y }; if ($y -gt $e) { $e = $y } } } }
    $z.Dispose(); $w0 = $x1 - $x0 + 1; $h0 = $y1 - $y0 + 1; $sx = $x0 + [Math]::Max(0, $a - 2) / $m * $w0; $sy = $y0 + [Math]::Max(0, $b2 - 2) / $m * $h0; $sw = [Math]::Min($m, $d - $a + 5) / $m * $w0; $sh = [Math]::Min($m, $e - $b2 + 5) / $m * $h0
    $v = [Math]::Min(($s - 40) / $sw, ($s - 40) / $sh); $cx = ($k % $n) * $s; $cy = [Math]::Floor($k / $n) * ($s + $L)
    $g.DrawImage($q, (New-Object Drawing.RectangleF ($cx + ($s - $sw * $v) / 2), ($cy + $L + ($s - $sh * $v) / 2), ($sw * $v), ($sh * $v)), (New-Object Drawing.RectangleF $sx, $sy, $sw, $sh), 'Pixel'); $q.Dispose()
    $t = $t -replace '_', ' '; $u = 30; do { $F = New-Object Drawing.Font 'Segoe UI', $u; $w = $g.MeasureString($t, $F).Width; $u-- } while ($w -gt $s - 20)
    $g.DrawString($t, $F, [Drawing.Brushes]::Black, ($cx + ($s - $w) / 2), ($cy + 10))
}
$O.Save($B + $args[0] + '.png'); "$($args[0]) $($O.Width) x $($O.Height)"
