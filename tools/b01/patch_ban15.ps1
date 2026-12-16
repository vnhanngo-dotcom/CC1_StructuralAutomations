param([string]$Src, [string]$Out, [string]$Split)
# Vá bản 14 → bản 15:
#  (1) TM_Bang: bỏ cột a', a; thêm As yêu cầu, As bố trí, μ cho thép lớp trên và dưới
#  (2) TM_Dam: tách ô gộp B:C — B là tên đại lượng, C là ký hiệu/công thức canh phải
# Bảng tách chữ TM_Dam: tools/b01/tm_dam_tach_cot.json
$ErrorActionPreference = 'Stop'
if (-not $Split) { $Split = Join-Path $PSScriptRoot 'tm_dam_tach_cot.json' }
function Set-T($c, [string]$v) { $c.Value2 = $v }
function Set-F($c, [string]$v) { $c.Formula = $v }
function Set-N($c, [double]$v) { $c.ColumnWidth = $v }
function Set-Rich($cell, [string]$v) {
    $plain = ''; $subs = @(); $i = 0
    while ($i -lt $v.Length) {
        if ($v.Substring($i).StartsWith('_{')) { $j = $v.IndexOf('}', $i); $seg = $v.Substring($i + 2, $j - $i - 2); $subs += ,@(($plain.Length + 1), $seg.Length); $plain += $seg; $i = $j + 1 }
        else { $plain += $v[$i]; $i++ }
    }
    $cell.NumberFormat = '@'
    $cell.Value2 = [string]$plain
    $cell.Characters(1, $plain.Length).Font.Subscript = $false
    foreach ($p in $subs) { $cell.Characters([int]$p[0], [int]$p[1]).Font.Subscript = $true }
}
function Expect($cond, [string]$msg) { if (-not $cond) { throw $msg } }

