param([string]$In, [string]$Out, [int]$Buoc = 0)
# Dựng CC1-TKB-CAL-S-Column-Rev05 từ Rev04 (vá thẳng, giữ định dạng anh đã chỉnh). Đường dẫn đầy đủ.
#   powershell -ExecutionPolicy Bypass -File tools\c01\dung_rev05.ps1 -In <...\Column-Rev04.xlsm> -Out <...\Column-Rev05.xlsm>
# Bước 1 (TinhCot, TinhCot_NL, Report):
#   - mục có hai giá trị (D | E) tách thành 2 hàng: giá trị E sang D hàng dưới, ô tên (B) merge 2 hàng;
#   - Nhóm 1 tách: 1a bê tông, 1b cốt thép;
#   - cột G (điều khoản, ghi chú) thành comment của ô ký hiệu cột C; đơn vị F sang E (trừ bảng mục III);
#   - độ rộng cột cho khổ A4.
# Bước 2: biểu đồ mặt cắt lên cạnh Nhóm 2 (F:G), trục chia nấc chẵn + mốc mép tiết diện (them_truc_matcat.ps1),
#   co các biểu đồ khác theo bề rộng B:G, khổ in A4.
# Bước 3 (góp ý 07/12): logo vào cột B, in từ cột B; "Nhóm 1 – Vật liệu" với a) Bê tông, b) Cốt thép; bỏ "(bảng)",
#   "(tham khảo)", "(chiều dài cấu kiện)"; comment εb2 / εs,u tách đúng điều khoản, cặp hàng có comment cả hai ô;
#   Report: bỏ dòng "Tính lúc", "II. TỔNG HỢP KẾT QUẢ", chú thích mục III và ghi chú cuối vào comment tiêu đề mục III,
#   8 biểu đồ lưới 2 cột × 4 hàng trên một trang, tiêu đề "β = …°";
#   cạnh Nhóm 1 (F:G): hình quy ước trục, dấu theo ETABS và sơ đồ chiều dài tính toán (số lấy ở TT/TT_NL AT40:AT46);
#   Report: không có hình trạng thái giới hạn (bỏ theo góp ý 07/12);
#   TinhCot_NL cạnh mục IV: hình trạng thái giới hạn của tổ hợp đang xét, số liệu từ TT_NL; vẽ lại khi đổi tổ hợp
#   (Worksheet_Calculate) và cuối ChayNL (lúc đó là tổ hợp nguy hiểm nhất).
# Bước 4 (góp ý 07/12, buoc4_cotdai_cat.ps1): khai báo, vẽ cốt đai; c tới mép ngoài cốt đai; Nhóm 5 – Kiểm tra cấu tạo,
#   cảnh báo cạnh dài > 4 lần cạnh ngắn; V2, V3; mục V. KIỂM TRA CHỊU CẮT; nhiều tổ hợp: VBA TinhCatNL (cat_nl.vba), KetQua U:AA.
# Bước 5 (góp ý 08/12, buoc5_rev06.ps1): ra Rev06 — xem dung_rev06.ps1.
# Cần bật "Trust access to the VBA project object model".
$ErrorActionPreference = 'Stop'
$here = Split-Path -Parent $MyInvocation.MyCommand.Path
if ($Buoc -eq 0) {
    Copy-Item $In $Out -Force
    foreach ($b in 1, 2) {
        & powershell -NoProfile -ExecutionPolicy Bypass -File $MyInvocation.MyCommand.Path -In $In -Out $Out -Buoc $b
        if ($LASTEXITCODE) { throw "Bước $b lỗi" }
    }
    & powershell -NoProfile -ExecutionPolicy Bypass -File "$here\them_truc_matcat.ps1" -File $Out
    if ($LASTEXITCODE) { throw 'them_truc_matcat lỗi' }
    & powershell -NoProfile -ExecutionPolicy Bypass -File $MyInvocation.MyCommand.Path -In $In -Out $Out -Buoc 3
    if ($LASTEXITCODE) { throw 'Bước 3 lỗi' }
    & powershell -NoProfile -ExecutionPolicy Bypass -File $MyInvocation.MyCommand.Path -In $In -Out $Out -Buoc 4
    if ($LASTEXITCODE) { throw 'Bước 4 lỗi' }
    exit 0
}

