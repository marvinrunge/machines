param([string]$Classic = (Join-Path $PSScriptRoot "..\classic"), [string[]]$Only = @(), [string[]]$Colours = @(), [switch]$Force,
      [switch]$ArmourOnly)
# The HD look's other races: the Meshy remakes are painted red (the red race's), so for blue, green and yellow each
# colour map's red paint turns to the race's colour, and classic/meshy/models/<race>/ gets every red export with its
# maps pointing there (tools/race_models.py).
#
# Red paint is a pixel whose hue lies near red and that is clearly coloured; it fades out over a band of hue and of
# saturation, so worn edges blend. Orange flames, yellow stripes, black, metal and gold are left as they are. The hue
# turns to the race's (the colours the original tinted its machines with: red 1,0,0, blue 0,0.3,1, green
# 0.82,1,0, yellow 1,0.83,0); saturation and brightness stay, as the original's tint left the grey picture's shading.
# Green is the exception: the original's lime lay too near yellow on the remade machines (the user, 2026-11-28), so
# it is a deep green (115 degrees) at three tenths of the paint's brightness.
#
# Each race has a second colour too (user 2026-12-08, tools/tripo-hd/style/races.txt: the original painted every
# race's texture on its own, red with yellow and orange, blue with red and white, green with red, yellow with dark
# blue). So the red race's second colour, bright yellow and orange details (lights, stripes, markings: a hue of about
# 35 to 62 degrees, fading out to 28 and 72, clearly coloured and bright), takes the race's second colour the same
# way: blue and green red, yellow a dark blue. Brown rust and grime (dark), gold and ochre (dull) stay as they are,
# and so do the armour's worn edges, and warning stripes, yellow and black in every race (user 2026-12-08: "Ja, gelb
# lassen"): slanted yellow bands between black ones, and a map of stripes alone (a folder named *stripe*).
# Machines without any warning stripes are named in $noStripes below: there every yellow detail turns (the Grunt 3's
# wheel discs, slanted crescents, passed for stripes, 2026-12-17; the Reaper 3's grilles and pinstripes).
# -ArmourOnly leaves the second colour out, as it was before.
#
#   powershell -File tools/race-recolour.ps1 [-Only grunt-1,knight-3] [-Colours green] [-Force] [-ArmourOnly]
$Only = @($Only | ForEach-Object { $_ -split "," } | Where-Object { $_ })  # "-File" hands a list over as one string
$Colours = @($Colours | ForEach-Object { $_ -split "," } | Where-Object { $_ })
Add-Type -AssemblyName System.Drawing
Add-Type -ReferencedAssemblies System.Drawing -TypeDefinition @"
using System; using System.Drawing; using System.Drawing.Imaging; using System.Runtime.InteropServices;
public static class RacePaint {
    // Hue in degrees from red within which paint counts fully, and where it has faded out.
    const double HueFull = 12, HueNone = 24;
    // Saturation below which a pixel is grey (metal, black, white), and above which it is paint.
    const double SatNone = 0.25, SatFull = 0.45;
    const double ValueNone = 0.06;
    // The red race's second colour: yellow and orange, by hue (full within, faded out at the outer edges), only where
    // it is strongly coloured and bright, so rust, grime, gold and ochre stay.
    const double SecondLow = 28, SecondLowFull = 35, SecondHighFull = 62, SecondHigh = 72;
    static double SecondSatNone = 0.45, SecondSatFull = 0.6, SecondValueNone = 0.45, SecondValueFull = 0.65;
    // A map with pale, worn yellow and no rust or ochre beside it: the yellow counts from a duller and darker tone on.
    public static void Pale(bool on) {
        SecondSatNone = on ? 0.28 : 0.45; SecondSatFull = on ? 0.4 : 0.6; SecondValueNone = on ? 0.2 : 0.45; SecondValueFull = on ? 0.35 : 0.65;
    }

    static double Smooth(double edge0, double edge1, double x) {
        double t = Math.Max(0, Math.Min(1, (x - edge0) / (edge1 - edge0)));
        return t * t * (3 - 2 * t);
    }

