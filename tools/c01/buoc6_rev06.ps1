# Bước 6 của dung_rev05.ps1 (dot-source, sau Bước 5; dùng $wb, $xl, các hàm của dung_rev05.ps1 và buoc4_ham.ps1).
# Vẫn là CC1-TKB-CAL-S-Column-Rev06. Góp ý 08/12/2026 (lần 2):
#   1. trục biểu đồ mặt cắt: nấc né số mép tiết diện chỉ khi nửa trục L ≤ 0,75·max(Cx, Cy), không thì lấy nấc nhỏ nhất
#      có ≤ 3 nấc; số mép nằm sát nấc (< 0,35 nấc) thì không ghi; số mép trục X ghi phía trên trục (trong khung) cho khỏi đè số nấc,
#      khe dưới tiết diện < 0,2 nửa trục thì không ghi;
#   2. Report: 8 biểu đồ BĐTT, 2 hình đầu ở trang mục III, 6 hình trang sau (lưới 2 × 3), khung cao hơn;
#   3. mặt cắt: chấm thép nhỏ lại, cốt đai màu magenta;
#   4. kẻ ô lại: mỗi hàng số liệu kẻ khung đủ B..cột cuối (E; bảng có cột đơn vị: F; giá trị chữ merge: G);
#      hàng trống, hàng ghi chú không kẻ;
#   5. hàng 5 ba sheet cùng một tiêu đề;
#   6. chiều cao hàng 12,75 -> 14,25 (hàng hai dòng +3), in không dính chữ; ngắt trang theo mục cho tròn trang.
$ErrorActionPreference = 'Stop'
. (Join-Path $here 'buoc4_ham.ps1')
function Can($ws, [int]$col, [string]$re) { $r = Hang $ws $re $col; if (-not $r) { throw "$($ws.Name): không thấy '$re' (cột $col)" }; $r }
function MatCat($ws) { foreach ($co in $ws.ChartObjects()) { if ([string]$co.Chart.SeriesCollection(1).Formula -match '!\$AU\$2:') { return $co } }; throw "$($ws.Name): không thấy biểu đồ mặt cắt" }
$TRANG = @('TinhCot', 'TinhCot_NL', 'Report')

# ---------------- 1. trục biểu đồ mặt cắt ----------------
foreach ($tt in 'TT', 'TT_NL') {
    $t = $wb.Worksheets.Item($tt); $q = if ($tt -eq 'TT') { '' } else { '_Q' }
    $M = "MAX(TD_Cx$q,TD_Cy$q)"
    for ($r = 18; $r -le 29; $r++) {
        $f = [string]$t.Range("AZ$r").Formula
        if ($f -notmatch "^=AND\(AY$r,") { throw "$tt!AZ$r không như dự kiến: $f" }
        if ($f -notmatch '<=0\.75\*') { $t.Range("AZ$r").Formula = $f -replace "^=AND\(AY$r,", "=AND(AY$r,CEILING(0.6*$M,`$AX$r)<=0.75*$M," }
    }
    foreach ($a in 'AU19', 'AV19', 'AU20', 'AV20', 'AU22', 'AV22', 'AU23', 'AV23') {
        $f = [string]$t.Range($a).Formula
        if ($f -notmatch '\)<0\.5,NA\(\)') { continue }
        if ($a -match '^A[UV](19|20)$') {
            # số mép trục X ghi phía trên trục, trong khung: bỏ khi khe từ mép dưới tiết diện tới trục < 0,2 nửa trục (chữ đè hình)
            $f = $f.Replace('=IF(MIN(', "=IF(OR(`$AU`$18-TD_Cy$q/2<0.2*`$AU`$18,MIN(").Replace(')<0.5,NA()', ')<0.35*$AU$17),NA()')
        } else { $f = $f.Replace(')<0.5,NA()', ')<0.35*$AU$17,NA()') }
        $t.Range($a).Formula = $f
    }
}
$xl.CalculateFull()
Write-Host ('Bước 6: trục mặt cắt TT nấc ' + $wb.Worksheets.Item('TT').Range('AU17').Text + ', L ' + $wb.Worksheets.Item('TT').Range('AU18').Text + '; TT_NL nấc ' + $wb.Worksheets.Item('TT_NL').Range('AU17').Text + ', L ' + $wb.Worksheets.Item('TT_NL').Range('AU18').Text)

