param([string]$Src, [string]$Out)
$ErrorActionPreference = 'Stop'
function Set-T($c, [string]$v) { $c.Value2 = $v }
function Set-F($c, [string]$v) { $c.Formula = $v }
function Set-Rich($cell, [string]$v) {
    # "h_{0}" → h₀ : ghi chữ thường rồi đặt chỉ số dưới (giống apply_b01.ps1)
    $plain = ''; $subs = @(); $i = 0
    while ($i -lt $v.Length) {
        if ($v.Substring($i).StartsWith('_{')) { $j = $v.IndexOf('}', $i); $seg = $v.Substring($i + 2, $j - $i - 2); $subs += ,@(($plain.Length + 1), $seg.Length); $plain += $seg; $i = $j + 1 }
        else { $plain += $v[$i]; $i++ }
    }
    $cell.Value2 = $plain
    $cell.Characters(1, $plain.Length).Font.Subscript = $false
    foreach ($p in $subs) { $cell.Characters([int]$p[0], [int]$p[1]).Font.Subscript = $true }
}
Copy-Item $Src $Out -Force
$xl = New-Object -ComObject Excel.Application; $xl.Visible = $false; $xl.DisplayAlerts = $false
$log = @()
try {
    $wb = $xl.Workbooks.Open($Out); $xl.Calculation = -4135
    $td = $wb.Worksheets.Item('TinhDam'); $r0 = 18; $r1 = 41
    function Fill-Col($col, [string]$f18) { $td.Range("$col${r0}:$col$r1").NumberFormat = "General"; Set-F $td.Range("$col$r0") $f18; $td.Range("$col${r0}:$col$r1").FillDown() | Out-Null }

    # 1. Cắt: h0 = h − c_trên − d_đai/2 (quan điểm DCE)
    Fill-Col 'CU' '=E18-HS_cTren-CP18/2'; $log += "CU (h0 cat) -> =E18-HS_cTren-CP18/2"

    # 2. Mu theo TCVN 2018: x > 0 → (34); x ≤ 0 → (39)
    foreach ($m in @(@('L', 'T18', 'I18', 'AN18', 'M18', 'U18'), @('BA', 'BI18', 'H18', 'CC18', 'BB18', 'BJ18'))) {
        $col, $x1, $ca, $tA, $h0, $x0 = $m
        $f = [string]$td.Range("$col$r0").Formula
        $old1 = "=IF($x1>=2*$ca,"; $old2 = "VL_Rb*D18*MIN($x0,VL_xiR*$h0)*($h0-0.5*MIN($x0,VL_xiR*$h0))))/1000000"
        if (-not ($f.StartsWith($old1) -and $f.EndsWith($old2))) { throw "Cong thuc Mu o $col khong nhu du kien: $f" }
        $g = "=IF($x1>0," + $f.Substring($old1.Length, $f.Length - $old1.Length - $old2.Length) + "VL_Rs*$tA*($h0-$ca)))/1000000"
        Fill-Col $col $g; $log += "$col (Mu) -> $g"
    }

    # 3. Xoắn: chèn 4 cột ẩn sau DU: a0 tại T, kb, ksw, Q0 tại T
    $td.Range("DV:DY").EntireColumn.Insert(-4161, 0) | Out-Null
    $hd = @(@('DV', 'a0 (T)', 'mm', '=CHOOSE(MATCH(C18,{"Start","Mid","End"},0),VLOOKUP(B18,LocNoiLuc!$A:$DK,41,0),VLOOKUP(B18,LocNoiLuc!$A:$DK,47,0),VLOOKUP(B18,LocNoiLuc!$A:$DK,53,0))*1000', '0'),
            @('DW', 'kb (T)', '', '=IF(DV18<2.5*CU18,IF(DV18<=0,1000000000,2.5/(DV18/CU18)),1)', '0.000'),
            @('DX', 'ksw (T)', '', '=IF(DV18<CU18,MAX(DV18/CU18,0.75),1)', '0.000'),
            @('DY', 'Q0 tại T', 'kN', '=(MIN(DW18*0.5*VL_Rbt*D18*CU18,2.5*VL_Rbt*D18*CU18)+IF(CW18>=CX18,DX18*CW18*CU18,0))/1000', '0.0'))
    foreach ($h in $hd) {
        Set-T $td.Range("$($h[0])16") $h[1]; Set-T $td.Range("$($h[0])17") $h[2]
        Fill-Col $h[0] $h[3]; $td.Range("$($h[0])${r0}:$($h[0])$r1").NumberFormat = $h[4]
    }
    $td.Range("DV:DY").EntireColumn.Hidden = $true
    try { $td.Range("DV:DY").EntireColumn.Group() | Out-Null } catch { }
    $td.Range("DV:DY").EntireColumn.Hidden = $true
    $ftq = [string]$td.Range("EC$r0").Formula
    if ($ftq -ne '=EA18*MAX(0,1-DO18/DK18)') { throw "Cong thuc [TQ] sau khi chen cot khong nhu du kien: $ftq" }
    Fill-Col 'EC' '=EA18*MAX(0,1-DO18/DY18)'; $log += "EC ([TQ]) -> =EA18*MAX(0,1-DO18/DY18)"

    # 4. TM_Dam: các dòng thuyết minh
    $tm = $wb.Worksheets.Item('TM_Dam')
    foreach ($r in 47, 63) {
        if (-not ([string]$tm.Range("B$r").Value2).StartsWith('- Khả năng chịu lực Mu')) { throw "TM_Dam B$r khong phai dong Mu" }
        Set-Rich $tm.Range("B$r") "- Khả năng chịu lực M_{u} = R_{b}·b·x·(h_{0} − 0,5x) + R_{sc}·A'_{s}·(h_{0} − a') ="
        if ([string]$tm.Range("F$r").Formula -notlike '=IF(*') { }
    }
    if (-not ([string]$tm.Range("B70").Value2).StartsWith('- Chiều cao làm việc h0')) { throw "TM_Dam B70 khong phai dong h0 cat" }
    Set-Rich $tm.Range("B70") "- Chiều cao làm việc h_{0} = h − c − d_{đai}/2 ="
    if (-not ([string]$tm.Range("B92").Value2).StartsWith('- Xoắn cùng cắt [TQ]')) { throw "TM_Dam B92 khong phai dong TQ" }
    $tm.Rows("92:93").Insert(-4121, 0) | Out-Null
    $tm.Rows(91).Copy() | Out-Null; $tm.Rows("92:93").PasteSpecial(-4122) | Out-Null
    Set-Rich $tm.Range("B92") "- Khoảng cách từ gối tới tiết diện có T lớn nhất a_{0} ="
    Set-F $tm.Range("D92") '=INDEX(TinhDam!$DV$18:$DV$41,TM_Idx)'; $tm.Range("D92").NumberFormat = '0'
    Set-T $tm.Range("E92") 'mm'; $tm.Range("F92").ClearContents() | Out-Null
    Set-Rich $tm.Range("B93") "- Khả năng chịu cắt tại tiết diện đó Q_{0} ="
    Set-F $tm.Range("D93") '=INDEX(TinhDam!$DY$18:$DY$41,TM_Idx)'; $tm.Range("D93").NumberFormat = '0.0'
    Set-T $tm.Range("E93") 'kN'; Set-T $tm.Range("F93") 'TCVN 5574:2018 - CT. 93'
    $tm.Range("F93").Font.Bold = $false; $tm.Range("F93").Font.Italic = $true
    Set-Rich $tm.Range("B94") "- Xoắn cùng cắt [T_{Q}] = T_{2}·(1 − Q/Q_{0}) ="
    $log += "TM_Dam: sua dong 47, 63 (Mu), 70 (h0 cat); chen dong 92 (a0 tai T), 93 (Q0 tai T); dong 94 ([TQ])"
    $log += "TM_Dam D94 = " + $tm.Range("D94").Formula

    $xl.Calculation = -4105; $xl.CalculateFull()
    $wb.Save(); $wb.Close($false)
} finally { $xl.Quit() }
$log
