# Bước 4 của dung_rev05.ps1 (dot-source, dùng $wb, $xl và các hàm của dung_rev05.ps1). Góp ý 07/12/2026:
#   - Nhóm 1b: mác thép đai, Rsw (THDL bảng 14, ThepDai_Bang); Nhóm 2: c tính tới mép ngoài cốt đai, cmin (Bảng 19),
#     đường kính đai, số nhánh đai song song X | Y, bước đai vùng đầu | giữa cột;
#   - tọa độ thép dọc: a = C/2 − c − dsw − d/2 (TT, TT_NL, TD_NL); biểu đồ mặt cắt vẽ đai ngoài và các nhánh trong;
#   - Nhóm 5 – Kiểm tra cấu tạo (10.3.1, 10.3.2, 10.3.3.3, 10.3.4.2, 10.3.4.4, 10.3.4.5) và cảnh báo cạnh dài > 4 lần cạnh ngắn;
#   - II. NỘI LỰC: V2, V3; mục V. KIỂM TRA CHỊU CẮT (TinhCot, TinhCot_NL) theo docs/tinh-toan/TCVN/C01_TCVN_04_ChiuCat.md;
#   - nhiều tổ hợp: VBA TinhCatNL (cat_nl.vba) ghi KetQua U:AA, Report mục II thêm tổng hợp cắt.
$ErrorActionPreference = 'Stop'
. (Join-Path $here 'buoc4_ham.ps1')

# ---------------- 1. THDL: cốt thép đai, Bảng 14 ----------------
$th = $wb.Worksheets.Item('THDL')
DanDD ($th.Range('I5:J11')) ($th.Range('O5'))
$th.Range('O5').Value2 = 'CỐT THÉP ĐAI — TCVN 5574:2018 Bảng 14 (MPa)'
$th.Range('O6').Value2 = 'Mác'; $th.Range('P6').Value2 = 'Rsw'
$rsw = @(@('CB240-T', 170), @('CB300-T', 210), @('CB300-V', 210), @('CB400-V', 280), @('CB500-V', 300))
for ($i = 0; $i -lt 5; $i++) { $th.Cells.Item(7 + $i, 15).Value2 = $rsw[$i][0]; $th.Cells.Item(7 + $i, 16).Value2 = [double]$rsw[$i][1] }
$th.Columns.Item('O').ColumnWidth = 10; $th.Columns.Item('P').ColumnWidth = 8
DatTen 'ThepDai_Bang' '=THDL!$O$7:$P$11'; DatTen 'ThepDai_DS' '=THDL!$O$7:$O$11'

# ---------------- 2. ô nhập: Nhóm 1b, Nhóm 2 (TinhCot, Report; TinhCot_NL lấy từ Report) ----------------
$giaTri = @{
    'TinhCot' = @{ cmin = 20; dsw = 8; nswX = 4; nswY = 2; s1 = 100; s2 = 200; V2 = 120; V3 = 60 }
    'Report'  = @{ cmin = 20; dsw = 8; nswX = 8; nswY = 2; s1 = 100; s2 = 200 }
}
$tenO = @{}   # sheet -> @{ khóa -> hàng }
foreach ($sn in 'TinhCot', 'Report', 'TinhCot_NL') {
    $ws = $wb.Worksheets.Item($sn); $o = @{}
    $lk = ($sn -eq 'TinhCot_NL')
    # --- Nhóm 1b: sau εs,u ---
    $rEsu = Hang $ws '^εs,u$' 3
    ChenHang $ws $rEsu (Hang $ws '^Mác thép dọc') 1
    ChenHang $ws ($rEsu + 1) (Hang $ws '^Cường độ chịu kéo tính toán của cốt thép$') 1
    $o.mac = $rEsu + 1; $o.rsw = $rEsu + 2
    DatO $ws $o.mac 'Mác thép đai' '' $null ''
    DatO $ws $o.rsw 'Cường độ chịu kéo tính toán của cốt thép đai' 'Rsw' $null 'MPa'
    # --- Nhóm 2 ---
    $rc = Hang $ws '^c$' 3
    $ws.Cells.Item($rc, 2).Value2 = 'Lớp bê tông bảo vệ (tới mép ngoài cốt đai)'
    ChenHang $ws $rc $rc 1; $o.c = $rc; $o.cmin = $rc + 1
    DatO $ws $o.cmin 'Lớp bê tông bảo vệ tối thiểu (Bảng 19)' 'cmin' $null 'mm'
    $rd = Hang $ws '^d$' 3
    $rnX = Hang $ws '^nX$' 3
    ChenHang $ws $rd $rc 1; $o.dsw = $rd + 1
    DatO $ws $o.dsw 'Đường kính cốt đai' 'dsw' $null 'mm'
    ChenHang $ws ($rd + 1) $rnX 2; $o.nswX = $rd + 2; $o.nswY = $rd + 3
    DatO $ws $o.nswX 'Số nhánh đai: song song X | song song Y' 'nsw,X' $null 'nhánh'
    DatO $ws $o.nswY '' 'nsw,Y' $null 'nhánh'
    ChenHang $ws ($rd + 3) $rnX 2; $o.s1 = $rd + 4; $o.s2 = $rd + 5
    DatO $ws $o.s1 'Bước đai: vùng đầu cột | vùng giữa cột' 's1' $null 'mm'
    DatO $ws $o.s2 '' 's2' $null 'mm'
    $o.rbt = Hang $ws '^Rbt$' 3
    $tenO[$sn] = $o
}
# giá trị, công thức, tên
foreach ($sn in 'TinhCot', 'Report') {
    $ws = $wb.Worksheets.Item($sn); $o = $tenO[$sn]; $g = $giaTri[$sn]; $q = if ($sn -eq 'TinhCot') { '' } else { '_Q' }
    $ws.Cells.Item($o.mac, 4).Value2 = 'CB240-T'
    $v = $ws.Cells.Item($o.mac, 4).Validation; $v.Add(3, 1, 1, '=ThepDai_DS'); $v.InCellDropdown = $true
    $ws.Cells.Item($o.rsw, 4).Formula = "=VLOOKUP(VL_ThepDai$q,ThepDai_Bang,2,0)"
    foreach ($k in 'cmin', 'dsw', 'nswX', 'nswY', 's1', 's2') { $ws.Cells.Item($o[$k], 4).Value2 = [double]$g[$k] }
}
$ds = [ordered]@{ VL_ThepDai = 'mac'; VL_Rsw = 'rsw'; VL_Rbt = 'rbt'; TD_cmin = 'cmin'; TD_dsw = 'dsw'; TD_nswX = 'nswX'; TD_nswY = 'nswY'; TD_s1 = 's1'; TD_s2 = 's2' }
$td = $wb.Worksheets.Item('TD_NL'); $r = 29
foreach ($k in $ds.Keys) {
    DatTen $k "=TinhCot!`$D`$$($tenO['TinhCot'][$ds[$k]])"
    $td.Cells.Item($r, 53).Value2 = $k; $td.Cells.Item($r, 54).Formula = "=Report!`$D`$$($tenO['Report'][$ds[$k]])"; $td.Cells.Item($r, 55).Value2 = "$($k)_Q"
    DatTen "$($k)_Q" "=TD_NL!`$BB`$$r"; $r++
}
# TinhCot_NL: lấy từ Report
$wn = $wb.Worksheets.Item('TinhCot_NL'); $on = $tenO['TinhCot_NL']; $or = $tenO['Report']
foreach ($k in 'mac', 'rsw', 'cmin', 'dsw', 'nswX', 'nswY', 's1', 's2') { $wn.Cells.Item($on[$k], 4).Formula = "=Report!`$D`$$($or[$k])" }
# chú thích (comment ô ký hiệu)
foreach ($sn in 'TinhCot', 'Report', 'TinhCot_NL') {
    $ws = $wb.Worksheets.Item($sn); $o = $tenO[$sn]
    GhiCmt4 $ws.Cells.Item($o.mac, 3) 'Thép làm cốt đai. Rsw theo TCVN 5574:2018 Bảng 14 (sheet THDL, cột O:P).'
    GhiCmt4 $ws.Cells.Item($o.rsw, 3) 'TCVN 5574:2018 – Bảng 14: Rsw của cốt thép ngang (đai). CB240-T 170; CB300-T, CB300-V 210; CB400-V 280; CB500-V 300 MPa.'
    GhiCmt4 $ws.Cells.Item($o.c, 3) 'Khoảng cách từ mép bê tông đến mép ngoài cốt đai. Tâm thép dọc cách mép: c + dsw + d/2. TCVN 5574:2018 – 10.3.1.'
    GhiCmt4 $ws.Cells.Item($o.cmin, 3) 'TCVN 5574:2018 – Bảng 19: lớp bảo vệ tối thiểu theo điều kiện môi trường (20, 25, 30, 40 mm). Dùng ở Nhóm 5.'
    GhiCmt4 $ws.Cells.Item($o.dsw, 3) 'Đường kính cốt đai (đai ngoài và các nhánh trong). TCVN 5574:2018 – 10.3.4.2: dsw ≥ 0,25·d và ≥ 6 mm.'
    GhiCmt4 $ws.Cells.Item($o.nswX, 3) 'Số nhánh đai song song phương X (cả hai nhánh của đai ngoài), cắt qua vết nứt khi lực cắt song song X (V3). Đếm theo bản vẽ bố trí.'
    GhiCmt4 $ws.Cells.Item($o.nswY, 3) 'Số nhánh đai song song phương Y (cả hai nhánh của đai ngoài), dùng khi lực cắt song song Y (V2).'
    GhiCmt4 $ws.Cells.Item($o.s1, 3) 'Bước đai vùng đầu cột (vùng tới hạn). TCVN 5574:2018 – 10.3.4.3, 10.3.4.4.'
    GhiCmt4 $ws.Cells.Item($o.s2, 3) 'Bước đai vùng giữa cột. Lực cắt cột không đổi theo chiều cao nên bước này thường quyết định.'
}
Write-Host 'Bước 4: ô nhập cốt đai'