    // A colour of the given hue with the chroma and brightness of (c, max) scaled by value.
    static void At(double hue, double c, double max, double value, out double r, out double g, out double b) {
        double cv = c * value, hh = hue / 60, xx = cv * (1 - Math.Abs(hh % 2 - 1)), m = max * value - cv;
        if (hh < 1) { r = cv; g = xx; b = 0; }
        else if (hh < 2) { r = xx; g = cv; b = 0; }
        else if (hh < 3) { r = 0; g = cv; b = xx; }
        else if (hh < 4) { r = 0; g = xx; b = cv; }
        else if (hh < 5) { r = xx; g = 0; b = cv; }
        else { r = cv; g = 0; b = xx; }
        r += m; g += m; b += m;
    }

    public static void Recolour(Bitmap b, double targetHue, double value) { Recolour(b, targetHue, value, -1, 0); }

    // Warning stripes stay yellow and black in every race (user 2026-12-08: "Ja, gelb lassen"). Each patch of yellow
    // (pixels joined side by side) is measured by its spread: a stripe is a long band lying slanted, between 25 and 65
    // degrees from the picture's axes, at least twice as long as wide; a yellow light or slot is round or lies level.
    // Such patches, and two pixels round them (the band's soft edge), keep their colour; in a picture that is mostly
    // such bands, all its yellow does. Small stripes in an atlas, cut into islands and turned, are not always found.
    const int DarkBelow = 56;  // brightest channel under 0.22: black
    const byte Other = 0, Black = 1, Yellow = 2;
    static bool[] Stripes(byte[] kind, int w, int h) {
        var label = new int[w * h];
        var keep = new bool[w * h];
        var queue = new int[w * h];
        var members = new System.Collections.Generic.List<int>();
        int next = 0;
        double yellow = 0, banded = 0;
        for (int start = 0; start < w * h; start++) {
            if (kind[start] != Yellow || label[start] != 0) continue;
            next++;
            int head = 0, tail = 0;
            queue[tail++] = start; label[start] = next;
            double n = 0, sx = 0, sy = 0, sxx = 0, syy = 0, sxy = 0;
            members.Clear();
            while (head < tail) {
                int at = queue[head++], x = at % w, y = at / w;
                members.Add(at);
                n++; sx += x; sy += y; sxx += (double)x * x; syy += (double)y * y; sxy += (double)x * y;
                if (x > 0 && kind[at - 1] == Yellow && label[at - 1] == 0) { label[at - 1] = next; queue[tail++] = at - 1; }
                if (x < w - 1 && kind[at + 1] == Yellow && label[at + 1] == 0) { label[at + 1] = next; queue[tail++] = at + 1; }
                if (y > 0 && kind[at - w] == Yellow && label[at - w] == 0) { label[at - w] = next; queue[tail++] = at - w; }
                if (y < h - 1 && kind[at + w] == Yellow && label[at + w] == 0) { label[at + w] = next; queue[tail++] = at + w; }
            }
            yellow += n;
            if (n < 24) continue;
            double mx = sx / n, my = sy / n;
            double cxx = sxx / n - mx * mx, cyy = syy / n - my * my, cxy = sxy / n - mx * my;
            double root = Math.Sqrt((cxx - cyy) * (cxx - cyy) / 4 + cxy * cxy);
            double l1 = (cxx + cyy) / 2 + root, l2 = Math.Max(1e-6, (cxx + cyy) / 2 - root);
            double angle = Math.Abs(0.5 * Math.Atan2(2 * cxy, cxx - cyy) * 180 / Math.PI) % 90;
            if (Math.Sqrt(l1 / l2) < 2.0 || angle < 22 || angle > 68) continue;
            banded += n;
            foreach (int at in members) {
                int x = at % w, y = at / w;
                for (int yy = Math.Max(0, y - 2); yy <= Math.Min(h - 1, y + 2); yy++)
                    for (int xx = Math.Max(0, x - 2); xx <= Math.Min(w - 1, x + 2); xx++)
                        keep[yy * w + xx] = true;
            }
        }
        // A picture that is mostly such bands is a picture of stripes: its bits cut off at the edge or broken by wear
        // keep their yellow too.
        if (yellow > 0 && banded / yellow > 0.4)
            for (int at = 0; at < w * h; at++)
                if (kind[at] == Yellow) keep[at] = true;
        return keep;
    }
    // Pixels white in the mask (style/keep, made with the model) get the red race's colour back: its warning stripes and lamps.
    public static void Keep(Bitmap b, Bitmap red, Bitmap mask) {
        var all = new Rectangle(0, 0, b.Width, b.Height);
        var d = b.LockBits(all, ImageLockMode.ReadWrite, PixelFormat.Format24bppRgb);
        var o = red.LockBits(all, ImageLockMode.ReadOnly, PixelFormat.Format24bppRgb);
        var k = mask.LockBits(all, ImageLockMode.ReadOnly, PixelFormat.Format24bppRgb);
        byte[] db = new byte[d.Stride * b.Height], ob = new byte[db.Length], kb = new byte[db.Length];
        Marshal.Copy(d.Scan0, db, 0, db.Length); Marshal.Copy(o.Scan0, ob, 0, ob.Length); Marshal.Copy(k.Scan0, kb, 0, kb.Length);
        for (int i = 0; i < db.Length; i++) if (kb[i] > 127) db[i] = ob[i];
        Marshal.Copy(db, 0, d.Scan0, db.Length);
        b.UnlockBits(d); red.UnlockBits(o); mask.UnlockBits(k);
    }
    static double Hue(double r, double g, double bl, double max, double c) {
        double h = max == r ? 60 * (((g - bl) / c) % 6) : max == g ? 60 * ((bl - r) / c + 2) : 60 * ((r - g) / c + 4);
        return h < 0 ? h + 360 : h;
    }