function Txt($c) { [string]$c.Text }
function TimHang($ws, [int]$col, [string]$re, [int]$tu, [int]$den) {
    for ($r = $tu; $r -le $den; $r++) { if ((Txt $ws.Cells.Item($r, $col)) -match $re) { return $r } }
    return 0
}
function XoaCB { try { $script:xl.CutCopyMode = 0 } catch { try { $script:xl.CutCopyMode = $false } catch {} } }
function Cuoi($ws) { $ws.UsedRange.Row + $ws.UsedRange.Rows.Count - 1 }
# chuỗi VBA có dấu -> ("abc" & ChrW(n) & ...), như ma_hoa trong vba_b5.py; dòng chú thích phải là ASCII
function MaHoaVBA([string]$code) {
    $ra = foreach ($ln in (($code -replace "`r`n", "`n") -split "`n")) {
        if ($ln.TrimStart().StartsWith("'")) { $ln; continue }
        [regex]::Replace($ln, '"((?:[^"]|"")*)"', {
            param($m) $s = $m.Groups[1].Value
            if ($s -notmatch '[^\x00-\x7F]') { return $m.Value }
            $p = @(); $buf = ''
            foreach ($ch in $s.ToCharArray()) {
                if ([int]$ch -lt 128) { $buf += $ch } else { if ($buf) { $p += '"' + $buf + '"'; $buf = '' }; $p += "ChrW($([int]$ch))" }
            }
            if ($buf) { $p += '"' + $buf + '"' }
            '(' + ($p -join ' & ') + ')'
        })
    }
    $kq = $ra -join "`r`n"
    if ($kq -match '[^\x00-\x7F]') { throw 'VBA còn ký tự ngoài ASCII' }
    $kq
}
# ---- hình vẽ (Shapes) ----
$MAU = 4210752          # RGB(64,64,64)
function HopChu($ws, [double]$x, [double]$y, [double]$w, [double]$h, [string]$t, [double]$cs = 7, [bool]$dam = $false, [string]$lk = '', [int]$canh = 1) {
    $s = $ws.Shapes.AddTextbox(1, $x, $y, $w, $h)
    $s.Fill.Visible = 0; $s.Line.Visible = 0
    $tf = $s.TextFrame2; $tf.MarginLeft = 1; $tf.MarginRight = 1; $tf.MarginTop = 0; $tf.MarginBottom = 0; $tf.WordWrap = -1; $tf.AutoSize = 0
    if ($lk) { $s.DrawingObject.Formula = $lk } else { $tf.TextRange.Text = $t }
    $f = $tf.TextRange.Font; $f.Size = $cs; $f.Bold = $(if ($dam) { -1 } else { 0 }); $f.Name = 'Arial'; $f.Fill.ForeColor.RGB = 2500134
    $tf.TextRange.ParagraphFormat.Alignment = $canh
    $s
}
function Duong($ws, [double]$x1, [double]$y1, [double]$x2, [double]$y2, [int]$dau = 0, [int]$cuoi = 0, [int]$net = 1, [double]$wt = 0.75) {
    $s = $ws.Shapes.AddLine($x1, $y1, $x2, $y2); $l = $s.Line
    $l.Weight = $wt; $l.ForeColor.RGB = $script:MAU; $l.DashStyle = $net
    if ($dau) { $l.BeginArrowheadStyle = $dau; $l.BeginArrowheadLength = 1; $l.BeginArrowheadWidth = 1 }
    if ($cuoi) { $l.EndArrowheadStyle = $cuoi; $l.EndArrowheadLength = 1; $l.EndArrowheadWidth = 1 }
    $s
}
function HinhCN($ws, [int]$loai, [double]$x, [double]$y, [double]$w, [double]$h, [int]$nen) {
    $s = $ws.Shapes.AddShape($loai, $x, $y, $w, $h)
    if ($nen -lt 0) { $s.Fill.Visible = 0 } else { $s.Fill.ForeColor.RGB = $nen }
    $s.Line.ForeColor.RGB = $script:MAU; $s.Line.Weight = 0.75
    $s
}
function XoaHinh($ws, [string[]]$ten) { foreach ($s in @($ws.Shapes)) { if ($ten -contains [string]$s.Name) { $s.Delete() } } }
function NhomHinh($ws, $ds, [string]$ten) {
    $g = $ws.Shapes.Range([object[]]$ds.ToArray()).Group(); $g.Name = $ten; $g.Placement = 2
}
# Cạnh nhóm Vật liệu (F:G; Rev05: Nhóm 1, Rev06: Nhóm 3): hình quy ước trục, dấu theo ETABS và sơ đồ chiều dài tính toán. Số trên hình là ô chữ ở TT / TT_NL
# (AT40:AT46), hình tự đổi theo tiết diện, chiều cao tầng, ψ.
function VeHinhNhom1($ws, [string]$tt) {
    XoaHinh $ws @('HINH_QUYUOC', 'HINH_L0')
    $last = Cuoi $ws
    $ra = TimHang $ws 2 '^Nhóm \d [–-] Vật liệu' 1 $last; $rb = TimHang $ws 2 '^Nhóm \d [–-] Tiết diện' $ra $last
    if (-not ($ra -and $rb)) { throw "$($ws.Name): không thấy nhóm Vật liệu / Tiết diện" }
    [double]$by = [double]$ws.Rows.Item($ra).Top + 2; [double]$hh = [double]$ws.Rows.Item($rb).Top - $by - 4
    [double]$x0 = [double]$ws.Columns.Item('F').Left + 2; [double]$W = [double]$ws.Columns.Item('H').Left - 2 - $x0
    [double]$bw = ($W - 6) / 2
    $lk = { param($r) "='$tt'!`$AT`$$r" }
    # --- hình 1: quy ước trục (hệ phải: trục 1 hướng về người xem, 2 lên, 3 sang trái) ---
    $ds = New-Object System.Collections.ArrayList
    $bx = $x0
    [void]$ds.Add((HopChu $ws $bx $by $bw 12 'Quy ước trục, dấu (ETABS)' 8 $true '' 2).Name)
    [double]$rw = 40; [double]$rh = 64; [double]$cx = $bx + $bw / 2 - 4; [double]$cy = $by + 62
    [void]$ds.Add((HinhCN $ws 1 ($cx - $rw / 2) ($cy - $rh / 2) $rw $rh 15921906).Name)
    [void]$ds.Add((Duong $ws $cx ($cy + $rh / 2 + 4) $cx ($cy - $rh / 2 - 14) 0 2 8).Name)
    [void]$ds.Add((HopChu $ws ($cx + 3) ($cy - $rh / 2 - 18) 34 10 '2 (M2)').Name)
    [void]$ds.Add((Duong $ws ($cx + $rw / 2 + 4) $cy ($cx - $rw / 2 - 16) $cy 0 2 8).Name)
    [void]$ds.Add((HopChu $ws ($cx - $rw / 2 - 22) ($cy - 11) 34 10 '3 (M3)').Name)
    [void]$ds.Add((HinhCN $ws 9 ($cx - 3) ($cy - 3) 6 6 16777215).Name)
    [void]$ds.Add((HinhCN $ws 9 ($cx - 1) ($cy - 1) 2 2 $MAU).Name)
    [void]$ds.Add((HopChu $ws ($cx + 3) ($cy + 1) 10 10 '1').Name)
    [double]$yd = $cy + $rh / 2 + 9
    [void]$ds.Add((Duong $ws ($cx - $rw / 2) $yd ($cx + $rw / 2) $yd 2 2).Name)
    [void]$ds.Add((HopChu $ws $bx ($yd + 2) $bw 10 '' 7 $false (& $lk 40) 2).Name)
    [double]$xd = $cx + $rw / 2 + 8
    [void]$ds.Add((Duong $ws $xd ($cy - $rh / 2) $xd ($cy + $rh / 2) 2 2).Name)
    $s = HopChu $ws ($xd + 7 - 40) ($cy - 5) 80 10 '' 7 $false (& $lk 41) 2; $s.Rotation = 270; [void]$ds.Add($s.Name)
    [double]$yn = $yd + 16
    $gc = "1: trục cột, hướng lên (về phía người xem)`nP < 0: nén, P > 0: kéo`nM2 quay quanh trục 2: uốn theo cạnh Cx`nM3 quay quanh trục 3: uốn theo cạnh Cy`nTính với |M2|, |M3| (tiết diện đối xứng)"
    [void]$ds.Add((HopChu $ws $bx $yn $bw ($by + $hh - $yn) $gc).Name)
    NhomHinh $ws $ds 'HINH_QUYUOC'
    # --- hình 2: sơ đồ chiều dài tính toán ---
    $ds = New-Object System.Collections.ArrayList
    $bx = $x0 + $bw + 6
    [void]$ds.Add((HopChu $ws $bx $by $bw 12 'Chiều dài tính toán' 8 $true '' 2).Name)
    [double]$yt = $by + $hh - 42
    for ($i = 0; $i -lt 4; $i++) { [void]$ds.Add((HopChu $ws $bx ($yt + 10 * $i) $bw 10 '' 7 $false (& $lk (43 + $i)) 2).Name) }
    [double]$sx = $bx + 10; [double]$sw = $bw - 20; [double]$s1 = $by + 16; [double]$s2 = $yt - 14
    [void]$ds.Add((HinhCN $ws 1 $sx $s1 $sw 8 14277081).Name)
    [void]$ds.Add((HinhCN $ws 1 $sx $s2 $sw 8 14277081).Name)
    [double]$ccx = $bx + $bw / 2 + 8; [double]$c1 = $s1 + 8; [double]$c2 = $s2
    [void]$ds.Add((HinhCN $ws 1 ($ccx - 8) $c1 16 ($c2 - $c1) 15921906).Name)
    $ff = $ws.Shapes.BuildFreeform(0, $ccx, $c1)
    [double]$d3 = ($c2 - $c1) / 3
    $ff.AddNodes(1, 1, ($ccx + 22), ($c1 + $d3), ($ccx + 22), ($c1 + 2 * $d3), $ccx, $c2)
    $s = $ff.ConvertToShape(); $s.Fill.Visible = 0; $s.Line.ForeColor.RGB = 192; $s.Line.DashStyle = 4; $s.Line.Weight = 1
    [void]$ds.Add($s.Name)
    [double]$xd = $ccx - 8 - 14; [double]$ym = ($s1 + 4 + $s2 + 4) / 2
    [void]$ds.Add((Duong $ws $xd ($s1 + 4) $xd ($s2 + 4) 2 2).Name)
    $s = HopChu $ws ($xd - 6 - 40) ($ym - 5) 80 10 '' 7 $false (& $lk 42) 2; $s.Rotation = 270; [void]$ds.Add($s.Name)
    NhomHinh $ws $ds 'HINH_L0'
}
# hàng đầu/cuối của bảng mục III (Phương X | Phương Y), không tách, giữ đơn vị ở F
function BangIII($ws) {
    $r3 = TimHang $ws 2 '^III\. ' 1 (Cuoi $ws); $r4 = TimHang $ws 2 '^IV\. ' 1 (Cuoi $ws)
    if ($r3 -and $r4 -and (Txt $ws.Cells.Item($r3 + 1, 2)) -eq 'Đại lượng') { return @($r3, $r4) }
    return @(0, 0)
}