# ---------------- 3. tọa độ thép dọc: trừ thêm dsw ----------------
foreach ($sn in 'TT', 'TT_NL', 'TD_NL') {
    $t = $wb.Worksheets.Item($sn)
    [void]$t.UsedRange.Replace('TD_c_Q-', 'TD_c_Q-TD_dsw_Q-', 2, 1, $true)
    [void]$t.UsedRange.Replace('TD_c-', 'TD_c-TD_dsw-', 2, 1, $true)
}
Write-Host ('TT!AY3 = ' + $wb.Worksheets.Item('TT').Range('AY3').Formula + ' ; TT_NL!AY3 = ' + $wb.Worksheets.Item('TT_NL').Range('AY3').Formula)

# ---------------- 4. Nhóm 5 – Kiểm tra cấu tạo ----------------
foreach ($sn in 'TinhCot', 'Report', 'TinhCot_NL') {
    $ws = $wb.Worksheets.Item($sn); $q = if ($sn -eq 'TinhCot') { '' } else { '_Q' }
    $r4 = Hang $ws '^Nhóm 4 '; $rII = Hang $ws '^II\. '
    $rCuoi = $rII - 1; while ((Txt $ws.Cells.Item($rCuoi, 2)) -eq '' -and $rCuoi -gt $r4) { $rCuoi-- }
    $mauKQ = Hang $ws '^Hàm lượng cốt thép'
    $n5 = 11
    ChenHang $ws $rCuoi $r4 1
    $h5 = $rCuoi + 1; $ws.Cells.Item($h5, 2).Value2 = 'Nhóm 5 – Kiểm tra cấu tạo'
    ChenHang $ws $h5 $mauKQ ($n5 - 1) 1
    $o = $tenO[$sn]; $o.n5 = $h5
    $sx = "2*P_aX$q/(TD_nX$q-1)"; $sy = "2*P_aY$q/(TD_nY$q-1)"
    $muf = "MAX(TD_nX$q,TD_nY$q)*PI()*TD_d$q^2/4/(TD_Cx$q*TD_Cy$q)"
    $smx = "IF($muf>0.015,MIN(10*TD_d$q,300),MIN(15*TD_d$q,500))"
    $gX = "CEILING((TD_nX$q-1)/(TD_nswY$q-1),1)"; $gY = "CEILING((TD_nY$q-1)/(TD_nswX$q-1),1)"
    $rat = "MAX(TD_Cx$q,TD_Cy$q)/MIN(TD_Cx$q,TD_Cy$q)"
    $dong = @(
        @('Lớp bảo vệ thép dọc: c + dsw ≥ max(cmin; d; 10)', 'c + dsw', "=TEXT(TD_c$q+TD_dsw$q,""0"")&"" ≥ ""&TEXT(MAX(TD_cmin$q,TD_d$q,10),""0"")", "=IF(TD_c$q+TD_dsw$q>=MAX(TD_cmin$q,TD_d$q,10),""OK"",""Not OK"")", 'TCVN 5574:2018 – 10.3.1.2 và Bảng 19: lớp bảo vệ của thép dọc không nhỏ hơn đường kính thanh, 10 mm và giá trị Bảng 19.'),
        @('Lớp bảo vệ cốt đai: c ≥ max(cmin; dsw; 10)', 'c', "=TEXT(TD_c$q,""0"")&"" ≥ ""&TEXT(MAX(TD_cmin$q,TD_dsw$q,10),""0"")", "=IF(TD_c$q>=MAX(TD_cmin$q,TD_dsw$q,10),""OK"",""Not OK"")", 'TCVN 5574:2018 – 10.3.1.2 và Bảng 19: lớp bảo vệ của cốt đai.'),
        @('Đường kính cốt đai ≥ max(0,25d; 6)', 'dsw', "=TEXT(TD_dsw$q,""0"")&"" ≥ ""&TEXT(MAX(0.25*TD_d$q,6),""0.0"")", "=IF(TD_dsw$q>=MAX(0.25*TD_d$q,6),""OK"",""Not OK"")", 'TCVN 5574:2018 – 10.3.4.2: đường kính cốt thép ngang trong cấu kiện chịu nén không nhỏ hơn 0,25 lần đường kính lớn nhất của thép dọc và không nhỏ hơn 6 mm (8 mm với B70–B100).'),
        @('Bước đai ≤ 15d, 500 (10d, 300 khi μ > 1,5 %)', 'max(s1, s2)', "=TEXT(MAX(TD_s1$q,TD_s2$q),""0"")&"" ≤ ""&TEXT($smx,""0"")", "=IF(MAX(TD_s1$q,TD_s2$q)<=$smx,""OK"",""Not OK"")", 'TCVN 5574:2018 – 10.3.4.4: bước cốt đai cấu kiện chịu nén ≤ 15d và ≤ 500 mm; khi hàm lượng thép dọc chịu nén ở một cạnh > 1,5 %: ≤ 10d và ≤ 300 mm. μ một cạnh = max(nX; nY)·πd²/4 / (Cx·Cy).'),
        @('Khoảng cách trục thanh dọc ≤ 400', 'sX | sY', "=TEXT($sx,""0"")&"" | ""&TEXT($sy,""0"")", "=IF(MAX($sx,$sy)<=400,""OK"",""Not OK"")", 'TCVN 5574:2018 – 10.3.3.3: khoảng cách giữa các thanh dọc cột ≤ 400 mm theo phương vuông góc mặt phẳng uốn (≤ 500 mm trong mặt phẳng uốn). Lấy 400 cho cả hai phương.'),
        @('Khoảng hở giữa thanh dọc ≥ max(d; 50)', 'min(s) − d', "=TEXT(MIN($sx,$sy)-TD_d$q,""0"")&"" ≥ ""&TEXT(MAX(TD_d$q,50),""0"")", "=IF(MIN($sx,$sy)-TD_d$q>=MAX(TD_d$q,50),""OK"",""Not OK"")", 'TCVN 5574:2018 – 10.3.2: khoảng hở giữa các thanh dọc đặt đứng khi đổ bê tông ≥ đường kính thanh và ≥ 50 mm.'),
        @('Đai giữ thanh dọc cạnh song song X', 'cách nhánh', "=IFERROR(TEXT($gX*$sx,""0"")&"" mm"",""—"")", "=IFERROR(IF(OR(AND(TD_Cx$q<=400,TD_nX$q<=4),AND($gX<=2,$gX*$sx<=400)),""OK"",""Not OK""),""Not OK"")", 'TCVN 5574:2018 – 10.3.4.5: cách một thanh dọc phải có một thanh nằm ở góc uốn của đai, các nhánh cách nhau ≤ 400 mm; cạnh ≤ 400 mm có ≤ 4 thanh thì cho phép một đai. Nhánh song song Y giữ thanh của cạnh song song X.'),
        @('Đai giữ thanh dọc cạnh song song Y', 'cách nhánh', "=IFERROR(TEXT($gY*$sy,""0"")&"" mm"",""—"")", "=IFERROR(IF(OR(AND(TD_Cy$q<=400,TD_nY$q<=4),AND($gY<=2,$gY*$sy<=400)),""OK"",""Not OK""),""Not OK"")", 'TCVN 5574:2018 – 10.3.4.5. Nhánh song song X giữ thanh của cạnh song song Y.'),
        @('Tỉ số cạnh dài / cạnh ngắn', 'Cmax/Cmin', "=TEXT($rat,""0.00"")", "=IF($rat>4,""⚠ > 4"",""≤ 4"")", 'TCVN 9386-1:2025 – 5.1.2.4: cấu kiện có tỉ số chiều dài / chiều dày tiết diện > 4 được xem là tường (vách).')
    )
    for ($i = 0; $i -lt $dong.Count; $i++) {
        $rr = $h5 + 1 + $i; $d = $dong[$i]
        if ($sn -eq 'TinhCot_NL') {
            $rp = $tenO['Report'].n5 + 1 + $i
            DatO $ws $rr $d[0] $d[1] "=Report!`$D`$$rp" "=Report!`$E`$$rp"
        } else { DatO $ws $rr $d[0] $d[1] $d[2] $d[3] }
        GhiCmt4 $ws.Cells.Item($rr, 3) $d[4]
        $ws.Cells.Item($rr, 4).HorizontalAlignment = -4152; $ws.Cells.Item($rr, 5).HorizontalAlignment = -4108
    }
    KhongDat $ws.Range("E$($h5 + 1):E$($h5 + $dong.Count)")
    # hàng cảnh báo cạnh dài, merge B:G
    $rw = $h5 + $n5 - 1
    $m = $ws.Range("B$($rw):G$($rw)"); $m.UnMerge(); [void]$m.ClearContents(); $m.Merge(); $m.WrapText = $true; $m.HorizontalAlignment = -4131
    $m.Interior.Pattern = -4142; $m.Font.Color = 255; $m.Font.Bold = $true
    if ($sn -eq 'TinhCot_NL') { $ws.Cells.Item($rw, 2).Formula = "=Report!`$B`$$($tenO['Report'].n5 + $n5 - 1)&""""" }
    else { $ws.Cells.Item($rw, 2).Formula = "=IF($rat>4,""⚠ Cạnh dài = ""&TEXT($rat,""0.0"")&"" lần cạnh ngắn (> 4): theo TCVN 9386-1:2025 (5.1.2.4) cấu kiện được xem là vách. Nên bố trí như vách đơn (vùng biên, vùng giữa) và kiểm bằng bảng tính ShearWall."","""")" }
    $ws.Rows.Item($rw).RowHeight = 26
    $o.canh = $rw
    # hàng trống ngay sau Nhóm 5: bỏ khung
    if (-not ($ws.Range("B$($rw + 1):G$($rw + 1)").Cells | ? { $_.Formula -ne '' })) { $ws.Range("B$($rw + 1):G$($rw + 1)").Borders.LineStyle = -4142 }
}
Write-Host 'Bước 4: Nhóm 5'

