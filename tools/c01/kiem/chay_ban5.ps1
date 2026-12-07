param([string]$Ban5, [string]$Ban1, [string]$Cases, [string]$Plan, [string]$OutJson)
# Kiểm bản 5 trên bản sao (không sửa file gốc). Với mỗi tiết diện trong cases (ban5_cases.py):
#   - VBA bản 5: nhập thông số vào Report, dán tổ hợp vào NoiLuc (bảng ETABS), chạy ChayNL, đọc KetQua;
#   - TinhCot bản 5: nhập P theo ETABS (âm nén) từng tổ hợp, đọc KQ_FS;
#   - TinhCot bản 1: cùng số liệu, nhập N = −P (nén dương), đọc KQ_FS.
# $Plan: ke_hoach.json của dung_ban5.ps1 (hàng các ô nhập ở Report).
$ErrorActionPreference = 'Stop'
$cs = Get-Content -Raw -Encoding UTF8 $Cases | ConvertFrom-Json
$rr = (Get-Content -Raw -Encoding UTF8 $Plan | ConvertFrom-Json).rp_rows
$dir = [IO.Path]::GetDirectoryName($OutJson)
$t5 = Join-Path $dir 'kiem_ban5.xlsm'; $t1 = Join-Path $dir 'kiem_ban1.xlsx'
Copy-Item $Ban5 $t5 -Force; Copy-Item $Ban1 $t1 -Force

function Dat($wb, [string]$ten, $v) { $r = $wb.Names.Item($ten).RefersToRange; if ($v -is [string]) { $r.Value2 = [string]$v } else { $r.Value2 = [double]$v } }
function Doc($wb, [string]$ten) { $wb.Names.Item($ten).RefersToRange.Value2 }
function Nhap-TC($wb, $t) {
    foreach ($p in @(@('TD_Cx','Cx'), @('TD_Cy','Cy'), @('TD_c','c'), @('TD_nX','nX'), @('TD_nY','nY'), @('TD_d','d'), @('TD_H','H'),
                     @('TD_PsiX','psiX'), @('TD_PsiY','psiY'), @('VL_CapBT','CapBT'), @('VL_Thep','Thep'), @('VL_gb1','gb1'), @('VL_gb3','gb3'),
                     @('VL_NganHan','NganHan'), @('TD_PhiL','PhiL'), @('TD_E0Hai','E0Hai'))) { Dat $wb $p[0] $t.($p[1]) }
    Dat $wb 'TD_Loai' 'Cột'
}

$out = [ordered]@{}
$xl = New-Object -ComObject Excel.Application
$xl.Visible = $false; $xl.DisplayAlerts = $false; $xl.AutomationSecurity = 1
try {
    # ---- VBA bản 5 ----
    $wb = $xl.Workbooks.Open($t5); $rp = $wb.Worksheets.Item('Report'); $nl = $wb.Worksheets.Item('NoiLuc'); $kq = $wb.Worksheets.Item('KetQua')
    foreach ($c in $cs) {
        $t = $c.td; $to = @($c.to); $n = $to.Count
        $o = @{ Cx = "D$($rr.Cx)"; Cy = "D$($rr.Cy)"; c = "D$($rr.c)"; nX = "D$($rr.nXY)"; nY = "E$($rr.nXY)"; d = "D$($rr.d)"; H = "D$($rr.H)"
                psiX = "D$($rr.psi)"; psiY = "E$($rr.psi)"; CapBT = "D$($rr.CapBT)"; Thep = "D$($rr.Thep)"; gb1 = "D$($rr.gb)"; gb3 = "E$($rr.gb)"
                NganHan = "D$($rr.NganHan)"; PhiL = "D$($rr.PhiL)"; E0Hai = "D$($rr.E0Hai)" }
        foreach ($k in $o.Keys) { $v = $t.$k; if ($v -is [string]) { $rp.Range($o[$k]).Value2 = [string]$v } else { $rp.Range($o[$k]).Value2 = [double]$v } }
        $last = [Math]::Max(13, $nl.Cells.Item($nl.Rows.Count, 1).End(-4162).Row)
        [void]$nl.Range("A13:P$last").ClearContents()
        $a = New-Object 'object[,]' $n, 16
        for ($i = 0; $i -lt $n; $i++) {
            $a[$i,0] = 'Story1'; $a[$i,1] = [string]$t.ten; $a[$i,3] = [string]$to[$i].th; $a[$i,4] = 'Combination'
            $a[$i,6] = [double]0; $a[$i,7] = [double]$to[$i].P; $a[$i,11] = [double]$to[$i].M2; $a[$i,12] = [double]$to[$i].M3
        }
        $nl.Range('A13').Resize($n, 16).Value2 = $a
        [void]$xl.Run('ChayNL', $false, 1)
        $v = $kq.Range("A8").Resize($n, 20).Value2
        $vb = @(); for ($i = 1; $i -le $n; $i++) { $vb += ,@($v[$i,19], $v[$i,12], $v[$i,13]) }
        $out[$t.ten] = [ordered]@{ vba = $vb; kiem = [string]$nl.Range('B6').Value2 }
        Write-Host "$($t.ten): VBA xong. $($nl.Range('B6').Value2)"
    }
    # ---- TinhCot bản 5 ----
    $xl.Calculation = -4135
    foreach ($c in $cs) {
        $t = $c.td; Nhap-TC $wb $t; $fs = @()
        foreach ($x in @($c.to)) { Dat $wb 'NL_P' $x.P; Dat $wb 'NL_M22' $x.M2; Dat $wb 'NL_M33' $x.M3; $xl.Calculate(); $fs += ,(Doc $wb 'KQ_FS') }
        $out[$t.ten]['tc5'] = $fs
        Write-Host "$($t.ten): TinhCot bản 5 xong"
    }
    $wb.Close($false)
    # ---- TinhCot bản 1 ----
    $wb = $xl.Workbooks.Open($t1); $xl.Calculation = -4135
    foreach ($c in $cs) {
        $t = $c.td; Nhap-TC $wb $t; $fs = @()
        foreach ($x in @($c.to)) { Dat $wb 'NL_N' (-[double]$x.P); Dat $wb 'NL_M22' $x.M2; Dat $wb 'NL_M33' $x.M3; $xl.Calculate(); $fs += ,(Doc $wb 'KQ_FS') }
        $out[$t.ten]['tc1'] = $fs
        Write-Host "$($t.ten): TinhCot bản 1 xong"
    }
    $wb.Close($false)
} finally { $xl.Quit(); [void][Runtime.InteropServices.Marshal]::ReleaseComObject($xl); [GC]::Collect(); [GC]::WaitForPendingFinalizers() }
$out | ConvertTo-Json -Depth 6 | Set-Content -Encoding UTF8 $OutJson
"Đã ghi $OutJson"
