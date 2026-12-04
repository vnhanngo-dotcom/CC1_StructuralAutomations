param([string]$Base, [string]$Plan, [string]$Vba, [string]$SheetVba, [string]$Out, [int]$Buoc = 1)
# Chạy 3 lần, mỗi lần một tiến trình: -Buoc 1 (chép, sắp hàng, tên, sheet), 2 (biểu đồ), 3 (VBA, ẩn sheet, kiểm).
# Tách vì trong một tiến trình dài, PowerShell COM bắt đầu hiểu sai kiểu khi gán thuộc tính (ghi mảng, Top...).
# Vá bản 4 thành bản 5 (C01 cột). Chép file bản 4 rồi sửa tại chỗ, giữ định dạng anh đã chỉnh:
#   - mục I sắp lại 4 nhóm bằng cắt, dán hàng cũ (tên vùng, công thức đi theo); hàng mới chép định dạng hàng mẫu;
#   - bỏ vách: 4 hàng vách chuyển sang sheet ẩn TD_NL (TT vẫn dùng tên vùng của chúng);
#   - dấu ETABS: TinhCot nhập P (âm nén), NL_N = −P chỉ là tên ẩn; Pu theo dấu ETABS;
#   - TD_NL (ẩn): ô nối Report + thớ, thép (chuyển từ TT_NL); VBA đọc ở đây;
#   - TinhCot_NL: chọn Tầng, Cột, Vị trí, Tổ hợp; tra nội lực ở NoiLuc bằng công thức (khối TT_NL!BA:BC);
#   - NoiLuc: bảng ETABS dán nguyên từ A11; số liệu bản 4 đổi sang dạng đó (Story = Story1);
#   - KetQua: tiêu đề 20 cột mới; BD_NL: bố cục mới; biểu đồ Report: vuông, nguy hiểm nhất + mặt cắt lên đầu;
#   - VBA bản 5 (gen_c01_b5.py) thay module C01_NhieuToHop; mã sheet TinhCot_NL.
# Đường dẫn đầy đủ. Cần bật "Trust access to the VBA project object model".
$ErrorActionPreference = 'Stop'
if ($Buoc -eq 1 -and (Test-Path $Out)) { throw "Đã có $Out, xóa trước nếu muốn vá lại." }
if ($Buoc -gt 1 -and -not (Test-Path $Out)) { throw "Chưa có ${Out}: chạy -Buoc 1 trước." }
$KH = Get-Content -Raw -Encoding UTF8 $Plan | ConvertFrom-Json

function Get-Bgr([string]$h) { $h = $h.TrimStart('#'); [Convert]::ToInt32($h.Substring(4,2)+$h.Substring(2,2)+$h.Substring(0,2), 16) }
$BK = Get-Bgr '#3B3838'; $MU = Get-Bgr '#888884'; $BL = Get-Bgr '#1A5F9E'; $R = Get-Bgr '#FF3100'; $NAVY = Get-Bgr '#1F2D4D'
$LAB_N = 'N (kN): nén (+) ở trên, kéo (−) ở dưới'

function Set-Text($rng, $t) {
    if ($null -eq $t) { return }
    if ($t -is [string]) {
        if ($t.StartsWith('=')) { $rng.Formula = $t }
        elseif ($t -match '^[\d\(\-\+\.]') { $rng.Value2 = "'" + $t }
        else { $rng.Value2 = $t }
    } else { $rng.Value2 = [double]$t }
}
function Has($o, [string]$k) { return $null -ne $o.PSObject.Properties[$k] }