# ---------------- 5. II. NỘI LỰC: V2, V3 ----------------
$wsT = $wb.Worksheets.Item('TinhCot')
$rM3 = Hang $wsT '^M3$' 3
ChenHang $wsT $rM3 $rM3 2 1
DatO $wsT ($rM3 + 1) 'Lực cắt V2 (song song Y = cạnh Cy, đi với M3)' 'V2' ([double]$giaTri['TinhCot'].V2) 'kN'
DatO $wsT ($rM3 + 2) 'Lực cắt V3 (song song X = cạnh Cx, đi với M2)' 'V3' ([double]$giaTri['TinhCot'].V3) 'kN'
DatTen 'NL_V2' "=TinhCot!`$D`$$($rM3 + 1)"; DatTen 'NL_V3' "=TinhCot!`$D`$$($rM3 + 2)"
$t = $wb.Worksheets.Item('TT_NL')
$t.Range('BA17').Value2 = 'Cột V2'; $t.Range('BB17').Formula = '=IF(NL_hR_Q=0,0,IFERROR(MATCH("V2",INDEX(NoiLuc!$A$11:$BA$16,NL_hR_Q-10,0),0),0))'; $t.Range('BC17').Value2 = 'NL_cV2_Q'
$t.Range('BA18').Value2 = 'Cột V3'; $t.Range('BB18').Formula = '=IF(NL_hR_Q=0,0,IFERROR(MATCH("V3",INDEX(NoiLuc!$A$11:$BA$16,NL_hR_Q-10,0),0),0))'; $t.Range('BC18').Value2 = 'NL_cV3_Q'
DatTen 'NL_cV2_Q' '=TT_NL!$BB$17'; DatTen 'NL_cV3_Q' '=TT_NL!$BB$18'
$t.Range('BA19').Value2 = 'V2'; $t.Range('BB19').Formula = '=IF(OR(NL_Dong_Q=0,NL_cV2_Q=0),"—",INDEX(NoiLuc!$A:$BA,NL_Dong_Q,NL_cV2_Q))'; $t.Range('BC19').Value2 = 'NL_V2v_Q'
$t.Range('BA20').Value2 = 'V3'; $t.Range('BB20').Formula = '=IF(OR(NL_Dong_Q=0,NL_cV3_Q=0),"—",INDEX(NoiLuc!$A:$BA,NL_Dong_Q,NL_cV3_Q))'; $t.Range('BC20').Value2 = 'NL_V3v_Q'
DatTen 'NL_V2v_Q' '=TT_NL!$BB$19'; DatTen 'NL_V3v_Q' '=TT_NL!$BB$20'
$rM3 = Hang $wn '^M3$' 3
ChenHang $wn $rM3 $rM3 2 1
DatO $wn ($rM3 + 1) 'Lực cắt V2 (song song Y = cạnh Cy, đi với M3)' 'V2' '=IF(NL_Dong_Q=0,"—",NL_V2v_Q)' 'kN'
DatO $wn ($rM3 + 2) 'Lực cắt V3 (song song X = cạnh Cx, đi với M2)' 'V3' '=IF(NL_Dong_Q=0,"—",NL_V3v_Q)' 'kN'
DatTen 'NL_V2_Q' "=TinhCot_NL!`$D`$$($rM3 + 1)"; DatTen 'NL_V3_Q' "=TinhCot_NL!`$D`$$($rM3 + 2)"
foreach ($ws in $wsT, $wn) {
    $r2 = Hang $ws '^V2$' 3
    GhiCmt4 $ws.Cells.Item($r2, 3) 'ETABS V2: lực cắt theo trục địa phương 2, song song cạnh Cy (t3). Dùng cho kiểm tra cắt phương Y (mục V).'
    GhiCmt4 $ws.Cells.Item($r2 + 1, 3) 'ETABS V3: lực cắt theo trục địa phương 3, song song cạnh Cx (t2). Dùng cho kiểm tra cắt phương X (mục V).'
}
Write-Host 'Bước 4: V2, V3'