    public static void Recolour(Bitmap b, double targetHue, double value, double secondHue, double secondValue) { Recolour(b, targetHue, value, secondHue, secondValue, true); }
    public static double[] StripeArea;
    // An orange halfway to red (hue 28 to 35) turned only in patches: with Amber on, it counts as the house amber, as if
    // amber_hue.py had been run on the map, but the red race's map stays as it is.
    public static bool Amber;
    // Yellow from this hue on is a warning stripe and stays, orange paint below it turns (0: off).
    public static double StripeHue;
    static double Ambered(double h) { return Amber && h > 14 && h < 43 ? h + (43 - h) * Smooth(14, 22, h) : h; }
    public static void Recolour(Bitmap b, double targetHue, double value, double secondHue, double secondValue, bool keepStripes) {
        var d = b.LockBits(new Rectangle(0, 0, b.Width, b.Height), ImageLockMode.ReadWrite, PixelFormat.Format24bppRgb);
        var px = new byte[d.Stride * b.Height];
        Marshal.Copy(d.Scan0, px, 0, px.Length);
        int width = b.Width, height = b.Height, stride = d.Stride;
        // Black and yellow, for finding warning stripes (see Stripes): the picture before it is painted.
        var kind = new byte[width * height];
        if (secondHue >= 0)
            for (int y = 0; y < height; y++)
                for (int x = 0; x < width; x++) {
                    int i = y * stride + x * 3;
                    double b0 = px[i] / 255.0, g0 = px[i + 1] / 255.0, r0 = px[i + 2] / 255.0;
                    double mx = Math.Max(r0, Math.Max(g0, b0)), c0 = mx - Math.Min(r0, Math.Min(g0, b0));
                    if (Math.Max(px[i], Math.Max(px[i + 1], px[i + 2])) < DarkBelow) kind[y * width + x] = Black;
                    else if (c0 > 0 && c0 / mx >= SecondSatNone && mx >= SecondValueNone) {
                        double h0 = Ambered(Hue(r0, g0, b0, mx, c0));
                        if (h0 >= SecondLowFull && h0 <= SecondHighFull) kind[y * width + x] = Yellow;
                    }
                }
        var stripes = secondHue >= 0 && keepStripes ? Stripes(kind, width, height) : new bool[width * height];
        // Stripes only inside StripeArea (x0, y0, x1, y1 as shares of the map, from the top left), when it is set:
        // grime-edged yellow patches elsewhere passed for stripes (Builder 3's neck, 2026-12-19).
        if (StripeArea != null)
            for (int y = 0; y < height; y++)
                for (int x = 0; x < width; x++) {
                    double fx = (x + 0.5) / width, fy = (y + 0.5) / height;
                    if (fx < StripeArea[0] || fx > StripeArea[2] || fy < StripeArea[1] || fy > StripeArea[3]) stripes[y * width + x] = false;
                }
        for (int y = 0; y < b.Height; y++)
            for (int x = 0; x < b.Width; x++) {
                int i = y * d.Stride + x * 3;
                double bl = px[i] / 255.0, g = px[i + 1] / 255.0, r = px[i + 2] / 255.0;
                double max = Math.Max(r, Math.Max(g, bl)), min = Math.Min(r, Math.Min(g, bl)), c = max - min;
                if (max < ValueNone || c <= 0) continue;
                double s = c / max;
                double h = max == r ? 60 * (((g - bl) / c) % 6) : max == g ? 60 * ((bl - r) / c + 2) : 60 * ((r - g) / c + 4);
                if (h < 0) h += 360;
                h = Ambered(h);
                double fromRed = Math.Min(h, 360 - h);
                double w = (1 - Smooth(HueFull, HueNone, fromRed)) * Smooth(SatNone, SatFull, s);
                double nr, ng, nb;
                if (w > 0) {
                    // The paint at the race's hue, its brightness (and so its chroma) scaled by the race's value.
                    At(targetHue, c, max, value, out nr, out ng, out nb);
                } else if (secondHue >= 0) {
                    w = Smooth(SecondLow, SecondLowFull, h) * (1 - Smooth(SecondHighFull, SecondHigh, h))
                        * Smooth(SecondSatNone, SecondSatFull, s) * Smooth(SecondValueNone, SecondValueFull, max);
                    if (StripeHue > 0) w *= 1 - Smooth(StripeHue - 4, StripeHue + 1, h);
                    if (w <= 0 || stripes[y * width + x]) continue;
                    At(secondHue, c, max, secondValue, out nr, out ng, out nb);
                } else continue;
                px[i + 2] = (byte)Math.Round(255 * Math.Min(1, r + w * (nr - r)));
                px[i + 1] = (byte)Math.Round(255 * Math.Min(1, g + w * (ng - g)));
                px[i] = (byte)Math.Round(255 * Math.Min(1, bl + w * (nb - bl)));
            }
        Marshal.Copy(px, 0, d.Scan0, px.Length);
        b.UnlockBits(d);
    }
}
"@
# A compile error in the code above does not stop the script: without this it would save every race map unpainted.
if (-not ("RacePaint" -as [type])) { throw "RacePaint did not compile; no maps written" }
# The races' hues and brightness: blue 0,0.3,1 is 222 degrees, yellow 1,0.83,0 is 50; green (the original's 0.82,1,0
# is 71) a deep green, see above. Then each race's second colour, hue and brightness: red for blue and green (as in
# their original stripes and markers), a dark blue for yellow.
$races = [ordered]@{ blue = @(222, 1.0, 0, 0.95); green = @(115, 0.3, 0, 0.85); yellow = @(50, 1.0, 225, 0.4) }
$jpeg = [System.Drawing.Imaging.ImageCodecInfo]::GetImageEncoders() | Where-Object { $_.MimeType -eq "image/jpeg" }
$quality = New-Object System.Drawing.Imaging.EncoderParameters 1
$quality.Param[0] = New-Object System.Drawing.Imaging.EncoderParameter ([System.Drawing.Imaging.Encoder]::Quality), 92L
$noStripes = "^aggressor-(2-assassin|3-(grunt|assassin))-|^administrator-([12]-boss-(torso|engine|engine-small|blade|steel)|5-commander-(hull|r_hv-klappen)|4-commander-(hull|launcher)|[23]-overseer-(hull|leg|dish))$|^wheel-hd$|^technician-arm$|^constructor-5-behemoth-hull$"
# Maps whose second colour is an orange near red (the Commander 5's dome and pod rims, the Overseers, 2026-12-21).
$amber = "^administrator-(5-commander-(hull|r_hv-klappen|fplat)|4-commander-(hull|launcher)|[23]-overseer-(hull|leg|dish))$|^constructor-[45]-behemoth-hull$"
# Maps with orange plates beside lemon yellow warning stripes: the hue the stripes begin at (Commander 4, 2026-12-21).
$stripeHues = @{ "administrator-4-commander-launcher" = 50.0; "constructor-4-behemoth-hull" = 48.0 }
# Maps whose yellow is pale and worn, on plain steel (the Overseer 3's legs came out in patches, 2026-12-21).
$pale = "^administrator-3-overseer-leg$"
# Maps whose yellow is all warning stripes (the Knights' multi launcher: worn bands on rim and fins, 2026-12-21).
$onlyStripes = "stripe|^aggressor-(4-knight-multi|[34]-ballista-launcher|2-grunt-flame-thrower)$"
# Maps whose warning stripes lie in one place: x0, y0, x1, y1 as shares of the map from its top left; yellow outside it
# turns like any other (Builder 3's hull: its neck's yellow patch, edged with grime, passed for a stripe, 2026-12-19).
$stripeAreas = @{ "constructor-3-builder-hull" = [double[]](0.62, 0.93, 0.88, 1.0) }
# Hand-built machines (2026-12-22): their stripes and lamps are known, tools/tripo-hd/style/keep/<folder>.png is white there and
# keeps the red race's colour; every other yellow of such a map turns, nothing is guessed.
$keepFolder = Join-Path $PSScriptRoot "tripo-hd\style\keep"
function Read-Rgb([string]$path) {
    $loaded = [System.Drawing.Image]::FromFile($path)
    $rgb = New-Object System.Drawing.Bitmap $loaded.Width, $loaded.Height, ([System.Drawing.Imaging.PixelFormat]::Format24bppRgb)
    $g = [System.Drawing.Graphics]::FromImage($rgb); $g.DrawImage($loaded, 0, 0, $loaded.Width, $loaded.Height); $g.Dispose(); $loaded.Dispose()
    return $rgb
}
$made = 0
foreach ($folder in Get-ChildItem (Join-Path $Classic "meshy\textures") -Directory) {
    if ($Only.Count -and $folder.Name -notin $Only) { continue }
    # The newest of albedo.jpg and albedo.png: a folder fitted anew can keep an older map of the other kind (Dozer hull 2026-12-19)
    $albedo = Get-ChildItem $folder.FullName -Filter "albedo.*" | Where-Object { $_.Extension -in ".jpg", ".png" } |
        Sort-Object LastWriteTime -Descending | Select-Object -First 1
    if (-not $albedo) { continue }
    foreach ($race in $races.Keys) {
        if ($Colours.Count -and $race -notin $Colours) { continue }
        $target = Join-Path $folder.FullName "albedo-$race.jpg"
        if ((Test-Path $target) -and -not $Force -and (Get-Item $target).LastWriteTime -gt $albedo.LastWriteTime) { continue }
        $loaded = [System.Drawing.Image]::FromFile($albedo.FullName)
        $bmp = New-Object System.Drawing.Bitmap $loaded.Width, $loaded.Height, ([System.Drawing.Imaging.PixelFormat]::Format24bppRgb)
        $g = [System.Drawing.Graphics]::FromImage($bmp); $g.DrawImage($loaded, 0, 0, $loaded.Width, $loaded.Height); $g.Dispose(); $loaded.Dispose()
        # A map of warning stripes alone (forged-stripes: yellow above, black below, the bands made by the mesh) keeps
        # its yellow whole.
        $keep = Join-Path $keepFolder "$($folder.Name).png"
        [RacePaint]::StripeArea = $stripeAreas[$folder.Name]
        [RacePaint]::StripeHue = [double]$stripeHues[$folder.Name]
        [RacePaint]::Amber = $folder.Name -match $amber
        [RacePaint]::Pale($folder.Name -match $pale)
        if ($ArmourOnly -or $folder.Name -match $onlyStripes) { [RacePaint]::Recolour($bmp, $races[$race][0], $races[$race][1]) }
        else { [RacePaint]::Recolour($bmp, $races[$race][0], $races[$race][1], $races[$race][2], $races[$race][3], ($folder.Name -notmatch $noStripes -and -not (Test-Path $keep))) }
        if (Test-Path $keep) {
            $red = Read-Rgb $albedo.FullName; $mask = Read-Rgb $keep
            if ($mask.Width -ne $bmp.Width -or $mask.Height -ne $bmp.Height) { throw "$($folder.Name): style/keep mask and map differ in size" }
            [RacePaint]::Keep($bmp, $red, $mask); $red.Dispose(); $mask.Dispose()
        }
        $bmp.Save($target, $jpeg, $quality)
        $bmp.Dispose()
        $made++
    }
}
"recoloured maps: $made"
