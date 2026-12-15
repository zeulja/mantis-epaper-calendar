# 큰 날짜용 고해상도 숫자 글꼴(Adafruit GFX GFXfont, 1bit)을 Windows 글꼴로 만든다.
# 사용: powershell -ExecutionPolicy Bypass -File make_big_digits.ps1 [-Font "Arial"] [-Px 140] [-Out ..\EpaperMonthDayClock\BigDigits.h]
param([string]$Font = 'Arial', [int]$Px = 140, [string]$Out = '')
$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.Drawing
if (-not $Out) { $Out = Join-Path (Split-Path -Parent (Split-Path -Parent $MyInvocation.MyCommand.Path)) 'EpaperMonthDayClock\BigDigits.h' }

$f   = New-Object System.Drawing.Font($Font, [single]$Px, [System.Drawing.FontStyle]::Bold, [System.Drawing.GraphicsUnit]::Pixel)
$fam = $f.FontFamily
$st  = [System.Drawing.FontStyle]::Bold
$asc = [int][math]::Round($Px * $fam.GetCellAscent($st) / $fam.GetEmHeight($st))
$lineH = [int][math]::Round($Px * $fam.GetLineSpacing($st) / $fam.GetEmHeight($st))
$W = $Px * 2; $H = $Px * 2; $ox = [int]($Px / 2)   # 그리기 원점 여유
$fmt = [System.Drawing.StringFormat]::GenericTypographic

$bytes = New-Object System.Collections.Generic.List[byte]
$glyphs = @()
foreach ($code in 48..57) {
  $ch = [string][char]$code
  $bmp = New-Object System.Drawing.Bitmap($W, $H)
  $g = [System.Drawing.Graphics]::FromImage($bmp)
  $g.Clear([System.Drawing.Color]::White)
  $g.TextRenderingHint = [System.Drawing.Text.TextRenderingHint]::AntiAliasGridFit
  $g.DrawString($ch, $f, [System.Drawing.Brushes]::Black, [single]$ox, [single]0, $fmt)
  $adv = [int][math]::Round($g.MeasureString($ch, $f, 1000, $fmt).Width)
  $g.Dispose()
  # 잉크 영역 찾기 (밝기 50% 기준으로 1bit)
  $minX = $W; $minY = $H; $maxX = -1; $maxY = -1
  $ink = New-Object 'bool[,]' $W, $H
  for ($y = 0; $y -lt $H; $y++) { for ($x = 0; $x -lt $W; $x++) {
    if ($bmp.GetPixel($x, $y).R -lt 128) { $ink[$x, $y] = $true
      if ($x -lt $minX) { $minX = $x }; if ($x -gt $maxX) { $maxX = $x }
      if ($y -lt $minY) { $minY = $y }; if ($y -gt $maxY) { $maxY = $y } } } }
  $bmp.Dispose()
  $gw = $maxX - $minX + 1; $gh = $maxY - $minY + 1
  $off = $bytes.Count
  $acc = 0; $n = 0
  for ($y = $minY; $y -le $maxY; $y++) { for ($x = $minX; $x -le $maxX; $x++) {
    $acc = ($acc -shl 1) -bor [int]$ink[$x, $y]; $n++
    if ($n -eq 8) { $bytes.Add([byte]$acc); $acc = 0; $n = 0 } } }
  if ($n -gt 0) { $bytes.Add([byte](($acc -shl (8 - $n)) -band 0xFF)) }
  $glyphs += ,@($off, $gw, $gh, $adv, ($minX - $ox), ($minY - $asc), $ch)
}

$sb = New-Object System.Text.StringBuilder
[void]$sb.AppendLine("// 자동 생성: tools/make_big_digits.ps1 ($Font Bold, ${Px}px, 숫자 0-9). 직접 고치지 마세요.")
[void]$sb.AppendLine('#pragma once')
[void]$sb.AppendLine('const uint8_t BigDigitsBitmaps[] PROGMEM = {')
for ($i = 0; $i -lt $bytes.Count; $i += 16) {
  $row = ($bytes.GetRange($i, [math]::Min(16, $bytes.Count - $i)) | ForEach-Object { '0x{0:X2}' -f $_ }) -join ', '
  [void]$sb.AppendLine("  $row,")
}
[void]$sb.AppendLine('};')
[void]$sb.AppendLine('const GFXglyph BigDigitsGlyphs[] PROGMEM = {')
foreach ($q in $glyphs) { [void]$sb.AppendLine(("  {{ {0,6}, {1,3}, {2,3}, {3,3}, {4,4}, {5,5} }},   // '{6}'" -f $q)) }
[void]$sb.AppendLine('};')
[void]$sb.AppendLine("const GFXfont BigDigits PROGMEM = { (uint8_t*)BigDigitsBitmaps, (GFXglyph*)BigDigitsGlyphs, 0x30, 0x39, $lineH };")
[IO.File]::WriteAllText($Out, $sb.ToString(), (New-Object Text.UTF8Encoding $false))
"wrote $Out : $($bytes.Count) bytes; glyph '3' = $($glyphs[3][1])x$($glyphs[3][2]) px"