# ---------------- 6. V. KIỂM TRA CHỊU CẮT (TinhCot, TinhCot_NL) ----------------
foreach ($sn in 'TinhCot', 'TinhCot_NL') {
    $ws = $wb.Worksheets.Item($sn); $q = if ($sn -eq 'TinhCot') { '' } else { '_Q' }
    $rIV = Hang $ws '^IV\. '; $rKL = Hang $ws '^Kết luận$'
    $b3 = BangIII $ws; $rHd = $b3[0] + 1; $rDl = $rHd + 4
    $last = Cuoi $ws; foreach ($co in $ws.ChartObjects()) { $rb = $co.BottomRightCell.Row; if ($rb -gt $last) { $last = $rb } }
    $r0 = $last + 2
    $Rbt = "VL_Rbt$q*VL_gb1$q"
    $p = @{ 'D' = @("ABS(NL_V3$q)", "TD_Cy$q", "TD_Cx$q", "TD_nswX$q"); 'E' = @("ABS(NL_V2$q)", "TD_Cx$q", "TD_Cy$q", "TD_nswY$q") }
    $hang = [ordered]@{}
    $ds = @(
        @('Q', 'Lực cắt (trị tuyệt đối)', 'Q', { param($k) "=IFERROR($($p[$k][0]),0)" }, 'kN', 'Qx = |V3|, Qy = |V2| (ETABS).'),
        @('b', 'Bề rộng tiết diện (vuông góc phương cắt)', 'b', { param($k) "=$($p[$k][1])" }, 'mm', ''),
        @('h', 'Chiều cao tiết diện (theo phương cắt)', 'h', { param($k) "=$($p[$k][2])" }, 'mm', ''),
        @('h0', 'Chiều cao làm việc: h − c − dsw − d/2', 'h0', { param($k) "=$k{h}-TD_c$q-TD_dsw$q-TD_d$q/2" }, 'mm', 'Tới tâm thanh thép dọc; c tính tới mép ngoài cốt đai.'),
        @('sg', 'Ứng suất trung bình do lực dọc (âm: nén)', 'σ = P/A', { param($k) "=IFERROR(NL_P$q*1000/IF(TD_As$q/(TD_Cx$q*TD_Cy$q)<=0.03,TD_Cx$q*TD_Cy$q,TD_Cx$q*TD_Cy$q+VL_Es$q/VL_Eb$q*TD_As$q),0)" }, 'MPa', 'TCVN 5574:2018 – 8.1.3.3.2: ứng suất trung bình; được bỏ qua cốt thép khi μ ≤ 3 % (μ > 3 %: A + Es/Eb·As).'),
        @('phi', 'Hệ số kể đến lực dọc', 'φn', { param($k) "=IF($k{sg}<=0,IF(-$k{sg}<=0.25*VL_Rb$q,1-$k{sg}/VL_Rb$q,IF(-$k{sg}<=0.75*VL_Rb$q,1.25,MAX(0,5*(1+$k{sg}/VL_Rb$q)))),MAX(0,1-$k{sg}/(2*$Rbt)))" }, '', 'TCVN 5574:2018 – 8.1.3.3.2. Nén: 1 + σ/Rb (≤ 0,25Rb); 1,25 (≤ 0,75Rb); 5(1 − σ/Rb) (≤ Rb). Kéo: 1 − σt/(2Rbt) ≥ 0; khi σt > Rbt lấy theo SP 63.13330.2018 (sửa đổi 2) 8.1.34. Rb dùng như phần nén uốn (Rb·γb1·γb3), Rbt·γb1.'),
        @('qb88', 'Khả năng dải bê tông nghiêng: 0,3·φn·Rb·b·h0', 'Qb,max', { param($k) "=0.3*$k{phi}*VL_Rb$q*$k{b}*$k{h0}/1000" }, 'kN', 'TCVN 5574:2018 – (88), φb1 = 0,3; nhân φn theo 8.1.3.3.2.'),
        @('asw', 'Diện tích một nhánh đai', 'Asw', { param($k) "=PI()*TD_dsw$q^2/4" }, 'mm²', ''),
        @('n', 'Số nhánh đai song song phương cắt', 'nsw', { param($k) "=$($p[$k][3])" }, 'nhánh', ''),
        @('q1', 'Cốt đai trên 1 mm, vùng đầu: Rsw·nsw·Asw/s1', 'qsw (s1)', { param($k) "=VL_Rsw$q*$k{n}*$k{asw}/TD_s1$q" }, 'N/mm', 'TCVN 5574:2018 – (92).'),
        @('q2', 'Cốt đai trên 1 mm, vùng giữa: Rsw·nsw·Asw/s2', 'qsw (s2)', { param($k) "=VL_Rsw$q*$k{n}*$k{asw}/TD_s2$q" }, 'N/mm', 'TCVN 5574:2018 – (92).'),
        @('lim', 'Điều kiện kể cốt đai: qsw ≥ 0,25·Rbt·b', '0,25·Rbt·b', { param($k) "=0.25*$Rbt*$k{b}" }, 'N/mm', 'TCVN 5574:2018 – (96). Không đạt thì không kể cốt đai (Qsw,1 = 0), như DCE (chốt 07/12/2026).'),
        @('smax', 'Bước đai lớn nhất được kể: Rbt·b·h0²/Q', 'sw,max', { param($k) "=IF($k{Q}>0,$Rbt*$k{b}*$k{h0}^2/($k{Q}*1000),""—"")" }, 'mm', 'TCVN 5574:2018 – (98). Không đạt thì Qsw,1 = 0 (câu sau công thức (98)).'),
        @('ke', 'Kể cốt đai? vùng đầu | vùng giữa', '(96), (98)', { param($k) "=IF(AND($k{q1}>=$k{lim},TD_s1$q<=$k{smax}),""Có"",""Không"")&"" | ""&IF(AND($k{q2}>=$k{lim},TD_s2$q<=$k{smax}),""Có"",""Không"")" }, '', ''),
        @('qb1', 'Lực cắt bê tông chịu: 0,5·φn·Rbt·b·h0', 'Qb,1', { param($k) "=0.5*$k{phi}*$Rbt*$k{b}*$k{h0}/1000" }, 'kN', 'TCVN 5574:2018 – (94), nhân φn theo 8.1.3.3.2. Không dùng hệ số gần gối a (chốt 07/12/2026).'),
        @('qs1', 'Lực cắt cốt đai chịu, vùng đầu cột: qsw·h0', 'Qsw,1 (s1)', { param($k) "=IF(AND($k{q1}>=$k{lim},TD_s1$q<=$k{smax}),$k{q1}*$k{h0}/1000,0)" }, 'kN', 'TCVN 5574:2018 – (95).'),
        @('qs2', 'Lực cắt cốt đai chịu, vùng giữa cột: qsw·h0', 'Qsw,1 (s2)', { param($k) "=IF(AND($k{q2}>=$k{lim},TD_s2$q<=$k{smax}),$k{q2}*$k{h0}/1000,0)" }, 'kN', 'TCVN 5574:2018 – (95).'),
        @('qu1', 'Khả năng chịu cắt, vùng đầu cột: Qb,1 + Qsw,1', '[Q] (s1)', { param($k) "=$k{qb1}+$k{qs1}" }, 'kN', 'TCVN 5574:2018 – (93).'),
        @('qu2', 'Khả năng chịu cắt, vùng giữa cột: Qb,1 + Qsw,1', '[Q] (s2)', { param($k) "=$k{qb1}+$k{qs2}" }, 'kN', 'TCVN 5574:2018 – (93).'),
        @('rmax', 'Tỉ số lớn nhất: Q/Qb,max; Q/[Q] (s1); Q/[Q] (s2)', 'max Q/[Q]', { param($k) "=MAX(IF($k{qb88}>0,$k{Q}/$k{qb88},IF($k{Q}>0,999,0)),IF($k{qu1}>0,$k{Q}/$k{qu1},IF($k{Q}>0,999,0)),IF($k{qu2}>0,$k{Q}/$k{qu2},IF($k{Q}>0,999,0)))" }, '', 'Tỉ số ≤ 1: đạt (88) và (93) ở cả hai vùng bước đai. 999: khả năng bằng 0 (φn = 0 hoặc không có đai).'),
        @('sct', 'Bước đai cấu tạo khi Q > Qb,1: min(0,5h0; 300)', 's,ct', { param($k) "=IF($k{Q}>$k{qb1},MIN(0.5*$k{h0},300),""—"")" }, 'mm', 'TCVN 5574:2018 – 10.3.4.3: khi cần đai chịu cắt, bước đai ≤ 0,5h0 và ≤ 300 mm.'),
        @('kl', 'Kết luận (Q ≤ [Q]; bước đai 10.3.4.3)', 'Q ≤ [Q]', { param($k) "=IF(AND($k{rmax}<=1,OR(NOT(ISNUMBER($k{sct})),MAX(TD_s1$q,TD_s2$q)<=$k{sct})),""OK"",""Not OK"")" }, '', 'So sánh tự động; kỹ sư kiểm và quyết định.')
    )
    # hàng tiêu đề mục V và bảng
    DanDD ($ws.Range("A$($rIV):H$($rIV)")) ($ws.Range("A$($r0):H$($r0)")); $ws.Rows.Item($r0).RowHeight = $ws.Rows.Item($rIV).RowHeight
    $ws.Cells.Item($r0, 2).Value2 = 'V. KIỂM TRA CHỊU CẮT (TCVN 5574:2018, Điều 8.1.3)'
    DanDD ($ws.Range("A$($rHd):H$($rHd)")) ($ws.Range("A$($r0 + 1):H$($r0 + 1)")); $ws.Rows.Item($r0 + 1).RowHeight = $ws.Rows.Item($rHd).RowHeight
    $ws.Cells.Item($r0 + 1, 2).Value2 = 'Đại lượng'; $ws.Cells.Item($r0 + 1, 3).Value2 = 'Ký hiệu'
    $ws.Cells.Item($r0 + 1, 4).Value2 = 'Phương X (V3)'; $ws.Cells.Item($r0 + 1, 5).Value2 = 'Phương Y (V2)'; $ws.Cells.Item($r0 + 1, 6).Value2 = 'Đơn vị'
    for ($i = 0; $i -lt $ds.Count; $i++) { $hang[$ds[$i][0]] = $r0 + 2 + $i }
    for ($i = 0; $i -lt $ds.Count; $i++) {
        $d = $ds[$i]; $rr = $hang[$d[0]]
        DanDD ($ws.Range("A$($rDl):H$($rDl)")) ($ws.Range("A$($rr):H$($rr)")); $ws.Rows.Item($rr).RowHeight = $ws.Rows.Item($rDl).RowHeight
        $ws.Cells.Item($rr, 2).Value2 = $d[1]; $ws.Cells.Item($rr, 3).Value2 = $d[2]; $ws.Cells.Item($rr, 6).Value2 = $d[4]
        foreach ($k in 'D', 'E') {
            $f = & $d[3] $k
            $f = [regex]::Replace($f, '([DE])\{(\w+)\}', { param($m) $m.Groups[1].Value + $hang[$m.Groups[2].Value] })
            $ws.Range("$k$rr").Formula = $f
        }
        if ($d[5]) { GhiCmt4 $ws.Cells.Item($rr, 3) $d[5] }
    }
    $fmt = @{ Q = '0.0'; b = '0'; h = '0'; h0 = '0'; sg = '0.000'; phi = '0.000'; qb88 = '0.0'; asw = '0.0'; n = '0'; q1 = '0.0'; q2 = '0.0'; lim = '0.0'; smax = '0'; qb1 = '0.0'; qs1 = '0.0'; qs2 = '0.0'; qu1 = '0.0'; qu2 = '0.0'; rmax = '0.000'; sct = '0' }
    foreach ($k in $fmt.Keys) { $ws.Range("D$($hang[$k]):E$($hang[$k])").NumberFormat = $fmt[$k] }
    foreach ($k in 'ke', 'kl') { $ws.Range("D$($hang[$k]):E$($hang[$k])").HorizontalAlignment = -4108 }
    DanDD ($ws.Range("D$($rKL)")) ($ws.Range("D$($hang['kl']):E$($hang['kl'])")) -Giu
    KhongDat $ws.Range("D$($hang['kl']):E$($hang['kl'])")
    $ws.Range("D$($hang['rmax']):E$($hang['rmax'])").Font.Bold = $true
    DatTen "KQ_CatX$q" "=$sn!`$D`$$($hang['rmax'])"; DatTen "KQ_CatY$q" "=$sn!`$E`$$($hang['rmax'])"
    # hàng ghi chú: σt > Rbt (mượn SP 63), không kể đai
    $rg = $hang['kl'] + 1
    foreach ($j in 0, 1) {
        $m = $ws.Range("B$($rg + $j):G$($rg + $j)"); $m.Merge(); $m.WrapText = $true; $m.Font.Color = 255; $m.Font.Bold = $true; $m.HorizontalAlignment = -4131; $m.Font.Size = 9
        $ws.Rows.Item($rg + $j).RowHeight = 26
    }
    $sgD = "D$($hang['sg'])"
    $ws.Range("B$rg").Formula = "=IF($sgD>$Rbt,""⚠ σt = ""&TEXT($sgD,""0.000"")&"" MPa > Rbt = ""&TEXT($Rbt,""0.000"")&"" MPa: ngoài phạm vi TCVN 5574:2018 8.1.3.3.2; φn tạm lấy theo SP 63.13330.2018 (sửa đổi 2) 8.1.34: φn = 1 − σt/(2Rbt) ≥ 0."","""")"
    $kD = "D$($hang['ke'])"; $kE = "E$($hang['ke'])"
    $ws.Range("B$($rg + 1)").Formula = "=IF(ISNUMBER(SEARCH(""Không"",$kD&$kE)),""⚠ Có vùng không kể cốt đai vì không đạt (96) hoặc (98): Qsw,1 = 0, chỉ bê tông chịu cắt (như DCE). Xem hàng «Kể cốt đai?»."","""")"
    $ws.Rows.Item($rg).RowHeight = 26; $ws.Rows.Item($rg + 1).RowHeight = 26
    $o = $tenO[$sn]; $o.V = $r0; $o.Vcuoi = $rg + 1
    Write-Host "$sn mục V: hàng $r0..$($rg + 1)"
}

