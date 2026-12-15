# Bước 5 của dung_rev05.ps1 (dot-source, sau Bước 4; dùng $wb, $xl, các hàm của dung_rev05.ps1 và buoc4_cotdai_cat.ps1).
# Ra CC1-TKB-CAL-S-Column-Rev06. Góp ý 08/12/2026 (TinhCot, TinhCot_NL, Report):
#   - cmin không nhập: chọn điều kiện làm việc (TCVN 5574:2018 Bảng 19, THDL O13:Q18), đặt sau [FS]; cmin = VLOOKUP;
#   - mục I: Nhóm 1 – Chiều dài tính toán; Nhóm 2 – Thông số khác (φL, lệch tâm, [FS], điều kiện làm việc, cmin);
#     Nhóm 3 – Vật liệu (a, b); Nhóm 4 – Tiết diện và cốt thép (a) Tiết diện, b) Thép dọc, c) Thép đai);
#   - Nhóm 5 thành mục II. KIỂM TRA CẤU TẠO; các mục sau đánh số lùi một; tỉ số cạnh dài / cạnh ngắn ra cột I (≥ 4, không in);
#   - Report III. TỔNG HỢP KẾT QUẢ: a) chịu nén uốn (kết luận FS), b) chịu cắt; các hàng đếm tổ hợp ra cột I;
#   - hàng 3 «BẢNG TÍNH CỘT», hàng 5 tiêu đề mới; TinhCot_NL bỏ hình trạng thái giới hạn và mã VBA của nó.
$ErrorActionPreference = 'Stop'
. (Join-Path $here 'buoc4_ham.ps1')

# chuyển hàng $a..$b lên ngay trước hàng $truoc (Cut + Insert: tham chiếu, tên, ghi chú đi theo). Trả về hàng đầu mới.
function DoiHang($ws, [int]$a, [int]$b, [int]$truoc) {
    if ($truoc -ge $a -and $truoc -le $b + 1) { return $a }
    $n = $b - $a + 1
    $hs = @(for ($r = $a; $r -le $b; $r++) { [double]$ws.Rows.Item($r).RowHeight })
    [void]$ws.Range("$($a):$($b)").EntireRow.Cut()
    [void]$ws.Rows.Item($truoc).Insert(-4121)
    XoaCB
    $moi = if ($truoc -gt $b) { $truoc - $n } else { $truoc }
    for ($i = 0; $i -lt $n; $i++) { $ws.Rows.Item($moi + $i).RowHeight = $hs[$i] }
    $moi
}
function HangTu($ws, [int]$col, [string]$re, [int]$tu) { TimHang $ws $col $re $tu (Cuoi $ws) }
function Can($ws, [int]$col, [string]$re) { $r = Hang $ws $re $col; if (-not $r) { throw "$($ws.Name): không thấy '$re' (cột $col)" }; $r }
function DoiTien($ws, [string]$re, [string]$moi) {
    $r = Can $ws 2 $re; $c = $ws.Cells.Item($r, 2); $t = [string]$c.Value2
    $c.Value2 = [regex]::Replace($t, '^[IVX]+\. ', $moi); $r
}

# ---------------- 0. THDL: Bảng 19 ----------------
$th = $wb.Worksheets.Item('THDL')
foreach ($o in $th.Range('O13:Q19').Cells) { if ([string]$o.Formula -ne '') { throw "THDL $($o.Address(0,0)) đã có dữ liệu" } }
DanDD ($th.Range('O5:P10')) ($th.Range('O13:P18'))
DanDD ($th.Range('O5:O10')) ($th.Range('Q13:Q18'))
$th.Range('O13').Value2 = 'LỚP BÊ TÔNG BẢO VỆ TỐI THIỂU — TCVN 5574:2018 Bảng 19 (mm)'
$th.Range('O14').Value2 = 'Điều kiện làm việc'; $th.Range('P14').Value2 = 'cmin'; $th.Range('Q14').Value2 = 'Bảng 19'
$b19 = @(
    @('Trong nhà, độ ẩm ≤ 75 %', 20, '1. Trong các gian phòng được che phủ với độ ẩm bình thường và thấp (không lớn hơn 75 %).'),
    @('Trong nhà, độ ẩm > 75 %', 25, '2. Trong các gian phòng được che phủ với độ ẩm nâng cao (lớn hơn 75 %) (khi không có các biện pháp bảo vệ bổ sung).'),
    @('Ngoài trời', 30, '3. Ngoài trời (khi không có các biện pháp bảo vệ bổ sung).'),
    @('Trong đất, móng có bê tông lót', 40, '4. Trong đất (khi không có các biện pháp bảo vệ bổ sung), trong móng khi có lớp bê tông lót.')
)
for ($i = 0; $i -lt 4; $i++) {
    $th.Cells.Item(15 + $i, 15).Value2 = $b19[$i][0]; $th.Cells.Item(15 + $i, 16).Value2 = [double]$b19[$i][1]; $th.Cells.Item(15 + $i, 17).Value2 = $b19[$i][2]
}
$th.Range('O15:O18').HorizontalAlignment = -4131; $th.Range('Q13:Q18').HorizontalAlignment = -4131
$th.Columns.Item('O').ColumnWidth = 28; $th.Columns.Item('Q').ColumnWidth = 90
DatTen 'DieuKien_Bang' '=THDL!$O$15:$P$18'; DatTen 'DieuKien_DS' '=THDL!$O$15:$O$18'
Write-Host 'Bước 5: THDL Bảng 19'

