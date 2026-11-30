param(
    [Parameter(Mandatory = $true)][string]$File,
    [string]$Fixture = '',
    [string[]]$Cases = @('mau', 'test2', 'tl')
)
# Đối chiếu bảng tính dầm D01 với kết quả DCE trên 3 bộ số (file mẫu, test 2, TL).
# Làm trên BẢN SAO trong thư mục tạm: ghi đầu vào của từng bộ vào bản sao, cho Excel tính, rồi so.
# File gốc không bị đụng tới. Tìm cột TinhDam theo tiêu đề (nhóm hàng 15, tên hàng 16, đơn vị hàng 17),
# nên chạy được với mọi phiên bản dù cột bị chèn thêm.
# Mã thoát: 0 = khớp trong dung sai; 1 = có đại lượng lệch quá dung sai; 2 = lỗi chạy.
$ErrorActionPreference = 'Stop'
if (-not $Fixture) { $Fixture = Join-Path (Split-Path -Parent $MyInvocation.MyCommand.Path) '..\fixtures\dce_doi_chieu.json' }
function Set-T($c, [string]$v) { $c.Value2 = $v }
function Set-N($c, [double]$v) { $c.Value2 = $v }
function Set-Any($c, $v) {
    if ($null -eq $v -or [string]$v -eq '') { $c.ClearContents() | Out-Null; return }
    $d = 0.0
    if ($v -is [string] -and -not [double]::TryParse($v, [Globalization.NumberStyles]::Float, [Globalization.CultureInfo]::InvariantCulture, [ref]$d)) { Set-T $c $v } else { Set-N $c ([double]$v) }
}