$rows = [IO.File]::ReadAllText($Split, [Text.Encoding]::UTF8) | ConvertFrom-Json
Copy-Item $Src $Out -Force
Set-ItemProperty $Out -Name IsReadOnly -Value $false
$xl = New-Object -ComObject Excel.Application; $xl.Visible = $false; $xl.DisplayAlerts = $false
$log = @()
try {
    $wb = $xl.Workbooks.Open($Out); $xl.Calculation = -4135
    $xl.CopyObjectsWithCells = $false

    # ───── TM_Bang ─────
    $ws = $wb.Worksheets.Item('TM_Bang')
    foreach ($e in @(@('F16', "a'"), @('G16', 'a'), @('H16', 'M3'), @('I16', 'Bố trí'), @('J16', 'Mu'), @('L16', 'M3'), @('M16', 'Bố trí'), @('N16', 'Mu'))) {
        Expect ($ws.Range($e[0]).Text -eq $e[1]) "TM_Bang $($e[0]) khong phai '$($e[1])'"
    }
    Expect ($ws.Range('F18').Formula -eq '=TinhDam!H18' -and $ws.Range('G18').Formula -eq '=TinhDam!I18') "TM_Bang F18/G18 khong phai a', a"
    Expect (([string]$ws.Range('A43').Value2).StartsWith('Mỗi hàng')) "TM_Bang A43 khong phai ghi chu"

    # Giữ bản sao nguyên trạng để dựng lại khối đầu trang
    $ws.Copy([Type]::Missing, $wb.Worksheets.Item($wb.Worksheets.Count)) | Out-Null
    $tmp = $wb.Worksheets.Item($wb.Worksheets.Count)
    $ws.Range('C1:AL3').UnMerge(); $ws.Range('A5:AL13').UnMerge()

    $ws.Range('F:G').EntireColumn.Delete() | Out-Null
    # sau khi xóa: trên  M3 F, Bố trí G, Mu H, FS I ; dưới  M3 J, Bố trí K, Mu L, Fs M
    $ws.Range('L:M').EntireColumn.Insert(-4161, 0) | Out-Null     # dưới: As bt, μ (trước Mu)
    $ws.Range('K:K').EntireColumn.Insert(-4161, 0) | Out-Null     # dưới: As yc (trước Bố trí)
    $ws.Range('H:I').EntireColumn.Insert(-4161, 0) | Out-Null     # trên: As bt, μ
    $ws.Range('G:G').EntireColumn.Insert(-4161, 0) | Out-Null     # trên: As yc
    # kết quả: trên F M3, G As yc, H Bố trí, I As bt, J μ, K Mu, L FS ; dưới M M3, N As yc, O Bố trí, P As bt, Q μ, R Mu, S Fs
    foreach ($e in @(@('F16', 'M3'), @('H16', 'Bố trí'), @('K16', 'Mu'), @('L16', 'FS'), @('M16', 'M3'), @('O16', 'Bố trí'), @('R16', 'Mu'), @('S16', 'Fs'), @('T16', 'Q'), @('AP16', 'Check'))) {
        Expect ($ws.Range($e[0]).Text -eq $e[1]) "Sau khi chen cot, $($e[0]) = '$($ws.Range($e[0]).Text)' khong phai '$($e[1])'"
    }
    $new = @(
        @('G', 'A_{s,yc}', 'cm²', 'W'), @('I', 'A_{s,bt}', 'cm²', 'AH'), @('J', 'μ', '%', 'AV'),
        @('N', 'A_{s,yc}', 'cm²', 'BM'), @('P', 'A_{s,bt}', 'cm²', 'BX'), @('Q', 'μ', '%', 'CL'))
    # Định dạng cột mới (kể cả nền xen kẽ theo dầm) lấy theo cột Mu cùng nhóm
    foreach ($g in @(@('K', @('G', 'I', 'J')), @('R', @('N', 'P', 'Q')))) {
        foreach ($c in $g[1]) { $ws.Range("$($g[0])16:$($g[0])41").Copy() | Out-Null; $ws.Range("${c}16:${c}41").PasteSpecial(-4122) | Out-Null }
    }
    foreach ($n in $new) {
        $h = $ws.Range("$($n[0])16"); Set-Rich $h $n[1]; Set-T $ws.Range("$($n[0])17") $n[2]
        $d = $ws.Range("$($n[0])18:$($n[0])41"); $d.NumberFormat = 'General'
        Set-F $d "=TinhDam!$($n[3])18"; $d.NumberFormat = '0.00'   # gán cả vùng: địa chỉ tương đối tự dời, giữ nền từng hàng
        $log += "TM_Bang $($n[0]) <- TinhDam!$($n[3])"
    }
    $w = @{ F = 4.9; G = 4.6; H = 9; I = 4.6; J = 4; K = 5.14; L = 4.43; M = 4.9; N = 4.6; O = 9; P = 4.6; Q = 4; R = 5.14; S = 4.43 }
    foreach ($k in $w.Keys) { Set-N $ws.Range("${k}1") $w[$k] }
    foreach ($c in 'AH', 'AI', 'AJ', 'AK', 'AL', 'AM', 'AN', 'AO') { Set-N $ws.Range("${c}1") 4.6 }

    # Khối đầu trang: trả về nguyên trạng rồi nới ra tới AP
    $ws.Range('C1:AZ3').UnMerge(); $ws.Range('A5:AZ13').UnMerge()
    $ws.Range('C1:AZ3').Clear() | Out-Null; $ws.Range('A5:AZ13').Clear() | Out-Null
    $tmp.Range('A1:AL13').Copy($ws.Range('A1')) | Out-Null
    $ws.Range('C1:AL3').UnMerge(); $ws.Range('A5:AL13').UnMerge()
    foreach ($blk in @(@(1, 3), @(5, 13))) {
        $a = $blk[0]; $b = $blk[1]
        $tmp.Range("AK${a}:AK$b").Copy() | Out-Null; $ws.Range("AL${a}:AO$b").PasteSpecial(-4122) | Out-Null
        $tmp.Range("AL${a}:AL$b").Copy() | Out-Null; $ws.Range("AP${a}:AP$b").PasteSpecial(-4122) | Out-Null
    }
    for ($r = 6; $r -le 13; $r++) {
        foreach ($m in @(@('AB', 'AD'), @('S', 'T'), @('M', 'N'), @('K', 'L'))) {
            if ([string]$ws.Range("$($m[0])$r").Formula -ne '') {
                Expect ([string]$ws.Range("$($m[1])$r").Formula -eq '') "O dich $($m[1])$r khong trong"
                $ws.Range("$($m[0])$r").Cut($ws.Range("$($m[1])$r")) | Out-Null
            }
        }
        foreach ($mg in 'B:D', 'E:F', 'G:H', 'I:K', 'L:M', 'N:S', 'T:U', 'V:AC', 'AD:AP') { $p = $mg.Split(':'); $ws.Range("$($p[0])${r}:$($p[1])$r").Merge() }
    }
    foreach ($m in 'A5:AP5', 'F1:M1', 'F2:M2', 'N1:Q1', 'N2:Q2', 'R1:S1', 'R2:S2', 'T1:AP1', 'T2:AP2') { $ws.Range($m).Merge() }
    # Viền ngoài khối vật liệu theo bản cũ
    foreach ($edge in 7, 8, 9, 10) {
        $o = $tmp.Range('A5:AL13').Borders.Item($edge)
        if ($o.LineStyle -is [int] -and $o.LineStyle -ne -4142) { $t = $ws.Range('A5:AP13').Borders.Item($edge); $t.LineStyle = $o.LineStyle; $t.Weight = $o.Weight; $t.Color = $o.Color }
    }
    Set-T $ws.Range('A43') (([string]$tmp.Range('A43').Value2) + ' As,yc: diện tích thép chịu kéo yêu cầu (đã lấy không nhỏ hơn μmin); As,bt: diện tích bố trí; μ = As,bt/(b·h0).')
    $tmp.Delete() | Out-Null
    $ws.PageSetup.PrintArea = '$A$1:$AP$41'

    # Tô màu OK / Not OK cho toàn bảng mới
    $rng = $ws.Range('A18:AP41'); $ws.Cells.FormatConditions.Delete() | Out-Null
    $c1 = $rng.FormatConditions.Add(2, 0, '=A18="Not OK"'); $c1.Interior.Color = 15133437; $c1.Font.Color = 12799; $c1.Font.Bold = $true
    $c2 = $rng.FormatConditions.Add(2, 0, '=A18="OK"'); $c2.Interior.Color = 15660520; $c2.Font.Color = 3959568; $c2.Font.Bold = $true
    $c3 = $rng.FormatConditions.Add(2, 0, '=A18="KIỂM LẠI"'); $c3.Interior.Color = 15070975; $c3.Font.Color = 755384

    # ───── TM_Dam ─────
    $tm = $wb.Worksheets.Item('TM_Dam')
    foreach ($e in $rows) {
        $r = [int]$e.r; $b = $tm.Range("B$r")
        Expect ($b.MergeCells -and $b.MergeArea.Address(0, 0) -eq "B${r}:C$r") "TM_Dam B$r khong gop B:C"
        Expect ([string]$b.Value2 -ceq [string]$e.old) "TM_Dam B$r khac du kien: $($b.Value2)"
    }
    foreach ($e in $rows) {
        $r = [int]$e.r; $b = $tm.Range("B$r"); $c = $tm.Range("C$r")
        $b.UnMerge()
        $f1 = $b.Characters(1, 1).Font
        $fn = $f1.Name; $fs = $f1.Size; $fb = $f1.Bold; $fi = $f1.Italic; $fc = $f1.Color
        Set-Rich $b ([string]$e.name)
        Set-Rich $c ([string]$e.f)
        $c.Font.Name = $fn; $c.Font.Size = $fs; $c.Font.Bold = $fb; $c.Font.Italic = $fi; $c.Font.Color = $fc
        $c.HorizontalAlignment = -4152; $c.IndentLevel = 0; $c.VerticalAlignment = $b.VerticalAlignment; $c.WrapText = $false
    }
    $log += "TM_Dam: tach $($rows.Count) dong"
    $n = $tm.Range('B147'); $s = [string]$n.Value2
    if ($s.Contains('ở ô B6')) { Set-T $n $s.Replace('ở ô B6', 'ở ô C6'); $log += 'TM_Dam B147: ghi chu "o B6" -> "o C6"' }

    $xl.Calculation = -4105; $xl.CalculateFull()
    $wb.Worksheets.Item('TM_Dam').Activate()
    $wb.Save(); $wb.Close($false)
} finally { $xl.Quit() }
$log
