param($In, $Out, $Y, $H)
Add-Type -AssemblyName System.Drawing; $A = [Drawing.Image]::FromFile($In); $B = New-Object Drawing.Bitmap $A.Width, $H; $G = [Drawing.Graphics]::FromImage($B); $G.DrawImage($A, (New-Object Drawing.Rectangle 0, 0, $A.Width, $H), 0, $Y, $A.Width, $H, "Pixel"); $B.Save($Out)