# ---------------- 1. đánh số lại các mục (từ mục cao nhất) ----------------
$soMuc = @{}
foreach ($sn in 'TinhCot', 'TinhCot_NL', 'Report') {
    $ws = $wb.Worksheets.Item($sn)
    if ($sn -eq 'Report') {
        [void](DoiTien $ws '^III\. BIỂU ĐỒ' 'IV. ')
        [void](DoiTien $ws '^II\. TỔNG HỢP' 'III. ')
    } else {
        [void](DoiTien $ws '^V\. KIỂM TRA CHỊU CẮT' 'VI. ')
        [void](DoiTien $ws '^IV\. KẾT QUẢ' 'V. ')
        [void](DoiTien $ws '^III\. ẢNH HƯỞNG' 'IV. ')
        [void](DoiTien $ws '^II\. NỘI LỰC' 'III. ')
    }
    # ghi chú nhắc số mục (của sheet này hoặc sheet khác): II→III, III→IV, IV→V, V→VI
    foreach ($cm in @($ws.Comments)) {
        $t = [string]$cm.Text()
        $t2 = [regex]::Replace($t, 'mục (II|III|IV|V)\b(?![IVX])', { param($m) 'mục ' + @{ 'II' = 'III'; 'III' = 'IV'; 'IV' = 'V'; 'V' = 'VI' }[$m.Groups[1].Value] })
        if ($t2 -ne $t) { [void]$cm.Text($t2); Write-Host "$sn $($cm.Parent.Address(0,0)): ghi chú số mục -> $($t2.Substring(0, [Math]::Min(90, $t2.Length)))" }
    }
}