# ---------------- 7. biểu đồ mặt cắt: cốt đai ----------------
foreach ($tt in 'TT', 'TT_NL') {
    $t = $wb.Worksheets.Item($tt); $q = if ($tt -eq 'TT') { '' } else { '_Q' }
    [void]$t.Range('BE1:BL12').ClearContents()
    $t.Range('BE1').Value2 = 'X đai'; $t.Range('BF1').Value2 = 'Y đai'
    $hx = "(TD_Cx$q/2-TD_c$q-TD_dsw$q/2)"; $hy = "(TD_Cy$q/2-TD_c$q-TD_dsw$q/2)"
    $sx = @(-1, 1, 1, -1, -1); $sy = @(-1, -1, 1, 1, -1)
    for ($i = 0; $i -lt 5; $i++) { $t.Cells.Item(2 + $i, 57).Formula = "=$($sx[$i])*$hx"; $t.Cells.Item(2 + $i, 58).Formula = "=$($sy[$i])*$hy" }
    $t.Range('BE7').Value2 = 'hx | hy'; $t.Range('BE8').Formula = "=$hx"; $t.Range('BF8').Formula = "=$hy"
    $t.Range('BH1').Value2 = 'Nhánh // X: X'; $t.Range('BI1').Value2 = 'Y'; $t.Range('BK1').Value2 = 'Nhánh // Y: X'; $t.Range('BL1').Value2 = 'Y'
    for ($k = 1; $k -le 10; $k++) {
        $r = 1 + $k
        $t.Range("BH$r").Formula = "=IF($k<=TD_nswX$q-2,0,NA())"
        $t.Range("BI$r").Formula = "=IF($k<=TD_nswX$q-2,-P_aY$q+ROUND($k*(TD_nY$q-1)/(TD_nswX$q-1),0)*2*P_aY$q/(TD_nY$q-1),NA())"
        $t.Range("BK$r").Formula = "=IF($k<=TD_nswY$q-2,-P_aX$q+ROUND($k*(TD_nX$q-1)/(TD_nswY$q-1),0)*2*P_aX$q/(TD_nX$q-1),NA())"
        $t.Range("BL$r").Formula = "=IF($k<=TD_nswY$q-2,0,NA())"
    }
}
$xl.CalculateFull()
$MAU_DAI = 12611584   # RGB(0,112,192)
foreach ($sn in 'TinhCot', 'Report', 'TinhCot_NL') {
    $ws = $wb.Worksheets.Item($sn)
    foreach ($co in $ws.ChartObjects()) {
        $c = $co.Chart
        if ([string]$c.SeriesCollection(1).Formula -notmatch "^=SERIES\([^,]*,'?(TT|TT_NL)'?!\`$AU\`$2:") { continue }
        $tt = $Matches[1]
        for ($i = $c.SeriesCollection().Count; $i -ge 1; $i--) { if ([string]$c.SeriesCollection($i).Formula -match '\$B[EHK]\$') { $c.SeriesCollection($i).Delete() } }
        $n0 = $c.SeriesCollection().Count
        $s = $c.SeriesCollection().NewSeries()
        $s.Formula = "=SERIES(""Cốt đai"",$tt!`$BE`$2:`$BE`$6,$tt!`$BF`$2:`$BF`$6,$($n0 + 1))"
        $s.ChartType = 75; $s.Format.Line.ForeColor.RGB = $MAU_DAI; $s.Format.Line.Weight = 1.5
        foreach ($cap in @(@('BH', 'BI', -4168, 'BE'), @('BK', 'BL', 1, 'BF'))) {
            $s = $c.SeriesCollection().NewSeries()
            $s.Formula = "=SERIES(,$tt!`$$($cap[0])`$2:`$$($cap[0])`$11,$tt!`$$($cap[1])`$2:`$$($cap[1])`$11,$($c.SeriesCollection().Count))"
            $s.ChartType = -4169; $s.MarkerStyle = -4142
            $amt = "=$tt!`$$($cap[3])`$8"
            [void]$s.ErrorBar($cap[2], 1, -4114, $amt, $amt)
            $eb = $s.ErrorBars; $eb.EndStyle = 2; $eb.Format.Line.ForeColor.RGB = $MAU_DAI; $eb.Format.Line.Weight = 1.5
        }
        if ($c.HasLegend) {
            $ne = $c.Legend.LegendEntries().Count
            if ($ne -ge 5) { $c.Legend.LegendEntries(5).Delete(); $c.Legend.LegendEntries(4).Delete() }
            $c.Legend.Position = -4107   # đặt lại chú giải dưới: vùng vẽ tự co, không đè tên trục X
        }
        Write-Host "$sn mặt cắt: thêm cốt đai ($tt)"
    }
}