# ---------------- 3. mặt cắt: chấm thép, cốt đai magenta ----------------
$MAGENTA = 16711935   # RGB(255,0,255)
foreach ($sn in $TRANG) {
    $c = (MatCat $wb.Worksheets.Item($sn)).Chart
    for ($i = 1; $i -le $c.SeriesCollection().Count; $i++) {
        $s = $c.SeriesCollection($i); $f = [string]$s.Formula
        if ($f -match '!\$J\$2:') { $s.MarkerSize = 4 }
        if ($f -match '!\$AU\$19:' -and $s.HasDataLabels) { $s.DataLabels().Position = 0 }   # xlLabelPositionAbove
        elseif ($f -match '!\$BE\$2:') { $s.Format.Line.ForeColor.RGB = $MAGENTA }
        elseif ($f -match '!\$B[HK]\$2:') { $s.ErrorBars.Format.Line.ForeColor.RGB = $MAGENTA }
    }
}
Write-Host 'Bước 6: chấm thép 4, cốt đai magenta'

# ---------------- 5. hàng 5 ----------------
foreach ($sn in $TRANG) { $wb.Worksheets.Item($sn).Range('B5').Value2 = 'KIỂM TRA CỘT BÊ TÔNG CỐT THÉP: NÉN UỐN XIÊN VÀ CHỊU CẮT (TCVN 5574:2018)' }

# ---------------- 6a. chiều cao hàng ----------------
foreach ($sn in $TRANG) {
    $ws = $wb.Worksheets.Item($sn)
    $last = Cuoi $ws; foreach ($co in $ws.ChartObjects()) { $rb = $co.BottomRightCell.Row; if ($rb -gt $last) { $last = $rb } }
    for ($r = 5; $r -le $last + 2; $r++) {
        [double]$h = $ws.Rows.Item($r).RowHeight
        if ($h -lt 14.25) { $ws.Rows.Item($r).RowHeight = 14.25 } elseif ($h -ge 24 -and $h -le 27.5) { $ws.Rows.Item($r).RowHeight = $h + 3 }
    }
}
Write-Host 'Bước 6: chiều cao hàng 14,25'

# ---------------- 4. kẻ ô ----------------
$reDau = '^([IVX]+\. |Nhóm \d|[a-c]\) |Đại lượng$)'
foreach ($sn in $TRANG) {
    $ws = $wb.Worksheets.Item($sn)
    $rI = Can $ws 2 '^I\. '
    $last = Cuoi $ws
    $bang = $false; $ke = @()
    for ($r = $rI; $r -le $last; $r++) {
        $b = $ws.Cells.Item($r, 2); $tb = Txt $b
        if ($tb -match '^[IVX]+\. ') { $bang = $false }
        if ($tb -eq 'Đại lượng') { $bang = $true }
        if ($tb -match $reDau) { continue }
        $cuoi = if ($bang) { 6 } else { 5 }
        $d = $ws.Cells.Item($r, 4)
        if ($d.MergeCells) { $e = $d.MergeArea.Column + $d.MergeArea.Columns.Count - 1; if ($e -gt $cuoi) { $cuoi = $e } }
        $coSo = $false
        for ($k = 3; $k -le 6; $k++) { $x = $ws.Cells.Item($r, $k); if ((Txt $x) -ne '' -or $x.HasFormula) { $coSo = $true } }
        $ghiChu = $b.MergeCells -and $b.MergeArea.Columns.Count -ge 5
        $capDuoi = $b.MergeCells -and $b.MergeArea.Rows.Count -ge 2
        $vung = $ws.Range("B$($r):G$($r)")
        if ($ghiChu -or -not ($coSo -or $capDuoi)) {
            foreach ($bi in 7, 8, 9, 10, 11) { $vung.Borders.Item($bi).LineStyle = -4142 }
            continue
        }
        if ($cuoi -lt 7) { $ngoai = $ws.Range($ws.Cells.Item($r, $cuoi + 1), $ws.Cells.Item($r, 7)); foreach ($bi in 8, 9, 10, 11) { $ngoai.Borders.Item($bi).LineStyle = -4142 } }
        $ke += , @($r, $cuoi)
    }
    foreach ($k in $ke) {
        $v = $ws.Range($ws.Cells.Item($k[0], 2), $ws.Cells.Item($k[0], $k[1]))
        foreach ($bi in 7, 8, 9, 10, 11) { $o = $v.Borders.Item($bi); $o.LineStyle = 1; $o.Weight = 2; $o.ColorIndex = -4105 }
    }
    Write-Host "$sn kẻ ô: $($ke.Count) hàng"
}

# ---------------- hình cạnh mục I theo chiều cao hàng mới ----------------
foreach ($sn in $TRANG) {
    $ws = $wb.Worksheets.Item($sn)
    $rN4 = Can $ws 2 '^Nhóm 4 [–-] '; $rII = Can $ws 2 '^II\. '
    $mc = MatCat $ws
    [double]$x0 = [double]$ws.Columns.Item('F').Left + 2; [double]$w0 = [double]$ws.Columns.Item('H').Left - $x0 - 2
    [double]$y0 = [double]$ws.Rows.Item($rN4 + 1).Top + 2; [double]$h0 = [double]$ws.Rows.Item($rII - 1).Top - $y0 - 16
    [double]$s = [Math]::Min($w0, $h0); [double]$xx = $x0 + ($w0 - $s) / 2
    $mc.Left = $xx; $mc.Top = $y0; $mc.Width = $s; $mc.Height = $s
    $c = $mc.Chart; if ($c.HasLegend) { $c.Legend.Top = [double]$c.ChartArea.Height - [double]$c.Legend.Height - 1 }
    VeHinhNhom1 $ws $(if ($sn -eq 'TinhCot') { 'TT' } else { 'TT_NL' })
}

