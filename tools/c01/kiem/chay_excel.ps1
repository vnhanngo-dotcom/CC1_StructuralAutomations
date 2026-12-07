# Chạy các trường hợp trong cases.json trên bản sao file C01, ghi kết quả ra JSON (không sửa file gốc).
param([string]$File, [string]$Cases, [string]$OutJson)
$ErrorActionPreference = 'Stop'
$cs = Get-Content -Raw -Encoding UTF8 $Cases | ConvertFrom-Json
$tmp = Join-Path $env:TEMP 'c01_test.xlsx'; Copy-Item $File $tmp -Force
$xl = New-Object -ComObject Excel.Application; $xl.Visible = $false; $xl.DisplayAlerts = $false
$res = @()
try {
  $wb = $xl.Workbooks.Open($tmp)
  foreach ($c in $cs) {
    foreach ($p in $c.PSObject.Properties) { if ($p.Name -ne 'ten') { $r = $wb.Names.Item($p.Name).RefersToRange; if ($p.Value -is [string]) { $r.Value2 = [string]$p.Value } else { $r.Value2 = [double]$p.Value } } }
    $sw = [Diagnostics.Stopwatch]::StartNew(); $xl.CalculateFull(); $sw.Stop()
    $o = [ordered]@{ ten = $c.ten; giay = $sw.Elapsed.TotalSeconds }
    foreach ($nm in 'KQ_FS','TT_Theta','TT_x','TT_eb','TT_es','TT_NB','TT_MB','NL_M33t','NL_M22t','NL_Md','VL_Rsc','TD_As') { $o[$nm] = $wb.Names.Item($nm).RefersToRange.Value2 }
    $tt = $wb.Worksheets.Item('TT'); $ur = $tt.UsedRange; $err = 0
    foreach ($cell in $ur.Cells) { if ($cell.Value2 -is [int]) { if ($cell.Text -like '#*' -and $cell.Text -ne '#N/A') { $err++ } } }
    $o['loi_TT'] = $err
    $res += ,$o
  }
  $wb.Close($false)
} finally { $xl.Quit(); [void][Runtime.InteropServices.Marshal]::ReleaseComObject($xl) }
$res | ConvertTo-Json | Out-File -Encoding utf8 $OutJson