# ---------------- 8. KetQua, Report mục II, VBA ----------------
$wk = $wb.Worksheets.Item('KetQua')
$tieu = @('Qx = |V3| (kN)', 'Qy = |V2| (kN)', 'φn', 'Tỉ số cắt phương X', 'Tỉ số cắt phương Y', 'Cắt', 'Ghi chú cắt')
DanDD ($wk.Range('T7')) ($wk.Range('U7:AA7'))
for ($i = 0; $i -lt 7; $i++) { $wk.Cells.Item(7, 21 + $i).Value2 = $tieu[$i] }
$w = @(9, 9, 7, 9, 9, 8, 40); for ($i = 0; $i -lt 7; $i++) { $wk.Columns.Item(21 + $i).ColumnWidth = $w[$i] }
$wk.Range('U8:V1048576').NumberFormat = '0.0'; $wk.Range('W8:Y1048576').NumberFormat = '0.000'
$rg = $wk.Range('Z8:Z5000'); $rg.FormatConditions.Delete(); $fc = $rg.FormatConditions.Add(1, 3, '="Not OK"'); $fc.Font.Color = 255; $fc.Font.Bold = $true
$wk.Range('B6').Formula = '=NL_TienDo'
$wr = $wb.Worksheets.Item('Report')
$rKL = Hang $wr '^Số tổ hợp KIỂM LẠI'
$rTH = Hang $wr '^Tổ hợp nguy hiểm nhất'
ChenHang $wr $rKL $rKL 1
$wr.Cells.Item($rKL + 1, 2).Value2 = 'Chịu cắt (TCVN 5574:2018, Điều 8.1.3)'
$m = $wr.Range("B$($rKL + 1):G$($rKL + 1)"); $m.Merge(); $m.Font.Bold = $true; $m.Font.Italic = $true; $m.Interior.Pattern = -4142; $m.HorizontalAlignment = -4131
$rr = $rKL + 1
$KQ = { param($c) "KetQua!`$$($c)`$8:`$$($c)`$1048576" }
foreach ($ph in @(@('X', 'X (V3)'), @('Y', 'Y (V2)'))) {
    ChenHang $wr $rr $rKL 1; $rr++
    $col = $ph[0]
    DatO $wr $rr "Tỉ số chịu cắt lớn nhất, phương $($ph[1])" 'max Q/[Q]' "=IF(COUNT($(& $KQ $col))=0,""—"",MAX($(& $KQ $col)))" ''
    $wr.Cells.Item($rr, 4).NumberFormat = '0.000'
    GhiCmt4 $wr.Cells.Item($rr, 3) 'Tỉ số lớn nhất trong các tổ hợp: max(Q/Qb,max (88); Q/[Q] vùng đầu cột; Q/[Q] vùng giữa cột). Cách tính: TinhCot_NL mục V.'
    ChenHang $wr $rr $rTH 1; $rr++
    $mt = "MATCH(D$($rr - 1),$(& $KQ $col),0)"
    DatO $wr $rr 'Tổ hợp đó: tầng | cột | vị trí | tổ hợp' '' "=IFERROR(INDEX($(& $KQ 'C'),$mt)&"" | ""&INDEX($(& $KQ 'D'),$mt)&"" | ""&INDEX($(& $KQ 'E'),$mt)&"" | ""&INDEX($(& $KQ 'F'),$mt),""—"")" ''
}
ChenHang $wr $rr $rKL 2 1
DatO $wr ($rr + 1) 'Số tổ hợp chịu cắt Not OK' '' "=COUNTIF($(& $KQ 'Z'),""Not OK"")" 'tổ hợp'
DatO $wr ($rr + 2) 'Số tổ hợp có σt > Rbt (φn theo SP 63)' '' "=COUNTIF($(& $KQ 'AA'),""*SP 63*"")" 'tổ hợp'
GhiCmt4 $wr.Cells.Item($rr + 2, 2) 'σt > Rbt: ngoài phạm vi TCVN 5574:2018 8.1.3.3.2, φn tạm lấy theo SP 63.13330.2018 (sửa đổi 2) 8.1.34 (chốt 07/12/2026). Xem cột Ghi chú cắt ở KetQua.'
$rKLc = Hang $wr '^Kết luận chung'
ChenHang $wr $rKLc $rKLc 1
DatO $wr ($rKLc + 1) 'Kết luận chịu cắt' 'Q ≤ [Q]' "=IF(COUNT($(& $KQ 'A'))=0,""CHƯA TÍNH"",IF(COUNT($(& $KQ 'X'))=0,""CHƯA TÍNH CẮT"",IF(COUNTIF($(& $KQ 'Z'),""Not OK"")>0,""Not OK"",""OK"")))" ''
DanDD ($wr.Range("D$rKLc")) ($wr.Range("D$($rKLc + 1)")) -Giu
if (-not ($wr.Range("B$($rKLc + 2):G$($rKLc + 2)").Cells | ? { $_.Formula -ne '' })) { $wr.Range("B$($rKLc + 2):G$($rKLc + 2)").Borders.LineStyle = -4142 }
Write-Host 'Bước 4: KetQua U:AA, Report mục II'
# VBA
$vp = $wb.VBProject
$cmod = $vp.VBComponents.Item('C01_NhieuToHop').CodeModule
$n = $cmod.CountOfLines; $txt = [string]$cmod.Lines(1, $n)
if ($txt -notmatch 'Sub TinhCatNL\(') { $cmod.AddFromString((MaHoaVBA (Get-Content "$here\cat_nl.vba" -Encoding UTF8 -Raw))) }
$n = $cmod.CountOfLines; $dong = $cmod.Lines(1, $n) -split "`r`n"
if (-not ($dong -match '^\s+TinhCatNL$')) {
    $k = -1; for ($i = 0; $i -lt $dong.Count; $i++) { if ($dong[$i].Trim() -eq 'wsN.Range("B6").Value2 = s') { $k = $i } }
    if ($k -lt 0) { throw 'không thấy chỗ gắn TinhCatNL trong ChayNL' }
    $cmod.InsertLines($k + 2, "    ' Rev05: kiem tra chiu cat moi to hop (KetQua U:AA), doi chieu TinhCot_NL`r`n    TinhCatNL")
}
Write-Host 'Bước 4: VBA TinhCatNL'