# ---------------- BĐTT mục V của TinhCot cao như TinhCot_NL; bỏ hàng trống thừa cuối mỗi mục ----------------
function HinhMuc($ws, [int]$a, [int]$b) { @(foreach ($hv in @($ws.Shapes)) { if ($hv.Type -ne 4) { $r = $hv.TopLeftCell.Row; if ($r -ge $a -and $r -le $b) { $hv } } }) }
$wn = $wb.Worksheets.Item('TinhCot_NL'); $wt = $wb.Worksheets.Item('TinhCot')
[double]$hBD = [double]$wn.ChartObjects('BD_TT').Height
$rV = Can $wt 2 '^V\. '; $rVI = Can $wt 2 '^VI\. '
foreach ($co in @($wt.ChartObjects())) {
    $r0 = $co.TopLeftCell.Row
    if ($r0 -le $rV -or $r0 -ge $rVI -or [string]$co.Chart.SeriesCollection(1).Formula -match '!\$AU\$2:') { continue }
    if ([double]$co.Height -ge $hBD - 1) { continue }
    $co.Placement = 2; $co.Height = $hBD
    $rb = $co.BottomRightCell.Row
    $rc = 0; for ($r = $rb; $r -lt $rVI; $r++) { if (($wt.Range("B$($r):G$($r)").Cells | ? { [string]$_.Formula -ne '' })) { $rc = $r; break } }
    if (-not $rc) { $rc = $rVI }   # không có dòng chú thích dưới hình: chèn trước tiêu đề VI
    if ($rc) {
        [double]$can = [double]$co.Top + [double]$co.Height + 14 - [double]$wt.Rows.Item($rc).Top
        if ($can -gt 0) {
            $n = [int][Math]::Ceiling($can / 14.25)
            [void]$wt.Range("$($rc):$($rc + $n - 1)").EntireRow.Insert(-4121)
            for ($i = 0; $i -lt $n; $i++) { $wt.Rows.Item($rc + $i).RowHeight = 14.25 }
            $rVI += $n
        }
    }
    Write-Host ("TinhCot mục V: biểu đồ BĐTT cao {0:0} như TinhCot_NL" -f $hBD)
}
foreach ($sn in $TRANG) {
    $ws = $wb.Worksheets.Item($sn)
    $muc = @(); for ($r = 6; $r -le (Cuoi $ws); $r++) { if ((Txt $ws.Cells.Item($r, 2)) -match '^[IVX]+\. ') { $muc += $r } }
    $xoa = 0
    for ($i = $muc.Count - 2; $i -ge 0; $i--) {
        $a = $muc[$i]; $b = $muc[$i + 1] - 1; $e = $a
        for ($r = $a; $r -le $b; $r++) { if (($ws.Range("B$($r):G$($r)").Cells | ? { [string]$_.Formula -ne '' })) { $e = $r } }
        foreach ($hv in (HinhMuc $ws $a $b)) { if ($hv.BottomRightCell.Row -gt $e) { $e = $hv.BottomRightCell.Row } }
        if ($b - $e -gt 1) { [void]$ws.Range("$($e + 2):$($b)").EntireRow.Delete(); $xoa += $b - $e - 1 }
    }
    Write-Host "${sn}: bỏ $xoa hàng trống cuối mục"
}