$xl = New-Object -ComObject Excel.Application
$xl.Visible = $false; $xl.DisplayAlerts = $false; $xl.AutomationSecurity = 1; $xl.EnableEvents = $false
try {
    $wb = $xl.Workbooks.Open($Out)
    $xl.Calculation = -4135
    if ($Buoc -eq 1) {
        foreach ($sn in 'TinhCot', 'TinhCot_NL', 'Report') {
            $ws = $wb.Worksheets.Item($sn)
            $rI = TimHang $ws 2 '^I\. ' 1 40
            $last = Cuoi $ws
            $b3 = BangIII $ws
            # ---- số thừa: TinhCot [FS] có 100 ở E (không ô nào dùng) ----
            $rFS = TimHang $ws 3 '^\[FS\]$' $rI $last
            if ($rFS -and -not $ws.Cells.Item($rFS, 5).HasFormula -and (Txt $ws.Cells.Item($rFS, 5)) -ne '') {
                [void]$ws.Cells.Item($rFS, 5).ClearContents(); Write-Host "$sn E$($rFS): xóa số thừa"
            }
            # ---- 1. tách mục hai giá trị ----
            $cap = @()
            for ($r = $rI + 1; $r -le $last; $r++) {
                if ($b3[0] -and $r -gt $b3[0] -and $r -lt $b3[1]) { continue }
                $e = $ws.Cells.Item($r, 5); $d = $ws.Cells.Item($r, 4)
                if ($e.MergeCells -or $d.MergeCells) { continue }
                if (((Txt $e) -eq '' -and -not $e.HasFormula) -or ((Txt $d) -eq '' -and -not $d.HasFormula)) { continue }
                if ((Txt $ws.Cells.Item($r, 3)) -match ' \| ' -or (Txt $ws.Cells.Item($r, 2)) -match ' \| ') { $cap += $r }
            }
            [array]::Reverse($cap)
            foreach ($r in $cap) {
                $B = Txt $ws.Cells.Item($r, 2); $C = Txt $ws.Cells.Item($r, 3); $F = Txt $ws.Cells.Item($r, 6)
                [void]$ws.Rows.Item($r + 1).Insert(-4121, 0)
                if ($C -match ' \| ') { $s = $C -split ' \| '; $ws.Cells.Item($r, 3).Value2 = $s[0]; $ws.Cells.Item($r + 1, 3).Value2 = $s[1] }
                else { [void]$ws.Cells.Item($r, 3).Copy($ws.Cells.Item($r + 1, 3)) }
                [void]$ws.Cells.Item($r, 5).Cut($ws.Cells.Item($r + 1, 4))
                [void]$ws.Cells.Item($r, 4).Copy(); [void]$ws.Cells.Item($r + 1, 4).PasteSpecial(-4122)   # định dạng như hàng trên
                [void]$ws.Cells.Item($r, 5).Copy(); [void]$ws.Cells.Item($r + 1, 5).PasteSpecial(-4122)
                XoaCB
                if ($F -match ' \| ') { $u = $F -split ' \| '; $ws.Cells.Item($r, 6).Value2 = $u[0]; $ws.Cells.Item($r + 1, 6).Value2 = $u[1] }
                elseif ($F -ne '') { $ws.Cells.Item($r + 1, 6).Value2 = $F }
                if ($C -eq 'εb2 | εs,u') {
                    $ws.Cells.Item($r, 2).Value2 = 'Biến dạng giới hạn của bê tông'
                    $ws.Cells.Item($r + 1, 2).Value2 = 'Biến dạng giới hạn của cốt thép'
                } elseif ($C -eq '' -and $B -match '^(.+) \| (.+)$') {
                    # "Số tổ hợp Not OK | KIỂM LẠI" -> "Số tổ hợp Not OK", "Số tổ hợp KIỂM LẠI" (thay k chữ cuối)
                    $trai = $Matches[1]; $phai = $Matches[2]
                    $wt = $trai -split ' '; $k = ($phai -split ' ').Count
                    $ws.Cells.Item($r, 2).Value2 = $trai
                    $ws.Cells.Item($r + 1, 2).Value2 = (($wt[0..($wt.Count - $k - 1)] -join ' ') + ' ' + $phai)
                } else {
                    $m = $ws.Range($ws.Cells.Item($r, 2), $ws.Cells.Item($r + 1, 2))
                    $m.Merge(); $m.VerticalAlignment = -4108; $m.WrapText = $true
                }
                Write-Host "$sn hàng $($r): tách '$C$(if ($C -eq '') { $B })'"
            }
            # ---- 2. Nhóm 1: 1a bê tông, 1b cốt thép ----
            $last = Cuoi $ws
            $rN1 = TimHang $ws 2 '^Nhóm 1 ' $rI $last
            $rMac = TimHang $ws 2 '^Mác thép' $rN1 $last
            $rEb0 = TimHang $ws 3 '^εb0$' $rN1 $last
            $rEb2 = TimHang $ws 3 '^εb2$' $rN1 $last
            if ($rN1 -and $rMac -and $rEb0 -and $rEb2 -eq $rEb0 + 2 -and $rMac -lt $rEb0) {
                [void]$ws.Range("$($rEb0):$($rEb2)").Cut(); [void]$ws.Rows.Item($rMac).Insert(-4121)
                $rMac += 3
                [void]$ws.Rows.Item($rN1).Copy(); [void]$ws.Rows.Item($rMac).Insert(-4121); XoaCB
                $ws.Cells.Item($rN1, 2).Value2 = 'Nhóm 1a – Vật liệu: bê tông'
                $ws.Cells.Item($rMac, 2).Value2 = 'Nhóm 1b – Vật liệu: cốt thép'
                Write-Host "$sn Nhóm 1 tách tại hàng $rMac"
            } else { Write-Host "$sn KHÔNG tách được Nhóm 1 ($rN1 $rMac $rEb0 $rEb2)" }
            # ---- 3. cột G -> comment ô C; đơn vị F -> E ----
            $last = Cuoi $ws
            $b3 = BangIII $ws
            for ($r = $rI + 1; $r -le $last; $r++) {
                $g = $ws.Cells.Item($r, 7)
                if (-not $g.MergeCells) {
                    $t = Txt $g
                    if ($t -ne '') {
                        $c = $ws.Cells.Item($r, 3)
                        if ((Txt $ws.Cells.Item($r, 2)) -ne 'Đại lượng') {
                            $cu = $c.Comment
                            if ($cu) { $t = $cu.Text() + "`n" + $t; $cu.Delete() }
                            $cm = $c.AddComment($t)
                            $cm.Shape.TextFrame.Characters().Font.Size = 9
                            $cm.Shape.Width = 280
                            $cm.Shape.Height = [double](16 * [Math]::Ceiling($t.Length / 52.0) + 6)
                        }
                        [void]$g.ClearContents()
                    }
                }
                $inIII = $b3[0] -and $r -gt $b3[0] -and $r -lt $b3[1]
                $e = $ws.Cells.Item($r, 5); $f = $ws.Cells.Item($r, 6)
                if (-not $inIII -and -not $e.MergeCells -and -not $f.MergeCells -and (Txt $e) -eq '' -and -not $e.HasFormula -and (Txt $f) -ne '') {
                    $fmt = $ws.Cells.Item($r, 4)
                    $e.Value2 = (Txt $f); [void]$f.ClearContents()
                    $e.HorizontalAlignment = $f.HorizontalAlignment
                }
            }
            # ---- 4. viền, độ rộng cột ----
            for ($r = $rI; $r -le $last; $r++) {
                $inIII = $b3[0] -and $r -gt $b3[0] -and $r -lt $b3[1]
                foreach ($k in 6, 7) {
                    $x = $ws.Cells.Item($r, $k)
                    if ($x.MergeCells) { continue }
                    if ($k -eq 6 -and $inIII) { continue }
                    if ((Txt $x) -eq '' -and -not $x.HasFormula) {
                        foreach ($bi in 7, 8, 9, 10, 11, 12) { $x.Borders.Item($bi).LineStyle = -4142 }
                        $x.Interior.Pattern = -4142
                    }
                }
                # hàng của bảng (B có viền dưới): kẻ đủ khung C..cột cuối (E; bảng mục III tới F)
                $cot = if ($inIII) { 6 } else { 5 }
                if ($ws.Cells.Item($r, 2).Borders.Item(9).LineStyle -ne -4142) {
                    for ($k = 3; $k -le $cot; $k++) {
                        $y = $ws.Cells.Item($r, $k)
                        if ($y.MergeCells) { continue }
                        foreach ($bi in 7, 8, 9, 10) { $y.Borders.Item($bi).LineStyle = 1; $y.Borders.Item($bi).Weight = 2 }
                    }
                }
            }
            # hàng merge tới G: bỏ viền phải lẻ; giá trị merge D:G canh trái
            for ($r = $rI; $r -le $last; $r++) {
                foreach ($k in 2, 4) {
                    $x = $ws.Cells.Item($r, $k)
                    if ($x.MergeCells -and $x.MergeArea.Cells.Item(1, 1).Address() -eq $x.Address() -and ($x.Column + $x.MergeArea.Columns.Count - 1) -eq 7) {
                        $x.MergeArea.Borders.Item(10).LineStyle = -4142
                        if ($k -eq 4) { $x.MergeArea.HorizontalAlignment = -4131 }
                    }
                }
            }
            $w = @{ B = 40; C = 12; D = 12; E = 10; F = 8; G = 34 }
            foreach ($k in $w.Keys) { $ws.Columns.Item($k).ColumnWidth = [double]$w[$k] }
            [void]$ws.Range("B$($rI):B$last").Rows.AutoFit()
        }
        $xl.Calculation = -4105
        $xl.CalculateFull()
        $wb.Save()
    }
    if ($Buoc -eq 2) {
        foreach ($sn in 'TinhCot', 'TinhCot_NL', 'Report') {
            $ws = $wb.Worksheets.Item($sn)
            $last = Cuoi $ws
            $rI = TimHang $ws 2 '^I\. ' 1 40
            $rN2 = TimHang $ws 2 '^Nhóm 2 ' $rI $last
            $rII = TimHang $ws 2 '^II\. ' $rI $last
            $L = [double]$ws.Columns.Item('B').Left; $R = [double]$ws.Columns.Item('H').Left; $W = $R - $L
            # ---- biểu đồ mặt cắt: F:G cạnh Nhóm 2 ----
            $mc = $null
            foreach ($co in $ws.ChartObjects()) {
                if ($co.Chart.SeriesCollection().Count -ge 1 -and [string]$co.Chart.SeriesCollection(1).Formula -match '!\$AU\$2:') { $mc = $co }
            }
            $cuTop = [double]$mc.Top
            $x0 = [double]$ws.Columns.Item('F').Left + 2; $w0 = $R - $x0 - 2
            $y0 = [double]$ws.Rows.Item($rN2 + 1).Top + 2; $h0 = [double]$ws.Rows.Item($rII).Top - $y0 - 6
            $s = [Math]::Min($w0, $h0)
            $mc.Placement = 2
            [double]$xx = $x0 + ($w0 - $s) / 2; [double]$s2 = $s; $mc.Left = $xx; $mc.Top = $y0; $mc.Width = $s2; $mc.Height = $s2
            Write-Host "$sn mặt cắt: hàng $($rN2 + 1), cỡ $([int]$s)"
            # chỗ cũ
            if ($sn -ne 'Report') {
                $rc = TimHang $ws 2 '^Mặt cắt và bố trí thép' $rII $last
                if ($rc) {
                    $rn = TimHang $ws 2 '.' ($rc + 1) $last
                    $den = if ($rn) { $rn - 1 } else { $last }
                    # không xóa hàng có biểu đồ khác
                    [void]$ws.Range("$($rc):$($den)").EntireRow.Delete()
                    Write-Host "$sn xóa hàng $rc..$den (chỗ mặt cắt cũ)"
                }
            }
            # ---- biểu đồ BĐTT ----
            if ($sn -eq 'Report') {
                $ten = @('BD_NH', 'BD_0', 'BD_15', 'BD_30', 'BD_45', 'BD_60', 'BD_75', 'BD_90')
                $rIII = TimHang $ws 2 '^III\. ' 1 $last
                $top0 = [double]$ws.Rows.Item($rIII + 2).Top + 4
                [double]$cw = ($W - 6) / 2
                for ($i = 0; $i -lt $ten.Count; $i++) {
                    $co = $ws.ChartObjects($ten[$i]); $co.Placement = 2
                    [double]$cw2 = $cw; $co.Width = $cw2; $co.Height = $cw2
                    [double]$xx = $L + ($i % 2) * ($cw + 6); [double]$yy = $top0 + [Math]::Floor($i / 2) * ($cw + 8); $co.Left = $xx; $co.Top = $yy
                }
                $day = $top0 + 4 * ($cw + 8)
                $rf = TimHang $ws 2 '^Cách tính như sheet TinhCot' $rIII $last
                $rd = $rIII + 2; while ([double]$ws.Rows.Item($rd).Top -lt $day) { $rd++ }
                if ($rf -gt $rd) { [void]$ws.Range("$($rd):$($rf - 1)").EntireRow.Delete(); Write-Host "Report xóa hàng $rd..$($rf - 1)" }
            } else {
                foreach ($co in $ws.ChartObjects()) {
                    if ($co.Name -eq $mc.Name) { continue }
                    $tl = [double]$co.Height / [double]$co.Width
                    [double]$hh = $W * $tl; $co.Placement = 2; $co.Left = $L; $co.Width = $W; $co.Height = $hh
                }
            }
            # ---- ghi chú merge nhiều dòng: đặt chiều cao ----
            $last = Cuoi $ws
            for ($r = $rI; $r -le $last; $r++) {
                $x = $ws.Cells.Item($r, 2)
                if ($x.MergeCells -and $x.MergeArea.Columns.Count -ge 6 -and -not $x.HasFormula) {
                    $n = [Math]::Ceiling((Txt $x).Length / 150.0)
                    if ($n -ge 2 -and [double]$x.Font.Size -le 9) { $x.MergeArea.WrapText = $true; [double]$hh = 12 * $n + 3; $ws.Rows.Item($r).RowHeight = $hh }
                }
            }
            # ---- khổ in A4 ----
            foreach ($co in $ws.ChartObjects()) { $rb = $co.BottomRightCell.Row; if ($rb -gt $last) { $last = $rb } }
            $ps = $ws.PageSetup
            $ws.ResetAllPageBreaks()
            $ps.PrintArea = "`$A`$1:`$G`$$last"
            $ps.PaperSize = 9; $ps.Orientation = 1; $ps.Zoom = $false; $ps.FitToPagesWide = 1; $ps.FitToPagesTall = $false
            $ps.LeftMargin = $xl.InchesToPoints(0.5); $ps.RightMargin = $xl.InchesToPoints(0.4)
            $ps.TopMargin = $xl.InchesToPoints(0.5); $ps.BottomMargin = $xl.InchesToPoints(0.6)
            $ps.CenterHorizontally = $true
            # ngắt trang: TinhCot, TinhCot_NL trước mục IV; Report trước mục III và trước cặp biểu đồ thứ 3 (2 cặp mỗi trang)
            if ($sn -eq 'Report') {
                $r3 = TimHang $ws 2 '^III\. ' 1 $last
                [void]$ws.HPageBreaks.Add($ws.Cells.Item($r3, 1))
                $co = $ws.ChartObjects('BD_45'); $rb = $co.TopLeftCell.Row
                [void]$ws.HPageBreaks.Add($ws.Cells.Item($rb, 1))
            } else {
                $r4 = TimHang $ws 2 '^IV\. ' 1 $last
                [void]$ws.HPageBreaks.Add($ws.Cells.Item($r4, 1))
            }
            # chân trang: Rev theo tên file
            foreach ($p in 'LeftFooter', 'CenterFooter', 'RightFooter', 'LeftHeader', 'CenterHeader', 'RightHeader') {
                $v = [string]$ps.$p; if ($v -match 'Rev \d\d') { $ps.$p = ($v -replace 'Rev \d\d', 'Rev 05') }
            }
            Write-Host "$sn in: A1:G$last"
        }
        $wb.Names.Item('BT_Rev').RefersToRange.Value2 = [double]5
        $wb.Save()
    }
    if ($Buoc -eq 3) {
        function GhiCmt($c, [string]$t) {
            if ($c.Comment) { $c.Comment.Delete() }
            $cm = $c.AddComment($t); $cm.Shape.TextFrame.Characters().Font.Size = 9; $cm.Shape.Width = 280
            $cm.Shape.Height = [double](16 * [Math]::Ceiling($t.Length / 52.0) + 6)
        }
        # ô chữ cho hình cạnh Nhóm 1 (TT: TinhCot; TT_NL: TinhCot_NL, Report)
        foreach ($tt in 'TT', 'TT_NL') {
            $t = $wb.Worksheets.Item($tt); $q = if ($tt -eq 'TT') { '' } else { '_Q' }
            [void]$t.Range('AS39:AT46').ClearContents()
            $t.Range('AS39').Value2 = 'Chữ trên hình cạnh Nhóm 1'
            $t.Range('AT40').Formula = '="Cx = t2 = "&TEXT(TD_Cx' + $q + ',"0")&" mm"'
            $t.Range('AT41').Formula = '="Cy = t3 = "&TEXT(TD_Cy' + $q + ',"0")&" mm"'
            $t.Range('AT42').Formula = '="H = "&TEXT(TD_H' + $q + ',"0")&" mm"'
            $t.Range('AT43').Formula = '="L0x = ψx·H = "&TEXT(TD_PsiX' + $q + '*TD_H' + $q + ',"0")&" mm"'
            $t.Range('AT44').Formula = '="L0y = ψy·H = "&TEXT(TD_PsiY' + $q + '*TD_H' + $q + ',"0")&" mm"'
            $t.Range('AT45').Formula = '="ea,x = "&TEXT(MAX(TD_H' + $q + '/600,TD_Cx' + $q + '/30,10),"0.0")&" mm"'
            $t.Range('AT46').Formula = '="ea,y = "&TEXT(MAX(TD_H' + $q + '/600,TD_Cy' + $q + '/30,10),"0.0")&" mm"'
        }
        foreach ($sn in 'TinhCot', 'TinhCot_NL', 'Report') {
            $ws = $wb.Worksheets.Item($sn)
            $last = Cuoi $ws
            # ---- logo vào cột B, in từ B ----
            foreach ($s in $ws.Shapes) {
                if ($s.Type -eq 13 -and $s.TopLeftCell.Column -eq 1) {
                    [double]$x = [double]$ws.Columns.Item('B').Left + 3; [double]$y = ([double]$ws.Rows.Item(1).Height + [double]$ws.Rows.Item(2).Height - [double]$s.Height) / 2
                    $s.Left = $x; $s.Top = $y
                    [double]$cw = [double]$ws.Range('B1').Font.Size
                    $nd = [int][Math]::Ceiling(([double]$s.Width + 6) / 7.0)
                    foreach ($a in 'B1', 'B2') { $ws.Range($a).MergeArea.IndentLevel = [Math]::Min(15, $nd) }
                }
            }
            # ---- Nhóm 1 ----
            $rI = TimHang $ws 2 '^I\. ' 1 40
            $r1a = TimHang $ws 2 '^Nhóm 1a' $rI $last
            $r1b = TimHang $ws 2 '^Nhóm 1b' $rI $last
            if ($r1a -and $r1b) {
                $ws.Cells.Item($r1b, 2).Value2 = 'b) Cốt thép'
                [void]$ws.Rows.Item($r1b).Copy(); [void]$ws.Rows.Item($r1a + 1).Insert(-4121); XoaCB
                $r1b++
                $ws.Cells.Item($r1a + 1, 2).Value2 = 'a) Bê tông'
                $ws.Cells.Item($r1a, 2).Value2 = 'Nhóm 1 – Vật liệu'
                foreach ($r in ($r1a + 1), $r1b) {
                    $m = $ws.Cells.Item($r, 2).MergeArea
                    $m.Interior.Pattern = -4142; $m.Font.Bold = $true; $m.Font.Italic = $true; $m.IndentLevel = 1
                }
                $last = Cuoi $ws
            }
            # ---- chữ ----
            for ($r = $rI; $r -le $last; $r++) {
                $c = $ws.Cells.Item($r, 2)
                if ($c.HasFormula) { continue }
                $t = Txt $c; $m = $t -replace ' \(bảng\)', '' -replace ' \(tham khảo\)', '' -replace ' \(chiều dài cấu kiện\)', ''
                if ($t -eq 'II. KẾT QUẢ TỔNG HỢP') { $m = 'II. TỔNG HỢP KẾT QUẢ' }
                if ($m -ne $t) { $c.Value2 = $m }
            }
            # ---- comment: εb2 / εs,u; cặp hàng (B merge 2 hàng) có comment cả hai ô ----
            for ($r = $rI; $r -le $last; $r++) {
                $c = $ws.Cells.Item($r, 3); $s = Txt $c
                if ($s -eq 'εb2') { GhiCmt $c 'TCVN 5574:2018 – Điều 6.1.4.2: biến dạng giới hạn của bê tông chịu nén εb2 = 0,0035 (tác dụng ngắn hạn).' }
                elseif ($s -eq 'εs,u') { GhiCmt $c 'TCVN 5574:2018 – Điều 8.1.2.7.11: biến dạng kéo lớn nhất của cốt thép εs,max ≤ εs,ult = 0,025.' }
                else {
                    $b = $ws.Cells.Item($r, 2)
                    if ($b.MergeCells -and $b.MergeArea.Rows.Count -eq 2 -and $b.MergeArea.Columns.Count -eq 1 -and $b.MergeArea.Row -eq $r) {
                        $c2 = $ws.Cells.Item($r + 1, 3)
                        if ($c.Comment -and -not $c2.Comment) { GhiCmt $c2 ([string]$c.Comment.Text()) }
                    }
                }
            }
            if ($sn -eq 'Report') {
                # ---- bỏ dòng "Tính lúc" ----
                $r6 = TimHang $ws 2 '^Tính lúc' 1 10
                if ($r6) { [void]$ws.Rows.Item($r6).Delete() }
                $last = Cuoi $ws
                # ---- chú thích mục III + ghi chú cuối -> comment tiêu đề mục III ----
                $r3 = TimHang $ws 2 '^III\. ' 1 $last
                $rf = TimHang $ws 2 '^Cách tính như sheet TinhCot' $r3 $last
                $t1 = Txt $ws.Cells.Item($r3 + 1, 2); $t2 = if ($rf) { Txt $ws.Cells.Item($rf, 2) } else { '' }
                GhiCmt $ws.Cells.Item($r3, 2) (($t1, $t2 | Where-Object { $_ }) -join "`n`n")
                $ws.Cells.Item($r3, 2).Comment.Shape.Width = 420
                $ws.Cells.Item($r3, 2).Comment.Shape.Height = [double](14 * [Math]::Ceiling(($t1.Length + $t2.Length) / 80.0) + 30)
                if ($rf) { [void]$ws.Rows.Item($rf).Delete() }
                [void]$ws.Rows.Item($r3 + 1).Delete()
                # ---- 8 biểu đồ: lưới 2 cột × 4 hàng, vừa một trang A4 (trang bắt đầu ở tiêu đề mục III) ----
                $L = [double]$ws.Columns.Item('B').Left; $W = [double]$ws.Columns.Item('H').Left - $L
                [double]$cw = ($W - 6) / 2
                [double]$top0 = [double]$ws.Rows.Item($r3 + 1).Top + 4
                # khổ in vừa bề rộng B:G -> chiều cao trang (đơn vị sheet) = W × (cao / rộng vùng in A4) ≈ 1.40 W
                [double]$chH = (1.40 * $W - ($top0 - [double]$ws.Rows.Item($r3).Top) - 8) / 4 - 6
                if ($chH -gt $cw) { $chH = $cw }
                $ten = @('BD_NH', 'BD_0', 'BD_15', 'BD_30', 'BD_45', 'BD_60', 'BD_75', 'BD_90')
                for ($i = 0; $i -lt $ten.Count; $i++) {
                    $co = $ws.ChartObjects($ten[$i]); $co.Placement = 2
                    $co.Width = $cw; $co.Height = $chH
                    [double]$xx = $L + ($i % 2) * ($cw + 6); [double]$yy = $top0 + [Math]::Floor($i / 2) * ($chH + 6)
                    $co.Left = $xx; $co.Top = $yy
                    $ch = $co.Chart
                    $ch.ChartTitle.Font.Size = 10
                    foreach ($a in 1, 2) { $ax = $ch.Axes($a); $ax.TickLabels.Font.Size = 7; if ($ax.HasTitle) { $ax.AxisTitle.Font.Size = 7 } }
                    if ($ch.HasLegend) { $ch.Legend.Font.Size = 7 }
                    if ($ch.Axes(2).HasTitle) { $ch.Axes(2).AxisTitle.Text = 'N (kN), nén (+)' }
                    if ($ch.HasLegend) { $ch.Legend.Position = -4107 }
                    [double]$pl = 40; [double]$pt = 22; [double]$pw = $cw - 52; [double]$ph = $chH - 22 - 50
                    try { $pa = $ch.PlotArea; $pa.InsideWidth = $pw; $pa.InsideHeight = $ph; $pa.InsideLeft = $pl; $pa.InsideTop = $pt } catch { try { $pa.Width = $cw - 10; $pa.Height = $chH - 60; $pa.Left = 2; $pa.Top = 18 } catch { Write-Host "khung vẽ $($co.Name): giữ nguyên" } }
                    $t = [string]$ch.ChartTitle.Text
                    $ch.ChartTitle.Text = ($t -replace '^BĐTT – chưa', 'Chưa' -replace '^BĐTT – ', 'β = ')
                }
                [double]$day = $top0 + 4 * ($chH + 6)
                $rd = $r3 + 1; while ([double]$ws.Rows.Item($rd).Top -lt $day) { $rd++ }
                $last = Cuoi $ws
                if ($last -gt $rd) { [void]$ws.Range("$($rd + 1):$last").EntireRow.Delete() }
                # ---- VBA: tiêu đề β, gọi C01_TangFS cuối ChayNL ----
                $vp = $wb.VBProject
                $cmod = $vp.VBComponents.Item('C01_NhieuToHop').CodeModule
                $n = $cmod.CountOfLines; $dong = $cmod.Lines(1, $n) -split "`r`n"
                $cu = '("B" & ChrW(272) & "TT " & ChrW(8211) & " "'
                for ($i = 0; $i -lt $dong.Count; $i++) {
                    $d = $dong[$i]
                    if ($d.Contains($cu + ')')) { $cmod.ReplaceLine($i + 1, $d.Replace($cu + ')', '(ChrW(946) & " = ")')) }
                    elseif ($d.Contains('("B" & ChrW(272) & "TT " & ChrW(8211) & " ch"')) { $cmod.ReplaceLine($i + 1, $d.Replace('("B" & ChrW(272) & "TT " & ChrW(8211) & " ch"', '("Ch"')) }
                }
                # ---- VBA: hình trạng thái giới hạn ở TinhCot_NL (ttgh.vba). Report không có hình này (bỏ theo góp ý 07/12) ----
                $n = $cmod.CountOfLines; $txt = [string]$cmod.Lines(1, $n)
                if ($txt -notmatch 'Sub VeTTGHNL\(') { $cmod.AddFromString((MaHoaVBA (Get-Content "$here\ttgh.vba" -Encoding UTF8 -Raw))) }
                foreach ($nm in 'FS_TANG', 'TTGH', 'TTGH_KHUNG') { foreach ($s in @($ws.Shapes)) { if ($s.Name -eq $nm) { $s.Delete() } } }
                # ---- TinhCot_NL: hình trạng thái giới hạn của tổ hợp đang xét, số liệu từ TT_NL, cạnh mục IV ----
                $n = $cmod.CountOfLines; $dong = $cmod.Lines(1, $n) -split "`r`n"
                if (-not ($dong -match '^\s+VeTTGHNL True')) {
                    $k = -1; for ($i = 0; $i -lt $dong.Count; $i++) { if ($dong[$i].Trim().StartsWith('NhatKy "doi chieu to hop nguy hiem: hang')) { $k = $i } }
                    if ($k -lt 0) { throw 'không thấy chỗ gắn VeTTGHNL trong ChayNL' }
                    $cmod.InsertLines($k + 2, "        ' TinhCot_NL da tinh to hop nguy hiem nhat: ve trang thai gioi han tu TT_NL`r`n        VeTTGHNL True")
                }
                $wn = $wb.Worksheets.Item('TinhCot_NL')
                $cm = $vp.VBComponents.Item([string]$wn.CodeName).CodeModule
                $n = $cm.CountOfLines; $txt = if ($n) { [string]$cm.Lines(1, $n) } else { '' }
                if ($txt -match 'Sub Worksheet_Calculate\(\)') {
                    $dau = $cm.ProcBodyLine('Worksheet_Calculate', 0)
                    $than = [string]$cm.Lines($dau, $cm.ProcCountLines('Worksheet_Calculate', 0))
                    if ($than -notmatch 'VeTTGHNL') { $cm.InsertLines($dau + 1, '    VeTTGHNL') }
                } else { $cm.AddFromString("Private Sub Worksheet_Calculate()`r`n    VeTTGHNL`r`nEnd Sub") }
                foreach ($nm in 'TTGH_NL', 'TTGH_NL_KHUNG') { foreach ($s in @($wn.Shapes)) { if ($s.Name -eq $nm) { $s.Delete() } } }
                $ln = Cuoi $wn
                $r4 = TimHang $wn 2 '^IV\. ' 1 $ln; $rk = TimHang $wn 2 '^Kết luận' $r4 $ln
                [double]$x0 = [double]$wn.Columns.Item('F').Left + 2; [double]$w0 = [double]$wn.Columns.Item('H').Left - $x0 - 2
                [double]$y0 = [double]$wn.Rows.Item($r4 + 1).Top + 2; [double]$h0 = [double]$wn.Rows.Item($rk + 1).Top - $y0 - 2
                $k0 = $wn.Shapes.AddShape(1, $x0, $y0, $w0, $h0); $k0.Name = 'TTGH_NL_KHUNG'; $k0.Placement = 2
                $k0.Fill.Visible = 0; $k0.Line.Visible = 0
                $xl.CalculateFull()
                [void]$xl.Run('VeTTGHNL', $true)
                $g = $null; foreach ($s in @($wn.Shapes)) { if ($s.Name -eq 'TTGH_NL') { $g = $s } }
                if (-not $g) { throw 'VeTTGHNL không vẽ được hình TTGH_NL' }
                Write-Host "TinhCot_NL: hình trạng thái giới hạn (TT_NL) hàng $($r4 + 1)-$rk, $($g.GroupItems.Count) phần tử"
            }
            # ---- hình cạnh Nhóm 1 ----
            VeHinhNhom1 $ws $(if ($sn -eq 'TinhCot') { 'TT' } else { 'TT_NL' })
            Write-Host "$sn`: hình quy ước trục, sơ đồ chiều dài tính toán"
            # ---- khổ in: từ cột B; ngắt trang ----
            $last = Cuoi $ws
            foreach ($co in $ws.ChartObjects()) { $rb = $co.BottomRightCell.Row; if ($rb -gt $last) { $last = $rb } }
            $ws.ResetAllPageBreaks()
            $ws.PageSetup.PrintArea = "`$B`$1:`$G`$$last"
            if ($sn -eq 'Report') { [void]$ws.HPageBreaks.Add($ws.Cells.Item((TimHang $ws 2 '^III\. ' 1 $last), 1)) }
            else { [void]$ws.HPageBreaks.Add($ws.Cells.Item((TimHang $ws 2 '^IV\. ' 1 $last), 1)) }
            Write-Host "$sn in: B1:G$last"
        }
        $xl.Calculation = -4105; $xl.CalculateFull()
        $wb.Save()
    }
    if ($Buoc -eq 4) { . (Join-Path $here 'buoc4_cotdai_cat.ps1') }
    if ($Buoc -eq 5) { . (Join-Path $here 'buoc5_rev06.ps1') }
    if ($Buoc -eq 6) { . (Join-Path $here 'buoc6_rev06.ps1') }
    $wb.Close($false)
} finally { $xl.Quit(); [void][Runtime.InteropServices.Marshal]::ReleaseComObject($xl) }
