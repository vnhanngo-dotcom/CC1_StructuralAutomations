param([string]$SP, [string]$Base = (Join-Path $PSScriptRoot "..\..\templates\TCVN\B01_TCVN_RCBeam.xlsx"))
$ErrorActionPreference = 'Stop'
function Set-T($c, [string]$v) { $c.Value2 = $v }
function Set-N($c, [double]$v) { $c.Value2 = $v }
$cols = @{}; Import-Csv "$SP\d01\cols2.csv" | % { $cols[$_.key] = $_.col }
$nl = Get-Content -Raw -Encoding UTF8 "$SP\d01\test_noiluc.json" | ConvertFrom-Json
$base = (Resolve-Path $Base).Path  # mặc định bảng tính hiện hành; chỉ làm trên bản sao trong $SP
$cases = @(
  @{ name = 'test2'; nl = $nl.test2.vals; lbl = 'B1'; ten = 'B1-1'; L = 3.9;
     inp = @{ HS_CapBT = 'B22.5'; HS_ThepDoc = 'CB400-V'; HS_ThepDai8 = 'CB240-T'; HS_ThepDai10 = 'CB400-V'; HS_cTren = 30; HS_cDuoi = 30; HS_sLop = 30 };
     fs = 'As';
     bars = @( @{ T = @(3,20,2,18); B = @(3,20); s = 100 }, @{ T = @(3,20); B = @(3,20,2,18); s = 200 }, @{ T = @(3,20,2,18); B = @(3,20); s = 100 } ) },
  @{ name = 'tl'; nl = $nl.tl.vals; lbl = 'B40'; ten = 'TL.DX1-1'; L = 8.1;
     inp = @{ HS_CapBT = 'B30'; HS_ThepDoc = 'CB500-V'; HS_ThepDai8 = 'CB240-T'; HS_ThepDai10 = 'CB300-T'; HS_cTren = 25; HS_cDuoi = 25; HS_sLop = 30 };
     fs = 'Mu';
     bars = @( @{ T = @(3,20,2,16); B = @(3,16); s = 100 }, @{ T = @(3,20); B = @(3,16,2,16); s = 200 }, @{ T = @(3,20); B = @(3,16); s = 100 } ) }
)
$xl = New-Object -ComObject Excel.Application; $xl.Visible = $false; $xl.DisplayAlerts = $false
$lines = @()
try {
  foreach ($cs in $cases) {
    $out = "$SP\d01\test_$($cs.name).xlsx"; Copy-Item $base $out -Force
    $wb = $xl.Workbooks.Open($out); $xl.Calculation = -4135
    foreach ($k in $cs.inp.Keys) { $c = $wb.Names.Item($k).RefersToRange; $v = $cs.inp[$k]; if ($v -is [string]) { Set-T $c $v } else { Set-N $c $v } }
    try { Set-T $wb.Names.Item('HS_CachTinhFS').RefersToRange $cs.fs } catch { $lines += "$($cs.name)`tWARN`tHS_CachTinhFS: $($_.Exception.Message)" }
    # LocNoiLuc hàng 4 (B1) ← hàng nội lực DCE
    $ln = $wb.Worksheets.Item('LocNoiLuc')
    for ($j = 0; $j -lt 115; $j++) { $v = [string]$cs.nl[$j]; $cell = $ln.Cells.Item(4, $j + 1); if ($v -eq '') { $cell.ClearContents() | Out-Null } else { $d = 0.0; if ([double]::TryParse($v, [ref]$d)) { Set-N $cell $d } else { Set-T $cell $v } } }
    $td = $wb.Worksheets.Item('TinhDam')
    for ($i = 0; $i -lt 3; $i++) {
      $r = 18 + $i; $b = $cs.bars[$i]
      Set-T $td.Range("$($cols['ten'])$r") $cs.ten; Set-T $td.Range("$($cols['lbl'])$r") $cs.lbl; Set-N $td.Range("$($cols['L'])$r") $cs.L
      foreach ($S in 'T', 'B') { $arr = $b[$S]; for ($q = 1; $q -le 5; $q++) { $nc = $cols["$S" + "n$q"]; $dc = $cols["$S" + "d$q"]; if (2*$q -le $arr.Count) { Set-N $td.Range("$nc$r") $arr[2*$q-2]; Set-N $td.Range("$dc$r") $arr[2*$q-1] } else { $td.Range("$nc$r").ClearContents() | Out-Null; $td.Range("$dc$r").ClearContents() | Out-Null } } }
      Set-N $td.Range("$($cols['nw'])$r") 2; Set-N $td.Range("$($cols['dw'])$r") 8; Set-N $td.Range("$($cols['sw'])$r") $b.s
    }
    $xl.CalculateFull()
    foreach ($k in $cols.Keys) { $v = $td.Range("$($cols[$k])18:$($cols[$k])20").Value2; $lines += "$($cs.name)`t$k`t$($v[1,1])`t$($v[2,1])`t$($v[3,1])" }
    $lines += "$($cs.name)`tVL`tRb=$($wb.Names.Item('VL_Rb').RefersToRange.Value2) Rbt=$($wb.Names.Item('VL_Rbt').RefersToRange.Value2) Rbser=$($wb.Names.Item('VL_Rbser').RefersToRange.Value2) Rbtser=$($wb.Names.Item('VL_Rbtser').RefersToRange.Value2) Eb=$($wb.Names.Item('VL_Eb').RefersToRange.Value2) Rs=$($wb.Names.Item('VL_Rs').RefersToRange.Value2) Rsw8=$($wb.Names.Item('VL_Rsw8').RefersToRange.Value2)"
    $xl.Calculation = -4105; $wb.Save(); $wb.Close($false)
  }
} finally { $xl.Quit() }
$lines | Out-File -Encoding utf8 "$SP\d01\test_results.tsv"
"ok " + $lines.Count