# ---------------- 2. mục I: sắp lại các nhóm ----------------
foreach ($sn in 'Report', 'TinhCot', 'TinhCot_NL') {
    $ws = $wb.Worksheets.Item($sn)
    XoaHinh $ws @('HINH_QUYUOC', 'HINH_L0', 'TTGH_NL', 'TTGH_NL_KHUNG')
    $mc = $null; foreach ($co in $ws.ChartObjects()) { if ([string]$co.Chart.SeriesCollection(1).Formula -match '!\$AU\$2:') { $mc = $co } }
    $mc.Placement = 3   # tạm không theo ô khi chuyển hàng
    $r1 = Can $ws 2 '^Nhóm 1 [–-] Vật liệu'; $r3 = Can $ws 2 '^Nhóm 3 [–-] Chiều dài'; $r5 = Can $ws 2 '^Nhóm 5 [–-] Kiểm tra'
    # Nhóm 3 (chiều dài) + Nhóm 4 (thông số khác) lên trước Nhóm 1
    [void](DoiHang $ws $r3 ($r5 - 1) $r1)
    $h = @{ cd = (Can $ws 2 '^Nhóm 3 [–-] Chiều dài'); tk = (Can $ws 2 '^Nhóm 4 [–-] Thông số'); vl = (Can $ws 2 '^Nhóm 1 [–-] Vật liệu'); td = (Can $ws 2 '^Nhóm 2 [–-] Tiết diện') }
    $ws.Cells.Item($h.cd, 2).Value2 = 'Nhóm 1 – Chiều dài tính toán'
    $ws.Cells.Item($h.tk, 2).Value2 = 'Nhóm 2 – Thông số khác'
    $ws.Cells.Item($h.vl, 2).Value2 = 'Nhóm 3 – Vật liệu'
    $ws.Cells.Item($h.td, 2).Value2 = 'Nhóm 4 – Tiết diện và cốt thép'
    # Nhóm 2: cmin xuống sau [FS], chèn hàng điều kiện làm việc
    $rFS = Can $ws 3 '^\[FS\]$'; $rCm = Can $ws 3 '^cmin$'
    [void](DoiHang $ws $rCm $rCm ($rFS + 1))
    $rFS = Can $ws 3 '^\[FS\]$'
    ChenHang $ws $rFS ($rFS - 1) 1
    $rDK = $rFS + 1
    $ws.Cells.Item($rDK, 2).Value2 = 'Điều kiện làm việc của kết cấu (Bảng 19)'
    $ws.Cells.Item($rDK, 4).HorizontalAlignment = -4131
    # Nhóm 4: a) Tiết diện: Cx, Cy, c, A; b) Thép dọc: nX, nY, d, n, As,tot, μ; c) Thép đai: dsw, nsw, s
    $r4 = Can $ws 2 '^Nhóm 4 [–-] Tiết diện'; $rII = Can $ws 2 '^Nhóm 5 [–-] Kiểm tra'
    $rc = TimHang $ws 3 '^c$' $r4 $rII; $rA = TimHang $ws 3 '^A$' $r4 $rII
    [void](DoiHang $ws $rA $rA ($rc + 1))
    $rd = TimHang $ws 3 '^d$' $r4 $rII; $rn = TimHang $ws 3 '^n$' $r4 $rII; $rMu = TimHang $ws 3 '^μ$' $r4 $rII
    if (-not ($rc -and $rA -and $rd -and $rn -and $rMu)) { throw "$sn Nhóm 4: thiếu hàng ($rc $rA $rd $rn $rMu)" }
    [void](DoiHang $ws $rn $rMu ($rd + 1))
    $mauA = Can $ws 2 '^a\) Bê tông$'
    $rDsw = TimHang $ws 3 '^dsw$' $r4 $rII; $rnX = TimHang $ws 3 '^nX$' $r4 $rII
    ChenHang $ws ($rDsw - 1) $mauA 1; $ws.Cells.Item($rDsw, 2).Value2 = 'c) Thép đai'
    ChenHang $ws ($rnX - 1) $mauA 1; $ws.Cells.Item($rnX, 2).Value2 = 'b) Thép dọc'
    ChenHang $ws $r4 $mauA 1; $ws.Cells.Item($r4 + 1, 2).Value2 = 'a) Tiết diện'
    # nhãn cũ dài, xuống dòng giữa «song song | Y» khi in
    $ws.Cells.Item((TimHang $ws 3 '^nX$' $r4 (Cuoi $ws)), 2).Value2 = 'Số thanh mỗi cạnh: song song X | Y'
    Write-Host "$sn mục I: Nhóm 1 hàng $($h.cd), Nhóm 2 $(Can $ws 2 '^Nhóm 2 [–-] '), Nhóm 3 $(Can $ws 2 '^Nhóm 3 [–-] '), Nhóm 4 $(Can $ws 2 '^Nhóm 4 [–-] ')"

    # ---------------- 3. Nhóm 5 -> II. KIỂM TRA CẤU TẠO ----------------
    $q = if ($sn -eq 'TinhCot') { '' } else { '_Q' }
    $r5 = Can $ws 2 '^Nhóm 5 [–-] Kiểm tra'; $rIII = Can $ws 2 '^III\. '
    $rRat = TimHang $ws 3 '^Cmax/Cmin$' $r5 $rIII
    if (-not $rRat) { throw "$sn không thấy hàng Cmax/Cmin" }
    [void]$ws.Range("$($rRat):$($rRat + 1)").EntireRow.Delete()
    $rIII = Can $ws 2 '^III\. '
    DanDD ($ws.Range("A$($rIII):H$($rIII)")) ($ws.Range("A$($r5):H$($r5)")); $ws.Rows.Item($r5).RowHeight = $ws.Rows.Item($rIII).RowHeight
    $ws.Cells.Item($r5, 2).Value2 = 'II. KIỂM TRA CẤU TẠO (TCVN 5574:2018, Điều 10.3)'
    ChenHang $ws ($r5 - 1) ($rIII - 1) 1
    $r5++
    # tỉ số cạnh ngoài vùng in (cột I)
    $rat = "MAX(TD_Cx$q,TD_Cy$q)/MIN(TD_Cx$q,TD_Cy$q)"
    $ws.Cells.Item($r5 + 1, 9).Formula = "=""Cạnh dài / cạnh ngắn = ""&TEXT($rat,""0.00"")"
    $ws.Cells.Item($r5 + 2, 9).Formula = "=IF($rat>=4,""⚠ Cạnh dài = ""&TEXT($rat,""0.0"")&"" lần cạnh ngắn (≥ 4): theo TCVN 9386-1:2025 (5.1.2.4) có thể xem là vách. Vẫn bố trí thép như cột được; kỹ sư quyết định."","""")"
    $ws.Cells.Item($r5 + 2, 9).Font.Color = 255; $ws.Cells.Item($r5 + 2, 9).Font.Bold = $true
    $ws.Range("I$($r5 + 1):I$($r5 + 2)").HorizontalAlignment = -4131; $ws.Range("I$($r5 + 1):I$($r5 + 2)").WrapText = $false
    GhiCmt4 $ws.Cells.Item($r5 + 1, 9) 'Ngoài vùng in. TCVN 9386-1:2025 – 5.1.2.4: cấu kiện có tỉ số chiều dài / chiều dày tiết diện > 4 được xem là tường (vách). Cảnh báo khi ≥ 4 (góp ý 08/12/2026).'
    $ws.Columns.Item('I').ColumnWidth = 40
    # hàng trống sau mục II: bỏ khung
    $rIII = Can $ws 2 '^III\. '
    if (-not ($ws.Range("B$($rIII - 1):G$($rIII - 1)").Cells | ? { $_.Formula -ne '' })) { $ws.Range("B$($rIII - 1):G$($rIII - 1)").Borders.LineStyle = -4142 }
}
Write-Host 'Bước 5: mục I, mục II'

# ---------------- 4. điều kiện làm việc, cmin ----------------
$rDK = @{}
foreach ($sn in 'TinhCot', 'Report', 'TinhCot_NL') { $rDK[$sn] = Can $wb.Worksheets.Item($sn) 2 '^Điều kiện làm việc' }
foreach ($sn in 'TinhCot', 'Report') {
    $ws = $wb.Worksheets.Item($sn); $r = $rDK[$sn]
    $ws.Cells.Item($r, 4).Value2 = $b19[0][0]
    $v = $ws.Cells.Item($r, 4).Validation; $v.Add(3, 1, 1, '=DieuKien_DS'); $v.InCellDropdown = $true
    $ws.Cells.Item($r + 1, 4).Formula = "=VLOOKUP(D$r,DieuKien_Bang,2,0)"
}
$ws = $wb.Worksheets.Item('TinhCot_NL'); $ws.Cells.Item($rDK['TinhCot_NL'], 4).Formula = "=Report!`$D`$$($rDK['Report'])"
foreach ($sn in 'TinhCot', 'Report', 'TinhCot_NL') {
    $ws = $wb.Worksheets.Item($sn); $r = $rDK[$sn]
    if ((Txt $ws.Cells.Item($r + 1, 3)) -ne 'cmin') { throw "$sn hàng dưới điều kiện làm việc không phải cmin" }
    GhiCmt4 $ws.Cells.Item($r, 3) 'TCVN 5574:2018 – Bảng 19, chiều dày tối thiểu lớp bê tông bảo vệ: 1) gian phòng che phủ, độ ẩm ≤ 75 %: 20 mm; 2) gian phòng che phủ, độ ẩm > 75 %: 25 mm; 3) ngoài trời: 30 mm; 4) trong đất, trong móng có lớp bê tông lót: 40 mm. Bảng ở THDL O13:Q18.'
    GhiCmt4 $ws.Cells.Item($r + 1, 3) 'Lấy theo điều kiện làm việc ở hàng trên (TCVN 5574:2018 Bảng 19). Chỉ dùng ở mục II: c + dsw ≥ max(cmin; d; 10) và c ≥ max(cmin; dsw; 10) (10.3.1.2).'
}
Write-Host 'Bước 5: điều kiện làm việc'

# ---------------- 5. Report III: a) nén uốn, b) chịu cắt; hàng đếm ra cột I ----------------
$wr = $wb.Worksheets.Item('Report')
$mauA = Can $wr 2 '^a\) Bê tông$'
$rIII = Can $wr 2 '^III\. '
ChenHang $wr $rIII $mauA 1
$wr.Cells.Item($rIII + 1, 2).Value2 = 'a) Khả năng chịu nén uốn (TCVN 5574:2018, Điều 8.1.2.7)'
$rKLc = Can $wr 2 '^Kết luận chung'; $rNot = Can $wr 2 '^Số tổ hợp Not OK'
[void](DoiHang $wr $rKLc $rKLc $rNot)
$rKLn = Can $wr 2 '^Kết luận chung'; $wr.Cells.Item($rKLn, 2).Value2 = 'Kết luận nén uốn'
$rB = Can $wr 2 '^Chịu cắt \(TCVN'
$wr.Range("B$($rB):G$($rB)").UnMerge()
DanDD ($wr.Range("A$($rIII + 1):H$($rIII + 1)")) ($wr.Range("A$($rB):H$($rB)")); $wr.Rows.Item($rB).RowHeight = $wr.Rows.Item($rIII + 1).RowHeight
$wr.Cells.Item($rB, 2).Value2 = 'b) Khả năng chịu cắt (TCVN 5574:2018, Điều 8.1.3)'
# hàng đếm -> cột I (ngoài vùng in), cạnh hàng FS min và tỉ số cắt X; rồi xóa các hàng đã trống
$dem = @(
    @('^Số tổ hợp Not OK', '^Hệ số an toàn nhỏ nhất', 0), @('^Số tổ hợp KIỂM LẠI', '^Hệ số an toàn nhỏ nhất', 1),
    @('^Số tổ hợp chịu cắt Not OK', '^Tỉ số chịu cắt lớn nhất, phương X', 0), @('^Số tổ hợp có σt', '^Tỉ số chịu cắt lớn nhất, phương X', 1)
)
$xoa = @()
foreach ($d in $dem) {
    $rs = Can $wr 2 $d[0]; $rt = (Can $wr 2 $d[1]) + $d[2]
    [void]$wr.Range("B$($rs):G$($rs)").Cut($wr.Range("I$rt")); $xoa += $rs
}
$xoa = @($xoa | Sort-Object -Descending)
foreach ($r in $xoa) {
    if (($wr.Range("A$($r):H$($r)").Cells | ? { [string]$_.Formula -ne '' })) { throw "Report hàng $r chưa trống" }
    [void]$wr.Rows.Item($r).EntireRow.Delete()
}
foreach ($d in $dem) { $r = TimHang $wr 9 $d[0] 1 (Cuoi $wr); if (-not $r) { throw "Report: mất hàng đếm $($d[0])" } }
Write-Host "Report III: hàng đếm ra cột I, xóa hàng $($xoa -join ', ')"
$wr.Columns.Item('I').ColumnWidth = 40

# ---------------- 6. hàng 3, hàng 5 ----------------
foreach ($w in $wb.Worksheets) {
    for ($r = 1; $r -le 5; $r++) { for ($k = 1; $k -le 3; $k++) {
        $c = $w.Cells.Item($r, $k); if ([string]$c.Formula -match 'BT_Ten') { $c.Formula = '="BẢNG TÍNH CỘT"'; Write-Host "$($w.Name) $($c.Address(0,0)): BẢNG TÍNH CỘT" } } }
}
$tde = 'KIỂM TRA CỘT BÊ TÔNG CỐT THÉP: NÉN UỐN XIÊN VÀ CHỊU CẮT (TCVN 5574:2018)'
$wb.Worksheets.Item('TinhCot').Range('B5').Value2 = $tde
$wb.Worksheets.Item('TinhCot_NL').Range('B5').Value2 = $tde + ' – MỘT TỔ HỢP'
$wb.Worksheets.Item('Report').Range('B5').Value2 = $tde + ' – NHIỀU TỔ HỢP'

# ---------------- 7. bỏ hình trạng thái giới hạn (TinhCot_NL) và mã VBA ----------------
$vp = $wb.VBProject
$cmod = $vp.VBComponents.Item('C01_NhieuToHop').CodeModule
foreach ($p in 'VeTTGHNL', 'VeHinhTTGH', 'DatKhung', 'Pi180', 'ChuHinh') {
    try { $a = $cmod.ProcStartLine($p, 0); $n = $cmod.ProcCountLines($p, 0); $cmod.DeleteLines($a, $n); Write-Host "VBA: xóa $p ($n dòng)" } catch { Write-Host "VBA: không có $p" }
}
$n = $cmod.CountOfLines; $dong = $cmod.Lines(1, $n) -split "`r`n"
$a = -1; $b = -1
for ($i = 0; $i -lt $dong.Count; $i++) {
    if ($dong[$i].StartsWith("' ---------- Rev05: hinh trang thai gioi han")) { $a = $i }
    if ($a -ge 0 -and $b -lt 0 -and $i -gt $a -and $dong[$i].StartsWith("' ----------")) { $b = $i }
}
if ($a -ge 0 -and $b -gt $a) { $cmod.DeleteLines($a + 1, $b - $a) }
$n = $cmod.CountOfLines; $dong = $cmod.Lines(1, $n) -split "`r`n"
for ($i = $dong.Count - 1; $i -ge 0; $i--) {
    $t = $dong[$i].Trim()
    if ($t -eq 'VeTTGHNL True' -or $t -like "' TinhCot_NL da tinh to hop nguy hiem nhat: ve trang thai gioi han*") { $cmod.DeleteLines($i + 1, 1) }
    elseif ($dong[$i] -match 'Excel muc V cua') { $cmod.ReplaceLine($i + 1, $dong[$i].Replace('Excel muc V cua', 'Excel muc VI cua')) }
}
$wn = $wb.Worksheets.Item('TinhCot_NL')
$cm = $vp.VBComponents.Item([string]$wn.CodeName).CodeModule
for ($i = $cm.CountOfLines; $i -ge 1; $i--) { if ($cm.Lines($i, 1).Trim() -eq 'VeTTGHNL') { $cm.DeleteLines($i, 1) } }
$tat = ''; foreach ($c in $vp.VBComponents) { $m = $c.CodeModule; if ($m.CountOfLines) { $tat += $m.Lines(1, $m.CountOfLines) } }
if ($tat -match 'VeTTGHNL|VeHinhTTGH|Pi180|ChuHinh|DatKhung') { throw 'VBA còn gọi thủ tục hình trạng thái giới hạn' }
Write-Host 'Bước 5: bỏ hình trạng thái giới hạn'

# ---------------- 8. hình, khổ in, Rev ----------------
foreach ($sn in 'TinhCot', 'TinhCot_NL', 'Report') {
    $ws = $wb.Worksheets.Item($sn)
    $rN4 = Can $ws 2 '^Nhóm 4 [–-] '; $rII = Can $ws 2 '^II\. '
    $mc = $null; foreach ($co in $ws.ChartObjects()) { if ([string]$co.Chart.SeriesCollection(1).Formula -match '!\$AU\$2:') { $mc = $co } }
    [double]$x0 = [double]$ws.Columns.Item('F').Left + 2; [double]$w0 = [double]$ws.Columns.Item('H').Left - $x0 - 2
    [double]$y0 = [double]$ws.Rows.Item($rN4 + 1).Top + 2; [double]$h0 = [double]$ws.Rows.Item($rII - 1).Top - $y0 - 16   # chừa 12 pt: bản in TinhCot_NL lệch hình xuống so với hàng
    [double]$s = [Math]::Min($w0, $h0); [double]$xx = $x0 + ($w0 - $s) / 2
    $mc.Left = $xx; $mc.Top = $y0; $mc.Width = $s; $mc.Height = $s; $mc.Placement = 2
    $c = $mc.Chart; if ($c.HasLegend) { $c.Legend.Top = [double]$c.ChartArea.Height - [double]$c.Legend.Height - 1 }
    VeHinhNhom1 $ws $(if ($sn -eq 'TinhCot') { 'TT' } else { 'TT_NL' })
    $last = Cuoi $ws; foreach ($co in $ws.ChartObjects()) { $rb = $co.BottomRightCell.Row; if ($rb -gt $last) { $last = $rb } }
    $ws.ResetAllPageBreaks()
    $ws.PageSetup.PrintArea = "`$B`$1:`$G`$$last"
    $ngat = if ($sn -eq 'Report') { @('^III\. ', '^IV\. ') } else { @('^III\. ', '^V\. ', '^VI\. ') }
    foreach ($re in $ngat) { [void]$ws.HPageBreaks.Add($ws.Cells.Item((Can $ws 2 $re), 1)) }
    Write-Host "$sn in: B1:G$last; mặt cắt hàng $($rN4 + 1)"
}
foreach ($w in $wb.Worksheets) {
    $ps = $w.PageSetup
    foreach ($p in 'LeftFooter', 'CenterFooter', 'RightFooter', 'LeftHeader', 'CenterHeader', 'RightHeader') {
        $v = [string]$ps.$p; if ($v -match 'Rev \d\d') { $ps.$p = ($v -replace 'Rev \d\d', 'Rev 06') }
    }
}
$wb.Names.Item('BT_Rev').RefersToRange.Value2 = [double]6
$xl.Calculation = -4105; $xl.CalculateFull()
$wb.Save()
Write-Host 'Bước 5: xong'
