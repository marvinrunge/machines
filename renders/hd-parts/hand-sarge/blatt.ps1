# blatt.ps1 <list file> <out.png> <columns> <tile px>: tiles with a label under each, no queue needed. list line: picture|x|y|w|h|title|text|colour   (x..h in pixels of the picture)
param($List, $Out, [int]$Cols, [int]$S, $Head = "")
Add-Type -AssemblyName System.Drawing
$L = Get-Content $List -Encoding UTF8 | ? { $_ }; $T = 74; $H0 = 0; if ($Head) { $H0 = 70 }; $rows = [math]::Ceiling($L.Count / $Cols)
$B = New-Object Drawing.Bitmap ($Cols * $S), ($rows * ($S + $T) + $H0); $G = [Drawing.Graphics]::FromImage($B); $G.Clear([Drawing.Color]::FromArgb(143, 145, 148)); $G.InterpolationMode = "HighQualityBicubic"; $G.TextRenderingHint = "AntiAliasGridFit"
$F1 = New-Object Drawing.Font "Segoe UI", 17, "Bold", "Pixel"; $F2 = New-Object Drawing.Font "Segoe UI", 15, "Regular", "Pixel"; $F0 = New-Object Drawing.Font "Segoe UI", 34, "Bold", "Pixel"; $C = New-Object Drawing.StringFormat; $C.Alignment = "Center"; $K = [Drawing.Brushes]::Black
if ($Head) { $G.DrawString($Head, $F0, $K, 16, 12) }
$i = 0; $P = @{}
foreach ($z in $L) { $a = $z.Split("|"); if (-not $P[$a[0]]) { $P[$a[0]] = [Drawing.Image]::FromFile($a[0]) }; $x = ($i % $Cols) * $S; $y = $H0 + [math]::Floor($i / $Cols) * ($S + $T)
  $G.DrawImage($P[$a[0]], (New-Object Drawing.Rectangle $x, $y, $S, $S), [int]$a[1], [int]$a[2], [int]$a[3], [int]$a[4], "Pixel")
  if ($a[5]) { $b2 = $K; if ($a[7]) { $b2 = New-Object Drawing.SolidBrush ([Drawing.ColorTranslator]::FromHtml($a[7])); $G.FillRectangle($b2, $x + 6, $y + $S - 2, $S - 12, 5) }
    $G.DrawString($a[5], $F1, $K, (New-Object Drawing.RectangleF $x, ($y + $S + 5), $S, 24), $C); $G.DrawString($a[6], $F2, $K, (New-Object Drawing.RectangleF ($x + 4), ($y + $S + 28), ($S - 8), 44), $C) }
  $i++ }
$B.Save($Out)