function Sap-Khoi($wb, $blk) {
    $ws = $wb.Worksheets.Item([string]$blk.sh)
    $first = [int]$blk.first; $last = [int]$blk.last; $items = @($blk.items); $K = $items.Count
    [void]$ws.Range("A$first`:A$($first + $K - 1)").EntireRow.Insert()
    $moi = @{}   # hàng cũ -> hàng mới (để hàng mẫu cùng sheet lấy đúng chỗ sau khi đã cắt)
    for ($i = 0; $i -lt $K; $i++) {
        $it = $items[$i]; $t = $first + $i
        if (Has $it 'src') {
            $s = [int]$it.src + $K
            $ws.Rows.Item($t).RowHeight = $ws.Rows.Item($s).RowHeight
            [void]$ws.Range("B$s`:G$s").Cut($ws.Range("B$t"))
            $moi[[int]$it.src] = $t
        } elseif (Has $it 'tpl') {
            $tws = $wb.Worksheets.Item([string]$it.tpl[0]); $tr = [int]$it.tpl[1]
            if ($tws.Name -eq $ws.Name) { if ($moi.ContainsKey($tr)) { $tr = $moi[$tr] } elseif ($tr -ge $first) { $tr += $K } }
            [void]$tws.Range("B$tr`:G$tr").Copy($ws.Range("B$t"))
            $ws.Rows.Item($t).RowHeight = $tws.Rows.Item($tr).RowHeight
        }
    }
    $a = $first + $K; $b = $last + $K
    $con = $xl.WorksheetFunction.CountA($ws.Range("B$a`:G$b"))
    if ($con -gt 0) {
        $ds = @(); foreach ($c in $ws.Range("B$a`:G$b").Cells) { if ([string]$c.Formula -ne '') { $ds += "$($c.Address(0,0))=$($c.Formula)" } }
        Write-Host ("  $($ws.Name): hàng cũ bỏ đi: " + ($ds -join ' ; '))
    }
    [void]$ws.Range("A$a`:A$b").EntireRow.Delete()
    for ($i = 0; $i -lt $K; $i++) {
        $it = $items[$i]; $t = $first + $i
        if (Has $it 'merge') {
            $m = [string]$it.merge; $c1, $c2 = $m.Split(':')
            $rg = $ws.Range("$c1$t`:$c2$t"); [void]$rg.UnMerge(); [void]$rg.Merge(); $rg.HorizontalAlignment = -4131
        }
        foreach ($c in 'B','C','D','E','F','G') {
            if (Has $it $c) { if (-not ($ws.Range("$c$t").MergeCells -and $ws.Range("$c$t").MergeArea.Cells.Item(1,1).Column -ne $ws.Range("$c$t").Column)) { Set-Text $ws.Range("$c$t") $it.$c } }
        }
        if ((Has $it 'grp') -and $it.grp) { $ws.Range("B$t").Font.Bold = $true }
        if ((Has $it 'nf') -and $it.nf) { $ws.Range("D$t`:E$t").NumberFormat = [string]$it.nf }
        if ((Has $it 'neg') -and $it.neg) { $v = $ws.Range("D$t").Value2; if ($v -is [double]) { $ws.Range("D$t").Formula = (-$v).ToString([Globalization.CultureInfo]::InvariantCulture) } }
        if ((Has $it 'input') -and $it.input) {
            $fm = $ws.Range("D$t").Formula; [void]$wb.Worksheets.Item('Report').Range('D8:G8').Copy($ws.Range("D$t`:G$t")); $ws.Range("D$t").Formula = $fm
        }
        if (Has $it 'valid') { $vd = $ws.Range("D$t").Validation; [void]$vd.Delete(); [void]$vd.Add(3, 1, 1, [string]$it.valid); $vd.ShowError = $false; $vd.InCellDropdown = $true }
        if (Has $it 'nameD') { [void]$wb.Names.Add([string]$it.nameD, "='$($ws.Name)'!`$D`$$t") }
    }
    $d = $K - ($last - $first + 1)
    foreach ($s in @($blk.sau)) {
        $t = [int]$s.old + $d
        foreach ($c in 'B','C','D','E','F','G') { if (Has $s $c) { Set-Text $ws.Range("$c$t") $s.$c } }
    }
    Write-Host "  $($ws.Name): mục I-II $K hàng (cũ $($last - $first + 1)), các hàng sau dời $d"
    return $d
}

