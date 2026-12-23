# blatt.ps1 <out> <columns> <px> <picture=label>...   labelled sheet, each picture cut to its machine; a leading + keeps the scale of the one before
param([string]$out,[int]$n,[int]$s,[Parameter(ValueFromRemainingArguments=$true)]$c)
Add-Type -AssemblyName System.Drawing
Add-Type -ReferencedAssemblies System.Drawing -TypeDefinition @'
using System; using System.Drawing; using System.Drawing.Imaging; using System.Runtime.InteropServices;
public static class Cut { public static Rectangle Box(Bitmap b){ var d=b.LockBits(new Rectangle(0,0,b.Width,b.Height),ImageLockMode.ReadOnly,PixelFormat.Format32bppArgb); var p=new byte[d.Stride*b.Height]; Marshal.Copy(d.Scan0,p,0,p.Length); b.UnlockBits(d);
int x0=b.Width,y0=b.Height,x1=0,y1=0; for(int y=0;y<b.Height;y++) for(int x=0;x<b.Width;x++){ int i=y*d.Stride+x*4; if(p[i+3]>20&&(p[i]<215||p[i+1]<215||p[i+2]<215)){ if(x<x0)x0=x; if(x>x1)x1=x; if(y<y0)y0=y; if(y>y1)y1=y; } } return x1<x0?new Rectangle(0,0,b.Width,b.Height):Rectangle.FromLTRB(x0,y0,x1+1,y1+1);} }
'@
$B='C:/Projekte/machines/renders/hd-parts/rad/bild/'; $L=56; $r=[Math]::Ceiling($c.Count/$n); $o=New-Object Drawing.Bitmap ($n*$s),($r*($s+$L)); $g=[Drawing.Graphics]::FromImage($o); $g.Clear('White'); $g.InterpolationMode='HighQualityBicubic'; $g.TextRenderingHint='AntiAlias'; $f=New-Object Drawing.Font 'Arial',22; $sf=New-Object Drawing.StringFormat; $sf.Alignment='Center'; $k=0; $m=1
foreach($q in $c){$e=$q.LastIndexOf('='); $p=$q.Substring(0,$e); $t=$q.Substring($e+1).Replace('_',' '); $keep=$p.StartsWith('+'); $p=$p.TrimStart('+'); if($p -notmatch ':'){$p=$B+$p+'.png'}; $i=New-Object Drawing.Bitmap $p; $z=[Cut]::Box($i); if(-not $keep){$m=($s-30)/[Math]::Max($z.Width,$z.Height)}; $w=$z.Width*$m; $h=$z.Height*$m; $x=($k%$n)*$s; $y=[Math]::Floor($k/$n)*($s+$L)
$g.DrawString($t,$f,[Drawing.Brushes]::Black,(New-Object Drawing.RectangleF $x,($y+8),$s,44),$sf); $g.DrawImage($i,(New-Object Drawing.RectangleF ($x+($s-$w)/2),($y+$L+($s-$h)/2),$w,$h),(New-Object Drawing.RectangleF $z.X,$z.Y,$z.Width,$z.Height),'Pixel'); $i.Dispose(); $k++}
$o.Save($out); "sheet $($o.Width) x $($o.Height)"
