param([string]$Src, [string]$Out)
# Vá bản 13 → bản 14: (1) kiểm tra chiều cao vùng nén ξ ≤ ξR ở TinhDam; (2) đổi chữ "Hệ số nhân thêm" ở TM_Dam (đề xuất 2)
$ErrorActionPreference = 'Stop'
function Set-T($c, [string]$v) { $c.Value2 = $v }
function Set-F($c, [string]$v) { $c.Formula = $v }
function Set-Rich($cell, [string]$v) {
    $plain = ''; $subs = @(); $i = 0
    while ($i -lt $v.Length) {
        if ($v.Substring($i).StartsWith('_{')) { $j = $v.IndexOf('}', $i); $seg = $v.Substring($i + 2, $j - $i - 2); $subs += ,@(($plain.Length + 1), $seg.Length); $plain += $seg; $i = $j + 1 }
        else { $plain += $v[$i]; $i++ }
    }
    $cell.Value2 = $plain
    $cell.Characters(1, $plain.Length).Font.Subscript = $false
    foreach ($p in $subs) { $cell.Characters([int]$p[0], [int]$p[1]).Font.Subscript = $true }
}
function Expect($cond, [string]$msg) { if (-not $cond) { throw $msg } }
Copy-Item $Src $Out -Force
$xl = New-Object -ComObject Excel.Application; $xl.Visible = $false; $xl.DisplayAlerts = $false
$log = @()
try {
    $wb = $xl.Workbooks.Open($Out); $xl.Calculation = -4135
    $td = $wb.Worksheets.Item('TinhDam'); $r0 = 18; $r1 = 41
    function Fill-Col($col, [string]$f18) { $td.Range("$col${r0}:$col$r1").NumberFormat = "General"; Set-F $td.Range("$col$r0") $f18; $td.Range("$col${r0}:$col$r1").FillDown() | Out-Null }

    # Kiểm tra bố cục trước khi sửa
    Expect ($td.Range("CK16").Text -eq 'μ' -and $td.Range("CL16").Text -eq 'FS' -and $td.Range("CM16").Text -eq 'Kết luận') "Nhom thep duoi khong nhu du kien"
    Expect ($td.Range("AV16").Text -eq 'μ' -and $td.Range("AW16").Text -eq 'FS' -and $td.Range("AX16").Text -eq 'Kết luận') "Nhom thep tren khong nhu du kien"

    # 1. Chèn cột ξ sau cột μ (làm nhóm dưới trước để địa chỉ nhóm trên không đổi)
    $td.Range("CL:CL").EntireColumn.Insert(-4161, 0) | Out-Null
    $td.Range("AW:AW").EntireColumn.Insert(-4161, 0) | Out-Null
    # sau khi chèn: trên  μ AV, ξ AW, FS AX, KL AY ; x T, h0 M
    #               dưới μ CL, ξ CM, FS CN, KL CO ; x BJ, h0 BC
    Expect ($td.Range("T16").Text -eq "x (kể A's)" -and $td.Range("M16").Text -eq 'h0') "Cot x/h0 nhom tren lech"
    Expect ($td.Range("BJ16").Text -eq "x (kể A's)" -and $td.Range("BC16").Text -eq 'h0') "Cot x/h0 nhom duoi lech"
    foreach ($s in @(@('AW', '=MAX(0,T18)/M18'), @('CM', '=MAX(0,BJ18)/BC18'))) {
        Set-T $td.Range("$($s[0])16") 'ξ'; Set-T $td.Range("$($s[0])17") '-'
        Fill-Col $s[0] $s[1]; $td.Range("$($s[0])${r0}:$($s[0])$r1").NumberFormat = '0.000'
        $log += "$($s[0]) (ξ) -> $($s[1])"
    }
    # 2. Kết luận: M ≤ Mu nhưng ξ > ξR → "OK, ξ > ξR"
    foreach ($k in @(@('AY', 'AW'), @('CO', 'CM'))) {
        $f = [string]$td.Range("$($k[0])$r0").Formula
        $a = 'IF(N('; $b = '"OK, FS thấp"),"Not OK")'
        Expect ($f.Contains($a) -and $f.EndsWith($b)) "Cong thuc Ket luan o $($k[0]) khong nhu du kien: $f"
        $g = $f.Replace($a, "IF($($k[1])18>VL_xiR,""OK, ξ > ξR"",IF(N(").Substring(0)
        $g = $g.Substring(0, $g.Length - $b.Length) + '"OK, FS thấp")),"Not OK")'
        Fill-Col $k[0] $g; $log += "$($k[0]) (Ket luan) -> $g"
    }
    # 3. Tô màu: thêm "OK, ξ > ξR" vào nhóm vàng (giữ đúng màu của file)
    $rng = $td.Range("A18:HP41")
    $rng.FormatConditions.Delete() | Out-Null
    $c1 = $rng.FormatConditions.Add(2, 0, '=A18="Not OK"'); $c1.Interior.Color = 15133437; $c1.Font.Color = 12799
    $c2 = $rng.FormatConditions.Add(2, 0, '=A18="OK"'); $c2.Interior.Color = 15660520; $c2.Font.Color = 3959568
    $c3 = $rng.FormatConditions.Add(2, 0, '=OR(A18="CÓ GHI ĐÈ",A18="OK, FS thấp",A18="KIỂM LẠI",A18="OK, ξ > ξR")'); $c3.Interior.Color = 15070975; $c3.Font.Color = 755384
    $log += "TinhDam: 3 quy tac mau tren A18:HP41 (them 'OK, ξ > ξR' vao nhom vang)"

    # 4. TM_Dam: đổi chữ dòng kb, ksw; dòng Kết luận thép dọc tô vàng chữ mới
    $tm = $wb.Worksheets.Item('TM_Dam')
    Expect (([string]$tm.Range("B74").Value2).StartsWith('- Hệ số nhân thêm Qb')) "TM_Dam B74 khong phai dong kb"
    Expect (([string]$tm.Range("B75").Value2).StartsWith('- Hệ số nhân thêm Qsw')) "TM_Dam B75 khong phai dong ksw"
    Set-Rich $tm.Range("B74") "- Hệ số kể đến vị trí gần gối (bê tông): k_{b} ="
    Set-Rich $tm.Range("B75") "- Hệ số kể đến vị trí gần gối (cốt đai): k_{sw} = max(a_{0}/h_{0} ; 0,75) ="
    $log += "TM_Dam B74, B75: doi chu theo de xuat 2"
    foreach ($r in 49, 65) {
        Expect (([string]$tm.Range("B$r").Value2).StartsWith('- Kết luận')) "TM_Dam B$r khong phai dong Ket luan"
        $c = $tm.Range("D$r").FormatConditions.Add(2, 0, "=D$r=""OK, ξ > ξR"""); $c.Interior.Color = 15070975; $c.Font.Color = 755384
    }
    $log += "TM_Dam D49, D65 (Ket luan) -> " + $tm.Range("D49").Formula + " ; " + $tm.Range("D65").Formula

    $xl.Calculation = -4105; $xl.CalculateFull()
    $wb.Save(); $wb.Close($false)
} finally { $xl.Quit() }
$log