function To-Series($se, [string]$kind) {
    switch ($kind) {
        'cap'   { $se.ChartType = 74; $se.Format.Line.Visible = -1; $se.Format.Line.ForeColor.RGB = $NAVY; $se.Format.Line.Weight = 1.75
                  $se.MarkerStyle = 2; $se.MarkerSize = 7; $se.MarkerBackgroundColor = $NAVY; $se.MarkerForegroundColor = $NAVY }
        'pts'   { $se.ChartType = -4169; $se.MarkerStyle = 8; $se.MarkerSize = 5; $se.MarkerBackgroundColor = $BL; $se.MarkerForegroundColor = $BL }
        'dash'  { $se.ChartType = 75; $se.Format.Line.ForeColor.RGB = $MU; $se.Format.Line.DashStyle = 4; $se.Format.Line.Weight = 1.25 }
        'point' { $se.ChartType = -4169; $se.MarkerStyle = 8; $se.MarkerSize = 9; $se.MarkerBackgroundColor = $R; $se.MarkerForegroundColor = $R }
        'ghost' { $se.ChartType = -4169; $se.MarkerStyle = -4142; $se.Format.Line.Visible = 0 }
    }
}
function Them-Ma($ch, [string]$x, [string]$y) {
    $se = $ch.SeriesCollection().NewSeries(); $se.Name = 'khung'; $se.XValues = $x; $se.Values = $y
    To-Series $se 'ghost'
    if ($ch.HasLegend) { [void]$ch.Legend.LegendEntries($ch.SeriesCollection().Count).Delete() }
}
function Vuong($co, [double]$w) {
    $co.Width = $w; $co.Height = $w
    $pa = $co.Chart.PlotArea; $s2 = [Math]::Min($pa.InsideWidth, $pa.InsideHeight); $pa.InsideWidth = $s2; $pa.InsideHeight = $s2
}
function Truc-N($ch) { $ay = $ch.Axes(2); $ay.HasTitle = $true; $ay.AxisTitle.Text = $LAB_N; $ay.AxisTitle.Format.TextFrame2.TextRange.Font.Size = 8 }
function Chep-BD($co, $ws) {
    # nhân bản rồi chuyển sang sheet khác (không qua clipboard)
    $du = $co.Duplicate(); [void]$du.Chart.Location(2, $ws.Name)
    return $ws.ChartObjects($ws.ChartObjects().Count)
}
function Hang-Duoi($ws, [double]$y) { $r = 1; while ($ws.Rows.Item($r).Top -lt $y) { $r++ }; return $r }