# ---------------- 9. bố trí lại hình, khổ in ----------------
foreach ($sn in 'TinhCot', 'TinhCot_NL', 'Report') {
    $ws = $wb.Worksheets.Item($sn)
    $rN2 = Hang $ws '^Nhóm 2 '; $rN5 = Hang $ws '^Nhóm 5 '
    $mc = $null; foreach ($co in $ws.ChartObjects()) { if ([string]$co.Chart.SeriesCollection(1).Formula -match '!\$AU\$2:') { $mc = $co } }
    [double]$x0 = [double]$ws.Columns.Item('F').Left + 2; [double]$w0 = [double]$ws.Columns.Item('H').Left - $x0 - 2
    [double]$y0 = [double]$ws.Rows.Item($rN2 + 1).Top + 2; [double]$h0 = [double]$ws.Rows.Item($rN5).Top - $y0 - 6
    [double]$s = [Math]::Min($w0, $h0)
    [double]$xx = $x0 + ($w0 - $s) / 2; $mc.Left = $xx; $mc.Top = $y0; $mc.Width = $s; $mc.Height = $s
    # chú giải có thêm «Cốt đai» nên rộng ra, đè tên trục X: thu khung vẽ vuông lại 7 pt, đặt chú giải sát mép dưới
    $c = $mc.Chart; $pa = $c.PlotArea; [double]$q = [Math]::Min([double]$pa.InsideWidth, [double]$pa.InsideHeight) - 7
    $pa.InsideWidth = $q; $pa.InsideHeight = $q
    if ($c.HasLegend) { $c.Legend.Top = [double]$c.ChartArea.Height - [double]$c.Legend.Height - 1 }
    VeHinhNhom1 $ws $(if ($sn -eq 'TinhCot') { 'TT' } else { 'TT_NL' })
    $last = Cuoi $ws
    foreach ($co in $ws.ChartObjects()) { $rb = $co.BottomRightCell.Row; if ($rb -gt $last) { $last = $rb } }
    $ws.ResetAllPageBreaks()
    $ws.PageSetup.PrintArea = "`$B`$1:`$G`$$last"
    if ($sn -eq 'Report') {
        [void]$ws.HPageBreaks.Add($ws.Cells.Item((Hang $ws '^II\. '), 1))
        [void]$ws.HPageBreaks.Add($ws.Cells.Item((Hang $ws '^III\. '), 1))
    } else {
        [void]$ws.HPageBreaks.Add($ws.Cells.Item((Hang $ws '^II\. '), 1))
        [void]$ws.HPageBreaks.Add($ws.Cells.Item((Hang $ws '^IV\. '), 1))
        [void]$ws.HPageBreaks.Add($ws.Cells.Item((Hang $ws '^V\. '), 1))
    }
    Write-Host "$sn in: B1:G$last"
}
$xl.CalculateFull()
# TinhCot_NL: hình trạng thái giới hạn vẽ lại theo chỗ mới
[void]$xl.Run('VeTTGHNL', $true)
$wb.Save()
