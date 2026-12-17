param([string]$Job,[string]$Target)
Add-Type -AssemblyName System.Drawing
$row=Get-Content -LiteralPath $Job -Raw -Encoding UTF8 | ConvertFrom-Json
$bmp=[Drawing.Bitmap]::new(2400,300)
$g=[Drawing.Graphics]::FromImage($bmp)
$g.TextRenderingHint=[Drawing.Text.TextRenderingHint]::AntiAliasGridFit
$f=[Drawing.Font]::new('Nirmala UI',[float]$row.size,[Drawing.FontStyle]::Bold,[Drawing.GraphicsUnit]::Pixel)
$b=[Drawing.SolidBrush]::new([Drawing.ColorTranslator]::FromHtml([string]$row.color))
$g.DrawString([string]$row.text,$f,$b,[Drawing.PointF]::new(5,5),[Drawing.StringFormat]::GenericTypographic)
$bmp.Save($Target,[Drawing.Imaging.ImageFormat]::Png)
$b.Dispose()
$f.Dispose()
$g.Dispose()
$bmp.Dispose()