if ($Buoc -eq 1) { Copy-Item $Base $Out }
$xl = New-Object -ComObject Excel.Application
$xl.Visible = $false; $xl.DisplayAlerts = $false; $xl.AutomationSecurity = 3; $xl.ScreenUpdating = $false; $xl.EnableEvents = $false
try {
    $wb = $xl.Workbooks.Open($Out)
    $xl.Calculation = -4135
    $rp = $wb.Worksheets.Item('Report'); $tc = $wb.Worksheets.Item('TinhCot'); $tq = $wb.Worksheets.Item('TinhCot_NL')
    $ttq = $wb.Worksheets.Item('TT_NL'); $tt = $wb.Worksheets.Item('TT')

    $dl = @{}; foreach ($b in @($KH.blocks)) { $dl[[string]$b.sh] = @($b.items).Count - ([int]$b.last - [int]$b.first + 1) }
    if ($Buoc -eq 1) {
    # ---- TD_NL: thớ, thép chuyển từ TT_NL; hàng vách chuyển từ TinhCot, Report ----
    $td = $wb.Worksheets.Add([Type]::Missing, $ttq); $td.Name = 'TD_NL'
    [void]$ttq.Range('A1:L1601').Cut($td.Range('A1'))
    $td.Range('BE1').Value2 = 'Thông số vách của bản 4 (không hiện, giữ cho công thức thép ở TT, TD_NL; loại tiết diện = Cột)'
    $k = 2
    foreach ($r in @($KH.vach)) { [void]$tc.Range("B$r`:G$r").Cut($td.Range("BE$k")); $k++ }
    $k = 8
    foreach ($r in @($KH.vach)) { [void]$rp.Range("B$r`:G$r").Cut($td.Range("BE$k")); $k++ }
    "TD_NL: thớ, thép A:L; vách BE2:BJ11"

    foreach ($p in @(@('BH','DS_Tang'), @('BI','DS_Cot'), @('BJ','DS_ViTri'), @('BK','DS_ToHop'))) { [void]$wb.Names.Add($p[1], "='BD_NL'!`$$($p[0])`$4:`$$($p[0])`$4") }
    # ---- sắp lại mục I, II (Report trước: hàng mẫu lấy ở TinhCot chưa đổi) ----
    foreach ($b in @($KH.blocks)) { [void](Sap-Khoi $wb $b) }
    foreach ($o in @($KH.top)) { Set-Text $wb.Worksheets.Item([string]$o.sh).Range([string]$o.a) ([string]$o.v) }
    foreach ($b in @($KH.blocks)) {
        $ws = $wb.Worksheets.Item([string]$b.sh); $r1 = [int]$b.first; $r2 = $r1 + @($b.items).Count - 1
        $ws.Range("G$r1`:G$r2").WrapText = $true; [void]$ws.Range("A$r1`:A$r2").EntireRow.AutoFit()
        foreach ($s in @($b.sau)) { $t = [int]$s.old + $dl[[string]$b.sh]; if ((Has $s 'G') -and -not $ws.Range("B$t").MergeCells) { $ws.Range("G$t").WrapText = $true; [void]$ws.Rows.Item($t).AutoFit() } }
    }
    [void]$wb.Names.Add('NL_N', [string]$KH.names.TC_N)
    [void]$wb.Names.Add('NL_N_Q', [string]$KH.names.TCQ_N)
    try { $wb.Names.Item('TOHOP_Q').Delete() } catch {}
    $tq.Range('B6').Formula = [string]$KH.tcq_note; [void]$tq.Range('B6:G6').Merge(); $tq.Range('B6').WrapText = $true

    # ---- TD_NL!BA:BC nối Report; TT_NL!BA:BC tra NoiLuc ----
    $td.Range('BA1').Value2 = 'Thông số (lấy từ Report)'; $td.Range('BB1').Value2 = 'Giá trị'; $td.Range('BC1').Value2 = 'Tên vùng'
    foreach ($o in @($KH.td)) {
        $td.Range("BA$($o.r)").Value2 = [string]$o.lab; $td.Range("BB$($o.r)").Formula = [string]$o.f; $td.Range("BC$($o.r)").Value2 = [string]$o.name
        [void]$wb.Names.Add([string]$o.name, "='TD_NL'!`$BB`$$($o.r)")
    }
    $ttq.Range('BA1').Value2 = 'Tìm nội lực trong NoiLuc (bảng ETABS)'
    foreach ($o in @($KH.tim)) {
        [void]$wb.Names.Add([string]$o.name, "='TT_NL'!`$BB`$$($o.r)")
    }
    foreach ($o in @($KH.tim)) {
        $ttq.Range("BA$($o.r)").Value2 = [string]$o.lab; $ttq.Range("BB$($o.r)").Formula = [string]$o.f; $ttq.Range("BC$($o.r)").Value2 = [string]$o.name
    }
    # điểm khung để mặt cắt cùng tỉ lệ hai trục
    $tt.Range('AT15').Value2 = 'khung'; $tt.Range('AU15:AV15').Formula = '=-0.6*MAX(TD_Cx,TD_Cy)'; $tt.Range('AU16:AV16').Formula = '=0.6*MAX(TD_Cx,TD_Cy)'
    $ttq.Range('AT15').Value2 = 'khung'; $ttq.Range('AU15:AV15').Formula = '=-0.6*MAX(TD_Cx_Q,TD_Cy_Q)'; $ttq.Range('AU16:AV16').Formula = '=0.6*MAX(TD_Cx_Q,TD_Cy_Q)'

    # ---- NoiLuc: bảng ETABS từ A11 ----
    $nl = $wb.Worksheets.Item('NoiLuc')
    $last = $nl.Cells.Item($nl.Rows.Count, 2).End(-4162).Row
    $n = [Math]::Max(0, $last - 8)
    $old = if ($n -gt 0) { $nl.Range("B9:G$last").Value2 } else { $null }
    [void]$nl.Range('B8:B9').Copy($td.Range('BL1'))
    [void]$nl.Range('B7:H9').UnMerge(); [void]$nl.Range('B7:H7').ClearContents(); [void]$nl.Range('B8:H9').Clear(); [void]$nl.Range("A10:Z$([Math]::Max($last, 12) + 5)").Clear()
    $nl.Range('B5').Value2 = 'NỘI LỰC CÁC TỔ HỢP — dán nguyên bảng ETABS Element Forces - Columns (kN, kN-m)'
    $nl.Range('B7').Value2 = 'Dán bảng ETABS vào ô A11, gồm cả hàng tiêu đề (Story, Column, Output Case, Station, P, M2, M3...); có hoặc không có hàng đơn vị đều được. Không để hàng trống giữa bảng. Đơn vị kN, kN-m: P âm là nén, dương là kéo. Thông số cột lấy ở sheet Report. Bấm nút Tính; Esc để dừng. Mỗi tổ hợp tính bằng VBA, khoảng 0,07 giây; từ 300 tổ hợp trở lên Excel tự mở thêm vài Excel ngầm để tính song song (ô I8).'
    [void]$nl.Range('B7:G9').Merge(); $nl.Range('B7').WrapText = $true; $nl.Range('B7').VerticalAlignment = -4160
    $hdr = @('Story','Column','Unique Name','Output Case','Case Type','Step Type','Station','P','V2','V3','T','M2','M3','Element','Elem Station','Location')
    $dv = @('','','','','','','m','kN','kN','kN','kN-m','kN-m','kN-m','','m','')
    $a = New-Object 'object[,]' 2, 16
    for ($j = 0; $j -lt 16; $j++) { $a[0,$j] = [string]$hdr[$j]; if ($dv[$j]) { $a[1,$j] = [string]$dv[$j] } }
    [void]$td.Range('BL1').Copy($nl.Range('A11:P12'))
    for ($j = 0; $j -lt 16; $j++) { $nl.Cells.Item(11, $j + 1).Value2 = [string]$hdr[$j]; if ($dv[$j]) { $nl.Cells.Item(12, $j + 1).Value2 = [string]$dv[$j] } }
    if ($n -gt 0) { [void]$td.Range('BL2').Copy($nl.Range("A13").Resize($n, 16)) }
    [void]$td.Range('BL1:BL2').Clear()
    "NoiLuc: tiêu đề ETABS ở A11; $n hàng số liệu bản 4 nạp bằng nap_noiluc_ban5.ps1"

    # ---- KetQua: tiêu đề 20 cột ----
    $kq = $wb.Worksheets.Item('KetQua')
    $kq.Range('B5').Value2 = 'GÓC MÔ MEN VÀ HỆ SỐ AN TOÀN TỪNG TỔ HỢP (P, Pu theo dấu ETABS: âm là nén)'
    $h = @('STT','Hàng NoiLuc','Tầng','Cột','Vị trí (m)','Tổ hợp','P (kN)','M2 (kN·m)','M3 (kN·m)','η phương X (M2)','η phương Y (M3)','M2* (kN·m)','M3* (kN·m)','M* (kN·m)','β (độ)','Biểu đồ (độ)','Pu (kN)','Mu (kN·m)','FS','Kết luận')
    $a = New-Object 'object[,]' 1, 20; for ($j = 0; $j -lt 20; $j++) { $a[0,$j] = [string]$h[$j] }
    for ($j = 0; $j -lt 20; $j++) { $kq.Cells.Item(7, $j + 1).Value2 = [string]$h[$j] }
    $lk = [Math]::Max(8, $kq.Cells.Item($kq.Rows.Count, 1).End(-4162).Row)
    [void]$kq.Range("A8:T$lk").ClearContents()
    foreach ($p in @(@('G:I','0.00'), @('J:K','0.000'), @('L:N','0.00'), @('O:O','0.00'), @('P:P','0'), @('Q:R','0.0'), @('S:S','0.000'))) { $c1, $c2 = $p[0].Split(':'); $kq.Range("$c1`8:$c2`1048576").NumberFormat = $p[1] }

    # ---- BD_NL: bố cục mới ----
    $bd = $wb.Worksheets.Item('BD_NL'); [void]$bd.Cells.Clear()
    $bd.Range('A1').Value2 = 'Dấu hiện tại'; $bd.Range('B1').Formula = [string]$KH.stamp
    $bd.Range('A2').Value2 = 'Dấu lần tính'; $bd.Range('C2').Value2 = 'Lúc'
    $goc = 0, 15, 30, 45, 60, 75, 90
    for ($g = 0; $g -lt 7; $g++) {
        $bd.Cells.Item(3, 1 + 2*$g).Value2 = "M $($goc[$g])°"; $bd.Cells.Item(3, 2 + 2*$g).Value2 = "N $($goc[$g])°"
        $bd.Cells.Item(3, 16 + 3*$g).Value2 = "M chấm $($goc[$g])°"; $bd.Cells.Item(3, 17 + 3*$g).Value2 = "N chấm $($goc[$g])°"; $bd.Cells.Item(3, 18 + 3*$g).Value2 = "STT $($goc[$g])°"
        foreach ($c in (1 + 2*$g), (2 + 2*$g), (16 + 3*$g), (17 + 3*$g)) { $bd.Cells.Item(4, $c).Formula = '=NA()' }
    }
    foreach ($p in @(@('AQ','M nguy hiểm'), @('AR','N nguy hiểm'), @('AT','M tia OB'), @('AU','N tia OB'), @('AW','M (A)'), @('AX','N (A)'))) {
        $bd.Range("$($p[0])3").Value2 = $p[1]; $bd.Range("$($p[0])4").Formula = '=NA()'
    }
    foreach ($p in @(@('BH','Tầng','DS_Tang'), @('BI','Cột','DS_Cot'), @('BJ','Vị trí','DS_ViTri'), @('BK','Tổ hợp','DS_ToHop'))) {
        $bd.Range("$($p[0])3").Value2 = $p[1]; [void]$wb.Names.Add($p[2], "='BD_NL'!`$$($p[0])`$4:`$$($p[0])`$4")
    }

    }
    if ($Buoc -eq 2) {
    $td = $wb.Worksheets.Item('TD_NL'); $goc = 0, 15, 30, 45, 60, 75, 90
    # ---- biểu đồ Report ----
    $nh = $rp.ChartObjects('BD_NH').Chart
    $nh.SeriesCollection(1).Formula = '=SERIES("Khả năng chịu lực",BD_NL!$AQ$4:$AQ$42,BD_NL!$AR$4:$AR$42,1)'
    $nh.SeriesCollection(2).Formula = '=SERIES("Tia OB",BD_NL!$AT$4:$AT$5,BD_NL!$AU$4:$AU$5,2)'
    $nh.SeriesCollection(3).Formula = '=SERIES("Nội lực A",BD_NL!$AW$4:$AW$4,BD_NL!$AX$4:$AX$4,3)'
    To-Series $nh.SeriesCollection(1) 'cap'; To-Series $nh.SeriesCollection(2) 'dash'; To-Series $nh.SeriesCollection(3) 'point'
    $nh.ChartTitle.Text = 'BĐTT – góc nguy hiểm nhất'; Truc-N $nh
    foreach ($g in $goc) {
        $ch = $rp.ChartObjects("BD_$g").Chart
        while ($ch.SeriesCollection().Count -gt 2) { [void]$ch.SeriesCollection(3).Delete() }
        To-Series $ch.SeriesCollection(1) 'cap'; To-Series $ch.SeriesCollection(2) 'pts'
        $ch.ChartTitle.Text = "BĐTT – $g°"; Truc-N $ch
    }
    # mặt cắt: chép biểu đồ mặt cắt của TinhCot sang Report, nối TT_NL (bê tông, khung), TD_NL (thép)
    $mc = $null; foreach ($co in $tc.ChartObjects()) { if ($co.Chart.HasTitle -and $co.Chart.ChartTitle.Text -like 'Mặt cắt*') { $mc = $co } }
    $bt = $null; foreach ($co in $tc.ChartObjects()) { if ($co.Chart.HasTitle -and $co.Chart.ChartTitle.Text -like 'Biểu đồ tương tác*') { $bt = $co } }
    Them-Ma $mc.Chart 'TT!$AU$15:$AU$16' 'TT!$AV$15:$AV$16'
    To-Series $bt.Chart.SeriesCollection(1) 'cap'; Truc-N $bt.Chart
    $mc.Chart.ChartTitle.Text = 'Mặt cắt cột'
    $mcr = Chep-BD $mc $rp; $mcr.Name = 'MAT_CAT'
    foreach ($se in $mcr.Chart.SeriesCollection()) { $se.Formula = ($se.Formula -replace 'TT!\$J', 'TD_NL!$J' -replace 'TT!\$K', 'TD_NL!$K' -replace 'TT!', 'TT_NL!') }
    $r3 = 38 + $dl['Report']
    $top0 = $rp.Rows.Item($r3 + 2).Top + 2; $W = $rp.Range('B1:G1').Width / 2 - 3; $L0 = $rp.Range('B1').Left
    $thu = @('BD_NH','MAT_CAT','BD_0','BD_15','BD_30','BD_45','BD_60','BD_75','BD_90')
    $hc = @{}; [double]$yPrev = 0
    for ($i = 0; $i -lt $thu.Count; $i++) {
        $co = $rp.ChartObjects($thu[$i]); [double]$x = $L0 + ($i % 2) * ($W + 6)
        if ($i % 2 -eq 0) { $rr = if ($i -eq 0) { $r3 + 2 } else { Hang-Duoi $rp ($yPrev + $W + 6) }; $hc[[int]($i / 2)] = $rr; [double]$yPrev = $rp.Rows.Item($rr).Top + 2 }
        $co.Left = $x; $co.Top = $yPrev; Vuong $co $W; $co.Placement = 2
    }
    [double]$yEnd = $yPrev + $W + 6
    $rf = 113 + $dl['Report']; $rn = Hang-Duoi $rp $yEnd
    if ($rn -gt $rf) { [void]$rp.Range("B$rf`:G$rf").Cut($rp.Range("B$rn")); $rp.Rows.Item($rn).RowHeight = $rp.Rows.Item($rf).RowHeight; $rf = $rn }
    $rp.PageSetup.PrintArea = "`$A`$1:`$G`$$rf"
    [void]$rp.ResetAllPageBreaks()
    [void]$rp.HPageBreaks.Add($rp.Range("A$r3"))
    foreach ($k in 2, 4) { [void]$rp.HPageBreaks.Add($rp.Range("A$($hc[$k])")) }
    "Report: 9 biểu đồ vuông từ hàng $($r3 + 2), chân trang hàng $rf"

    # ---- TinhCot: mặt cắt vuông cùng tỉ lệ; TinhCot_NL: chép hai biểu đồ ----
    $bt.Top = [double]$tc.Rows.Item(80 + $dl['TinhCot'] + 1).Top
    Vuong $mc 340
    [double]$ym = $bt.Top + $bt.Height + 4; $rcap = Hang-Duoi $tc $ym
    $old99 = 99 + $dl['TinhCot']
    if ($rcap -ne $old99) { [void]$tc.Range("B$old99").Cut($tc.Range("B$rcap")) }
    $mc.Top = [double]$tc.Rows.Item($rcap + 1).Top
    $rft = 118 + $dl['TinhCot']; $rnt = Hang-Duoi $tc ($mc.Top + $mc.Height + 4)
    if ($rnt -gt $rft) { [void]$tc.Range("B$rft`:G$rft").Cut($tc.Range("B$rnt")); $rft = $rnt }
    $tc.PageSetup.PrintArea = "`$A`$1:`$G`$$rft"
    $rbq = 80 + $dl['TinhCot_NL'] + 1; $rmq = 99 + $dl['TinhCot_NL'] + 1
    $c1 = Chep-BD $bt $tq; $c1.Name = 'BD_TT'
    $c1.Left = $bt.Left; $c1.Top = $tq.Rows.Item($rbq).Top
    foreach ($se in $c1.Chart.SeriesCollection()) { $se.Formula = ($se.Formula -replace 'TT!', 'TT_NL!') }
    $rmq = Hang-Duoi $tq ($c1.Top + $c1.Height + 4); $tq.Range("B$rmq").Value2 = 'Mặt cắt và bố trí thép (trục X ngang, trục Y đứng)'
    $c2 = Chep-BD $mc $tq; $c2.Name = 'MAT_CAT'
    $c2.Left = $mc.Left; $c2.Top = $tq.Rows.Item($rmq + 1).Top
    foreach ($se in $c2.Chart.SeriesCollection()) { $se.Formula = ($se.Formula -replace 'TT!\$J', 'TD_NL!$J' -replace 'TT!\$K', 'TD_NL!$K' -replace 'TT!', 'TT_NL!') }
    $old99 = 99 + $dl['TinhCot_NL']; if ($old99 -ne $rmq) { [void]$tq.Range("B$old99").ClearContents() }
    $rq = Hang-Duoi $tq ($c2.Top + $c2.Height + 4)
    $tq.PageSetup.PrintArea = "`$A`$1:`$G`$$rq"
    # TinhCot_NL thành sheet in được: khung tiêu đề, độ rộng cột, thiết lập trang lấy theo TinhCot
    [void]$tc.Range('A1:G4').Copy($tq.Range('A1'))
    foreach ($r in 1..4) { $tq.Rows.Item($r).RowHeight = $tc.Rows.Item($r).RowHeight }
    foreach ($c in 'A','B','C','D','E','F','G') { $tq.Columns.Item($c).ColumnWidth = $tc.Columns.Item($c).ColumnWidth }
    foreach ($sp in $tc.Shapes) { if ($sp.Type -eq 13) { try { [void]$sp.Copy(); $tq.Paste($tq.Range($sp.TopLeftCell.Address())); $xl.CutCopyMode = $false } catch { Write-Host "  không chép được logo: $($_)" } } }
    $a = $tc.PageSetup; $q = $tq.PageSetup
    foreach ($k in 'Orientation','PaperSize','LeftMargin','RightMargin','TopMargin','BottomMargin','HeaderMargin','FooterMargin','CenterHorizontally','LeftHeader','CenterHeader','RightHeader','LeftFooter','CenterFooter','RightFooter','PrintTitleRows') {
        try { $q.$k = $a.$k } catch { Write-Host "  PageSetup ${k}: $_" }
    }
    $q.Zoom = $false; $q.FitToPagesWide = 1; $q.FitToPagesTall = $false
    $tc.Rows.Item($rft).RowHeight = 34
    "TinhCot_NL: hai biểu đồ, hết ở hàng $rq; khung tiêu đề, trang in như TinhCot"

    }
    if ($Buoc -eq 3) {
    # ---- VBA ----
    $cm = $wb.VBProject.VBComponents.Item('C01_NhieuToHop').CodeModule
    $cm.DeleteLines(1, $cm.CountOfLines); $cm.AddFromString([IO.File]::ReadAllText($Vba))
    $sm = $wb.VBProject.VBComponents.Item($tq.CodeName).CodeModule
    if ($sm.CountOfLines -gt 0) { $sm.DeleteLines(1, $sm.CountOfLines) }
    $sm.AddFromString([IO.File]::ReadAllText($SheetVba))
    "VBA: $($cm.CountOfLines) dòng; mã sheet TinhCot_NL $($sm.CountOfLines) dòng"

    foreach ($s in 'TT_NL', 'TD_NL', 'BD_NL') { $wb.Worksheets.Item($s).Visible = 0 }
    }
    if ($Buoc -eq 3) { $xl.Calculation = -4105 }
    if ($Buoc -eq 3) { [void]$xl.CalculateFull() }
    [void]$rp.Activate(); [void]$rp.Range('A1').Select()
    $wb.Save()
    # lỗi công thức còn lại ở các sheet hiện
    if ($Buoc -eq 3) {
    foreach ($s in 'TinhCot', 'TinhCot_NL', 'Report') {
        $ws = $wb.Worksheets.Item($s); $e = @()
        foreach ($c in $ws.UsedRange.Cells) { if ($c.HasFormula -and $c.Text -like '#*') { $e += "$($c.Address(0,0))=$($c.Text)" } }
        "  $s lỗi: " + $(if ($e.Count) { $e -join ' ' } else { 'không' })
    }
    }
    "Bước $Buoc xong: $Out"
    $wb.Close($false)
} finally { $xl.Quit(); [void][Runtime.InteropServices.Marshal]::ReleaseComObject($xl); [GC]::Collect(); [GC]::WaitForPendingFinalizers() }