# ---------------- 6b, 2. ngắt trang theo mục; Report BĐTT ----------------
# chiều cao một trang (đơn vị sheet): vùng in A4 dọc / tỉ lệ thu (vừa bề rộng B:G), trừ hàng lặp 1:4
function CaoTrang($ws) {
    $ps = $ws.PageSetup
    [double]$z = (595.28 - $ps.LeftMargin - $ps.RightMargin) / ([double]$ws.Columns.Item('H').Left - [double]$ws.Columns.Item('B').Left)
    (841.89 - $ps.TopMargin - $ps.BottomMargin) / $z - [double]$ws.Rows.Item(5).Top - 30   # 30: đo trên PDF, trang thực thấp hơn tính toán khoảng 20
}
function CaoHang($ws, [int]$a, [int]$b) { [double]$ws.Rows.Item($b + 1).Top - [double]$ws.Rows.Item($a).Top }
foreach ($sn in $TRANG) {
    $ws = $wb.Worksheets.Item($sn)
    # lề trên, dưới bớt chút cho mục I của TinhCot_NL (4 hàng chọn tổ hợp) vừa một trang
    $ps = $ws.PageSetup; $ps.TopMargin = 27; $ps.BottomMargin = 36; if ($ps.FooterMargin -gt 18) { $ps.FooterMargin = 18 }; if ($ps.HeaderMargin -gt 18) { $ps.HeaderMargin = 18 }
    [double]$Hp = CaoTrang $ws
    $ws.ResetAllPageBreaks()
    $last = Cuoi $ws; foreach ($co in $ws.ChartObjects()) { $rb = $co.BottomRightCell.Row; if ($rb -gt $last) { $last = $rb } }
    $muc = @(); for ($r = 6; $r -le $last; $r++) { if ((Txt $ws.Cells.Item($r, 2)) -match '^[IVX]+\. ') { $muc += $r } }
    $rIV = if ($sn -eq 'Report') { Can $ws 2 '^IV\. ' } else { 0 }
    $dung = CaoHang $ws 5 ($muc[0] - 1); $ngat = @()
    for ($i = 0; $i -lt $muc.Count; $i++) {
        $a = $muc[$i]; $b = if ($i + 1 -lt $muc.Count) { $muc[$i + 1] - 1 } else { $last }
        if ($a -eq $rIV) { break }   # Report mục IV xếp riêng
        [double]$h = CaoHang $ws $a $b
        if ($dung + $h -le $Hp -or $dung -eq 0 -or $i -eq 0) { $dung += $h } else { $ngat += $a; $dung = $h }
        while ($dung -gt $Hp) { $dung -= $Hp }
    }
    if ($sn -eq 'Report') {
        # 8 biểu đồ: hàng đầu (2 hình) ngay dưới tiêu đề IV, 6 hình còn lại trang sau
        $ten = @('BD_NH', 'BD_0', 'BD_15', 'BD_30', 'BD_45', 'BD_60', 'BD_75', 'BD_90')
        [double]$L = [double]$ws.Columns.Item('B').Left; [double]$W = [double]$ws.Columns.Item('H').Left - $L
        [double]$cw = ($W - 6) / 2; [double]$g = 8
        # khi in, hình trôi xuống so với hàng khoảng 1,2 % vị trí (đo trên PDF): chừa khoảng trôi
        [double]$y1 = [double]$ws.Rows.Item($rIV + 1).Top + 4
        [double]$tr = 0.012 * ($y1 + 2 * $Hp)
        [double]$chH = [Math]::Min($cw * 0.9, ($Hp - 4 - 3 * $g - $tr) / 3)
        [double]$con = $Hp - $dung - (CaoHang $ws $rIV $rIV)
        if ($con -lt $chH + $g + 0.012 * $y1) { $ngat += $rIV; Write-Host "Report: trang mục III không đủ chỗ cho 2 hình, IV sang trang mới" }
        $rp = $rIV + 1; while ([double]$ws.Rows.Item($rp).Top -lt $y1 + $chH + 6 + 0.012 * $y1) { $rp++ }
        [double]$y2 = [double]$ws.Rows.Item($rp).Top + 4
        for ($i = 0; $i -lt 8; $i++) {
            $co = $ws.ChartObjects($ten[$i]); $co.Placement = 2
            [double]$xx = $L + ($i % 2) * ($cw + 6)
            [double]$yy = if ($i -lt 2) { $y1 } else { $y2 + [Math]::Floor(($i - 2) / 2) * ($chH + $g) }
            $co.Width = $cw; $co.Height = $chH; $co.Left = $xx; $co.Top = $yy
            $pa = $co.Chart.PlotArea
            try { $pa.InsideLeft = 40; $pa.InsideTop = 22; $pa.InsideWidth = $cw - 52; $pa.InsideHeight = $chH - 72 } catch { Write-Host "khung vẽ $($ten[$i]): giữ nguyên" }
        }
        $ngat += $rp
        $last = $ws.ChartObjects('BD_90').BottomRightCell.Row
        Write-Host ("Report BĐTT: khung {0:0} × {1:0}, hàng đầu ở trang mục III, ngắt trước hàng {2}" -f $cw, $chH, $rp)
    }
    $ws.PageSetup.PrintArea = "`$B`$1:`$G`$$last"
    foreach ($r in $ngat) { [void]$ws.HPageBreaks.Add($ws.Cells.Item($r, 1)) }
    Write-Host ("$sn in: B1:G$last; trang cao {0:0}; ngắt trước hàng {1}" -f $Hp, ($ngat -join ', '))
}
$xl.Calculation = -4105; $xl.CalculateFull()
$wb.Save()
Write-Host 'Bước 6: xong'