# Dung sai theo đại lượng (%), kèm lý do đã biết khi lệch
$TOL = [ordered]@{
    M_tren = @(0.5, ''); Mu_tren = @(3, 'thép nén 2 lớp: a'' lấy theo trọng tâm'); Asyc_tren = @(0.5, ''); FS_tren = @(3, 'theo Mu')
    M_duoi = @(0.5, ''); Mu_duoi = @(3, 'thép nén 2 lớp: a'' lấy theo trọng tâm'); Asyc_duoi = @(0.5, ''); FS_duoi = @(3, 'theo Mu')
    Q = @(0.5, ''); Qmax = @(0.5, ''); Qbt = @(3, 'B22.5 nội suy Rbt = 0,975, DCE 1,0'); Qu = @(3, 'B22.5 nội suy Rbt = 0,975, DCE 1,0')
    T = @(0.5, ''); Tbt = @(1, ''); T1 = @(1, ''); Tm = @(1, ''); TQ = @(1, '')
    acrc_dh_tren = @(6, 'σs theo TCVN, anh Huy chốt'); acrc_dh_duoi = @(6, 'σs theo TCVN, anh Huy chốt'); acrc_nh_tren = @(6, 'σs theo TCVN, anh Huy chốt'); acrc_nh_duoi = @(6, 'σs theo TCVN, anh Huy chốt')
    f = @(2, 'B22.5 nội suy Eb')
}
# Vị trí đại lượng trong TinhDam: (tiền tố nhóm hàng 15, tiêu đề hàng 16, đơn vị hàng 17 hoặc $null = bất kỳ)
$OUT = @{
    M_tren = @('THÉP LỚP TRÊN', 'M', 'kN·m'); Mu_tren = @('THÉP LỚP TRÊN', 'Mu', 'kN·m'); Asyc_tren = @('THÉP LỚP TRÊN', 'As yc', 'cm²'); FS_tren = @('THÉP LỚP TRÊN', 'FS', $null)
    M_duoi = @('THÉP LỚP DƯỚI', 'M', 'kN·m'); Mu_duoi = @('THÉP LỚP DƯỚI', 'Mu', 'kN·m'); Asyc_duoi = @('THÉP LỚP DƯỚI', 'As yc', 'cm²'); FS_duoi = @('THÉP LỚP DƯỚI', 'FS', $null)
    Q = @('THÉP ĐAI', 'Q', 'kN'); Qmax = @('THÉP ĐAI', '[Qmax]', $null); Qbt = @('THÉP ĐAI', '[Qbt]', $null); Qu = @('THÉP ĐAI', '[Q]', $null)
    T = @('XOẮN', 'T', 'kN·m'); Tbt = @('XOẮN', '0,1Rb·b²h', $null); T1 = @('XOẮN', '[T1]', $null); Tm = @('XOẮN', '[Tm]', $null); TQ = @('XOẮN', '[TQ]', $null)
    acrc_dh_tren = @('NỨT LỚP TRÊN', 'acrc1 (DH)', $null); acrc_nh_tren = @('NỨT LỚP TRÊN', 'acrc2 (NH)', $null)
    acrc_dh_duoi = @('NỨT LỚP DƯỚI', 'acrc1 (DH)', $null); acrc_nh_duoi = @('NỨT LỚP DƯỚI', 'acrc2 (NH)', $null)
    f = @('VÕNG', 'f', 'mm')
}
$fx = Get-Content -Raw -Encoding UTF8 $Fixture | ConvertFrom-Json
$src = (Resolve-Path $File).Path
$xl = New-Object -ComObject Excel.Application; $xl.Visible = $false; $xl.DisplayAlerts = $false
$fail = 0
try {
    foreach ($cs in $fx.cases) {
        if ($Cases -notcontains $cs.ten) { continue }
        $tmp = Join-Path $env:TEMP ("tinhdam_doichieu_" + $cs.ten + ".xlsx"); Copy-Item $src $tmp -Force
        $wb = $xl.Workbooks.Open($tmp); $xl.Calculation = -4135
        try {
            # 1. vật liệu, tham số (tên vùng HS_*)
            foreach ($p in $cs.vat_lieu.PSObject.Properties) { Set-Any $wb.Names.Item($p.Name).RefersToRange $p.Value }
            # 2. LocNoiLuc: các hàng nội lực đã lọc, cột A..DK
            $ln = $wb.Worksheets.Item('LocNoiLuc')
            foreach ($p in $cs.locnoiluc.PSObject.Properties) { $r = [int]$p.Name; foreach ($row in $p.Value) { for ($j = 0; $j -lt $row.Count; $j++) { Set-Any $ln.Cells.Item($r, $j + 1) $row[$j] }; $r++ } }
            # 3. Bản đồ cột TinhDam theo tiêu đề
            $td = $wb.Worksheets.Item('TinhDam'); $lc = $td.UsedRange.Column + $td.UsedRange.Columns.Count - 1
            $h15 = $td.Range($td.Cells.Item(15, 1), $td.Cells.Item(15, $lc)).Value2
            $h16 = $td.Range($td.Cells.Item(16, 1), $td.Cells.Item(16, $lc)).Value2
            $h17 = $td.Range($td.Cells.Item(17, 1), $td.Cells.Item(17, $lc)).Value2
            $map = @(); $g = ''
            for ($j = 1; $j -le $lc; $j++) { if ([string]$h15[1, $j] -ne '') { $g = ([string]$h15[1, $j]).Trim() }; $map += , @($j, $g, ([string]$h16[1, $j]).Trim(), ([string]$h17[1, $j]).Trim()) }
            function Find-Col([string]$grp, [string]$head, $unit) {
                foreach ($m in $map) { if ($m[1].StartsWith($grp) -and $m[2] -ceq $head -and ($null -eq $unit -or $m[3] -eq $unit)) { return $m[0] } }
                throw "Khong tim thay cot TinhDam: nhom '$grp', tieu de '$head', don vi '$unit'"
            }
            $ci = @{ ten = (Find-Col 'THÔNG TIN CHUNG' 'Tên dầm-nhịp' $null); lbl = (Find-Col 'THÔNG TIN CHUNG' 'Nhãn ETABS' $null); pos = (Find-Col 'THÔNG TIN CHUNG' 'Vị trí' $null); L = (Find-Col 'THÔNG TIN CHUNG' 'L' $null)
                     nw = (Find-Col 'THÉP ĐAI' 'n' $null); dw = (Find-Col 'THÉP ĐAI' 'Đk' $null); sw = (Find-Col 'THÉP ĐAI' 'Sw' $null) }
            $bar = @{ T = @(); B = @() }
            foreach ($i in 1..5) { foreach ($k in 'n', 'd') { $bar.T += (Find-Col 'THÉP LỚP TRÊN' "$k$i" $null); $bar.B += (Find-Col 'THÉP LỚP DƯỚI' "$k$i" $null) } }
            # 4. Đầu vào TinhDam từ hàng 18
            $r = 18
            foreach ($row in $cs.tinhdam) {
                foreach ($k in 'ten', 'lbl', 'pos', 'L', 'nw', 'dw', 'sw') { Set-Any $td.Cells.Item($r, $ci[$k]) $row.$k }
                foreach ($S in 'T', 'B') { for ($q = 0; $q -lt 10; $q++) { Set-Any $td.Cells.Item($r, $bar[$S][$q]) $row.$S[$q] } }
                $r++
            }
            $xl.CalculateFull()
            # 5. So với kết quả DCE
            $n = if ($cs.so_hang_kiem) { [int]$cs.so_hang_kiem } else { $cs.ky_vong.Count }
            ""; "===== Bộ '$($cs.ten)': $($cs.mo_ta)"
            "{0,-14}{1,6}{2,12}  {3,-30}{4}" -f 'Đại lượng', 'số ô', 'lệch max', 'tại (DCE / CC1)', 'Kết quả'
            foreach ($k in $TOL.Keys) {
                $col = Find-Col $OUT[$k][0] $OUT[$k][1] $OUT[$k][2]
                $worst = 0.0; $where = ''; $cnt = 0; $known = @()
                for ($i = 0; $i -lt $n; $i++) {
                    $e = $cs.ky_vong[$i].$k; if ($null -eq $e) { continue }
                    $v = $td.Cells.Item(18 + $i, $col).Value2; if (-not ($v -is [double])) { $v = 0.0 }
                    $a = [double]$e; $b = [double]$v; $cnt++
                    if ($k -like 'acrc*' -and (([Math]::Abs($a) -lt 1e-9) -xor ([Math]::Abs($b) -lt 1e-9))) { $known += ("hàng {0}: DCE {1:G4} / CC1 {2:G4}" -f (18 + $i), $a, $b); continue }
                    if ([Math]::Abs($a) -lt 1e-3 -and [Math]::Abs($b) -lt 1e-3) { continue }
                    $d = [Math]::Abs($b - $a) / [Math]::Max([Math]::Abs($a), [Math]::Abs($b)) * 100
                    if ($d -gt $worst) { $worst = $d; $where = ("hàng {0}: {1:G5} / {2:G5}" -f (18 + $i), $a, $b) }
                }
                if ($cnt -eq 0) { continue }
                $ok = $worst -le [double]$TOL[$k][0]
                if (-not $ok) { $fail++ }
                $st = if ($ok) { 'khớp' + $(if ($worst -gt 0.5 -and $TOL[$k][1]) { ' (' + $TOL[$k][1] + ')' } else { '' }) } else { 'LỆCH > ' + $TOL[$k][0] + '%' }
                "{0,-14}{1,6}{2,11:N2}%  {3,-30}{4}" -f $k, $cnt, $worst, $where, $st
                foreach ($x in $known) { "{0,-14}{1,6}{2,12}  {3,-30}{4}" -f '', '', '', $x, 'khác điều kiện hình thành vết nứt (CC1 dùng M TTGH II, đã chốt)' }
            }
        } finally { $wb.Close($false); Remove-Item $tmp -Force -ErrorAction SilentlyContinue }
    }
} catch { "LỖI: " + $_.Exception.Message; $xl.Quit(); exit 2 }
$xl.Quit()
""; if ($fail -gt 0) { "KẾT LUẬN: $fail đại lượng lệch quá dung sai. Xem lại trước khi phát hành."; exit 1 } else { "KẾT LUẬN: khớp DCE trong dung sai ở mọi bộ đã chạy."; exit 0 }
