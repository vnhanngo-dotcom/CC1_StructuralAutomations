param([string]$SpecPath, [string]$Out, [string]$Logo)
$ErrorActionPreference = 'Stop'
$spec = Get-Content -Raw -Encoding UTF8 $SpecPath | ConvertFrom-Json

function Get-Bgr([string]$hex) { [Convert]::ToInt32($hex.Substring(1,2),16) + 256*[Convert]::ToInt32($hex.Substring(3,2),16) + 65536*[Convert]::ToInt32($hex.Substring(5,2),16) }
$G = Get-Bgr '#106B3C'; $GLT = Get-Bgr '#E8F5EE'; $BK = Get-Bgr '#3B3838'; $MU = Get-Bgr '#888884'; $BD = Get-Bgr '#E0E0DC'
$NEUT = Get-Bgr '#F0F0EE'; $BG = Get-Bgr '#F8F8F6'; $BL = Get-Bgr '#1A5F9E'; $AMB = Get-Bgr '#B8860B'; $AMBLT = Get-Bgr '#FFF6E5'
$R = Get-Bgr '#FF3100'; $ERRLT = Get-Bgr '#FDEAE6'; $WH = Get-Bgr '#FFFFFF'
$F = 'Arial'; $HF = 'Arial'; $HFSB = 'Arial'

function Set-Text($rng, [string]$t) { if ($t -match '^[\d\(\-\+\.=]') { $t = "'" + $t }; $rng.Value2 = $t }
function Set-Num($rng, [double]$x) { $rng.Value2 = $x }
function Set-Width($col, [double]$w) { $col.ColumnWidth = $w }
function Set-Form($rng, [string]$f) { $rng.Formula = $f }
function Set-Border($rng) { foreach ($i in 7,8,9,10,11,12) { $b = $rng.Borders.Item($i); $b.LineStyle = 1; $b.Weight = 2; $b.Color = $BD } }
function Set-Style($rng, [string]$s) {
    switch ($s) {
        'title' { $rng.Font.Name = $F; $rng.Font.Bold = $true; $rng.Font.Size = 11; $rng.Font.Color = $G }
        'th' { $rng.Interior.Color = $G; $rng.Font.Name = $F; $rng.Font.Bold = $true; $rng.Font.Size = 10; $rng.Font.Color = $WH; $rng.HorizontalAlignment = -4108; $rng.VerticalAlignment = -4108; $rng.WrapText = $true; Set-Border $rng }
        'grp' { $rng.Interior.Color = $G; $rng.Font.Name = $F; $rng.Font.Bold = $true; $rng.Font.Size = 10; $rng.Font.Color = $WH; $rng.HorizontalAlignment = -4108; $rng.VerticalAlignment = -4108; Set-Border $rng }
        'unit' { $rng.Font.Size = 9; $rng.Font.Color = $MU; $rng.HorizontalAlignment = -4108; Set-Border $rng }
        'z_s' { $rng.Interior.Color = $AMBLT; $rng.Font.Bold = $true; $rng.HorizontalAlignment = -4108; $rng.VerticalAlignment = -4108; Set-Border $rng }
        'z_m' { $rng.Interior.Color = $GLT; $rng.Font.Bold = $true; $rng.HorizontalAlignment = -4108; $rng.VerticalAlignment = -4108; Set-Border $rng }
        'z_e' { $rng.Interior.Color = $NEUT; $rng.Font.Bold = $true; $rng.HorizontalAlignment = -4108; $rng.VerticalAlignment = -4108; Set-Border $rng }
        'z_blue' { $rng.Font.Bold = $true; $rng.Font.Color = $BL; $rng.HorizontalAlignment = -4108 }
        'in' { $rng.Interior.Color = $BG; $rng.Font.Color = $BL; $rng.HorizontalAlignment = -4108; if ($rng.MergeCells -eq $true) { $rng.Cells.Item(1,1).MergeArea.Locked = $false } else { $rng.Locked = $false }; Set-Border $rng }
        'calc' { Set-Border $rng }
        'mat' { $rng.HorizontalAlignment = -4108; $rng.Font.Bold = $true; $rng.Font.Color = $G; Set-Border $rng }
        'border' { Set-Border $rng }
        'calc_c' { $rng.HorizontalAlignment = -4108; Set-Border $rng }
        'kt' { $rng.HorizontalAlignment = -4108; $rng.Font.Bold = $true; Set-Border $rng }
        'fs' { $rng.HorizontalAlignment = -4108; $rng.Font.Bold = $true; Set-Border $rng }
        'note' { $rng.Font.Size = 9; $rng.Font.Color = $MU }
        'w_title' { $rng.Font.Bold = $true; $rng.Font.Size = 12; $rng.Font.Color = $G; $rng.HorizontalAlignment = -4108 }
        'w_h1' { $rng.Interior.Color = $G; $rng.Font.Bold = $true; $rng.Font.Size = 11; $rng.Font.Color = $WH; $rng.VerticalAlignment = -4108; foreach ($i in 7,8,9,10) { $b = $rng.Borders.Item($i); $b.LineStyle = 1; $b.Weight = 2; $b.Color = 0 } }
        'b_title' { $rng.Font.Bold = $true; $rng.Font.Size = 10; $b = $rng.Borders.Item(9); $b.LineStyle = 1; $b.Weight = 2; $b.Color = 0 }
        'b_lab' { $rng.Font.Bold = $true }
        'b_item' { $rng.HorizontalAlignment = -4131 }
        'b_red' { $rng.Font.Color = $R; $rng.HorizontalAlignment = -4131 }
        'b_blue' { $rng.Font.Color = $BL; $rng.HorizontalAlignment = -4131 }
        'b_c' { $rng.HorizontalAlignment = -4108; foreach ($i in 7,8,9,10,11,12) { $b = $rng.Borders.Item($i); $b.LineStyle = 1; $b.Weight = 2; $b.Color = 0 } }
        'b_l' { $rng.HorizontalAlignment = -4131; foreach ($i in 7,8,9,10,11,12) { $b = $rng.Borders.Item($i); $b.LineStyle = 1; $b.Weight = 2; $b.Color = 0 } }
        'box' { foreach ($i in 7,8,9,10) { $b = $rng.Borders.Item($i); $b.LineStyle = 1; $b.Weight = 2; $b.Color = 0 } }
        'band' { $rng.Interior.Color = $BD }
        'small' { $rng.Font.Size = 8 }
        'wrap' { $rng.WrapText = $true; $rng.VerticalAlignment = -4108 }
        'w_h2' { $rng.Font.Bold = $true; $rng.Font.Italic = $true; $rng.IndentLevel = 1 }
        'w_h3' { $rng.Font.Bold = $true; $rng.IndentLevel = 2 }
        'w_txt' { $rng.IndentLevel = 2 }
        'w_note' { $rng.Font.Italic = $true; $rng.IndentLevel = 2 }
        'w_val' { $rng.Font.Bold = $true; $rng.HorizontalAlignment = -4152 }
        'w_unit' { $rng.HorizontalAlignment = -4131; $rng.IndentLevel = 1 }
        'w_ref' { $rng.Font.Italic = $true; $rng.Font.Size = 9; $rng.Font.Color = $MU }
        'w_kt' { $rng.Font.Bold = $true; $rng.HorizontalAlignment = -4108 }
        'note_b' { $rng.Font.Size = 9; $rng.Font.Color = $MU; Set-Border $rng }
        'note_wrap' { $rng.Font.Size = 9; $rng.Font.Color = $MU; $rng.WrapText = $true; $rng.VerticalAlignment = -4160 }
        'interp' { $rng.Interior.Color = $AMBLT; $rng.HorizontalAlignment = -4108; Set-Border $rng }
        'interp_note' { $rng.Interior.Color = $AMBLT; $rng.Font.Size = 9; $rng.Font.Color = $AMB; Set-Border $rng }
        default { }
    }
}
function Set-Header($ws, $h) {
    $m = @{ da = $h.da; ngay = $h.ngay; rev = $h.rev; nguoi = $h.nguoi }
    $ws.Rows.Item(1).RowHeight = 14; $ws.Rows.Item(2).RowHeight = 22; $ws.Rows.Item(3).RowHeight = 24; $ws.Rows.Item(4).RowHeight = 6
    $ws.Range($h.logo).Merge()
    $labels = @{ da = 'DỰ ÁN'; ngay = 'NGÀY LẬP'; rev = 'REV'; nguoi = 'NGƯỜI LẬP' }
    $forms = @{ da = '=DA_Ten'; ngay = '=BT_Ngay'; rev = '=TEXT(BT_Rev,"00")'; nguoi = '=BT_NguoiLap' }
    foreach ($k in 'da','ngay','rev','nguoi') {
        $c = $m[$k].Split(':'); $r1 = $ws.Range("$($c[0])1:$($c[1])1"); $r2 = $ws.Range("$($c[0])2:$($c[1])2")
        $r1.Merge(); $r2.Merge()
        Set-Text $r1.Cells.Item(1,1) $labels[$k]; Set-Form $r2.Cells.Item(1,1) $forms[$k]
        $r1.Font.Name = $HFSB; $r1.Font.Size = 8; $r1.Font.Color = $MU; $r1.VerticalAlignment = -4107; $r1.HorizontalAlignment = -4131; $r1.IndentLevel = 1
        $r2.Font.Name = $HF; $r2.Font.Size = 10; $r2.Font.Color = $BK; $r2.VerticalAlignment = -4108; $r2.HorizontalAlignment = -4131; $r2.IndentLevel = 1
    }
    $ws.Range("$($m.ngay.Split(':')[0])2").NumberFormat = 'dd/mm/yyyy'
    $bar = $ws.Range($h.bar); $bar.Merge(); Set-Form $bar.Cells.Item(1,1) '="BẢNG TÍNH   "&BT_Ma&" — "&BT_Ten'
    $bar.Interior.Color = $G; $bar.Font.Name = $HFSB; $bar.Font.Bold = $true; $bar.Font.Size = 11; $bar.Font.Color = $WH; $bar.VerticalAlignment = -4108; $bar.HorizontalAlignment = -4131; $bar.IndentLevel = 1
    $last = $h.bar.Split(':')[1] -replace '\d',''
    $all = $ws.Range("A1:$($last)3"); Set-Border $all
    $ws.Range("A1:$($last)2").Interior.Color = $WH
    $cell = $ws.Range($h.logo); $pad = 3
    $pic = $ws.Shapes.AddPicture($Logo, $false, $true, $cell.Left + $pad, $cell.Top + $pad, -1, -1)
    $pic.LockAspectRatio = -1
    $maxW = $cell.Width - 2*$pad; $maxH = $cell.Height - 2*$pad
    if ($pic.Width / $pic.Height -gt $maxW / $maxH) { $pic.Width = $maxW } else { $pic.Height = $maxH }
    $pic.Left = $cell.Left + ($cell.Width - $pic.Width)/2; $pic.Top = $cell.Top + ($cell.Height - $pic.Height)/2; $pic.Placement = 1
    $ps = $ws.PageSetup; $ps.LeftFooter = '&"Arial,Regular"&8&K888884D01 · Rev 00'; $ps.RightFooter = '&"Arial,Regular"&8&K888884Trang &P/&N'
}

$xl = New-Object -ComObject Excel.Application
$xl.Visible = $false; $xl.DisplayAlerts = $false; $xl.ScreenUpdating = $false
try {
    $wb = $xl.Workbooks.Add()
    $xl.Calculation = -4135
    $st = $wb.Styles.Item('Normal'); $st.Font.Name = $F; $st.Font.Size = 10; $st.Font.Color = $BK
    $names = @($spec.sheets)
    while ($wb.Worksheets.Count -lt $names.Count) { [void]$wb.Worksheets.Add([Type]::Missing, $wb.Worksheets.Item($wb.Worksheets.Count)) }
    for ($i = 0; $i -lt $names.Count; $i++) { $wb.Worksheets.Item($i+1).Name = $names[$i] }
    foreach ($p in $spec.widths.PSObject.Properties) { $ws = $wb.Worksheets.Item($p.Name); foreach ($c in $p.Value.PSObject.Properties) { $ws.Columns.Item($c.Name).ColumnWidth = [double]$c.Value } }
    $n = 0
    foreach ($o in $spec.ops) {
        $n++
        try {
            if ($o.sh) { $ws = $wb.Worksheets.Item($o.sh) }
            switch ($o.o) {
                'set' {
                    $rng = $ws.Range($o.a); $v = $o.v
                    if ($v -is [string]) {
                        if ($v -eq '=TODAYDATE') { Set-Num $rng ([double]$spec.today) }
                        elseif ($v -eq '=USERNAME') { Set-Text $rng $env:USERNAME }
                        elseif ($v.StartsWith('=')) { Set-Form $rng $v }
                        elseif ($v.Contains('_{')) {
                            # chỉ số dưới: "h_{0}" → h₀ (ghi chữ thường rồi đặt Subscript cho từng đoạn)
                            $plain = ''; $subs = @(); $i = 0
                            while ($i -lt $v.Length) {
                                if ($v.Substring($i).StartsWith('_{')) { $j = $v.IndexOf('}', $i); $seg = $v.Substring($i + 2, $j - $i - 2); $subs += ,@(($plain.Length + 1), $seg.Length); $plain += $seg; $i = $j + 1 }
                                else { $plain += $v[$i]; $i++ }
                            }
                            Set-Text $rng $plain
                        }
                        elseif ($v -ne '') { Set-Text $rng $v }
                    } elseif ($null -ne $v) { Set-Num $rng ([double]$v) }
                    if ($o.nf) { $rng.NumberFormat = [string]$o.nf }
                    if ($o.s) { Set-Style $rng ([string]$o.s) }
                    if ($v -is [string] -and -not $v.StartsWith('=') -and $v.Contains('_{')) {
                        $c1 = $rng.Cells.Item(1, 1); foreach ($p in $subs) { $c1.Characters([int]$p[0], [int]$p[1]).Font.Subscript = $true }
                    }
                }
                'block' {
                    $rows = @($o.rows); $nr = $rows.Count; $nc = @($rows[0]).Count
                    $arr = New-Object 'object[,]' $nr, $nc
                    for ($i = 0; $i -lt $nr; $i++) { $row = @($rows[$i]); for ($j = 0; $j -lt $nc; $j++) {
                        $v = $row[$j]
                        if ($v -is [string]) { if ($v -ne '') { $arr[$i,$j] = [string]$v } }
                        elseif ($null -ne $v) { $arr[$i,$j] = [double]$v } } }
                    $rng = $ws.Range($o.a).Resize($nr, $nc); $rng.Value2 = $arr
                    if ($o.s) { Set-Style $rng ([string]$o.s) }
                }
                'fill' { Set-Form $ws.Range($o.a) ([string]$o.f) }
                'style' { Set-Style $ws.Range($o.a) ([string]$o.s) }
                'nf' { $ws.Range($o.a).NumberFormat = [string]$o.nf }
                'merge' { $ws.Range($o.a).Merge() }
                'width' { $ws.Columns.Item([string]$o.col).ColumnWidth = [double]$o.w }
                'name' { [void]$wb.Names.Add([string]$o.n, [string]$o.ref) }
                'valid' { $deferred += ,$o }
                'group' { [void]$ws.Range("$($o.cols)").EntireColumn.Group() }
                'bottomline' { $b = $ws.Range($o.a).Borders.Item(9); $b.LineStyle = 1; $b.Weight = -4138; $b.Color = $MU }
                'rowh' { $ws.Rows.Item([int]$o.row).RowHeight = [double]$o.h }
                'insertcol' { $ws.Columns.Item([string]$o.col).Insert() | Out-Null }
                'freeze' { $ws.Activate(); $xl.ActiveWindow.FreezePanes = $false; $ws.Range($o.a).Select(); $xl.ActiveWindow.FreezePanes = $true }
                'header' { Set-Header $ws $o }
                'cf_kt' {
                    $rng = $ws.Range($o.a); $tl = $o.a.Split(':')[0] -replace '\$',''
                    $c1 = $rng.FormatConditions.Add(2, 0, "=$tl=""Not OK"""); $c1.Interior.Color = $ERRLT; $c1.Font.Color = $R
                    $c2 = $rng.FormatConditions.Add(2, 0, "=$tl=""OK"""); $c2.Interior.Color = $GLT; $c2.Font.Color = $G
                    $c3 = $rng.FormatConditions.Add(2, 0, "=OR($tl=""CÓ GHI ĐÈ"",$tl=""OK, FS thấp"",$tl=""KIỂM LẠI"")"); $c3.Interior.Color = $AMBLT; $c3.Font.Color = $AMB
                }
                'cf_fs' { }
                'cf_ok' {
                    $rng = $ws.Range($o.a); $tl = $o.a.Split(':')[0] -replace '\$',''
                    $c1 = $rng.FormatConditions.Add(2, 0, "=$tl=""Not OK"""); $c1.Interior.Color = $ERRLT; $c1.Font.Color = $R; $c1.Font.Bold = $true
                    $c2 = $rng.FormatConditions.Add(2, 0, "=$tl=""OK"""); $c2.Interior.Color = $GLT; $c2.Font.Color = $G; $c2.Font.Bold = $true
                    $c3 = $rng.FormatConditions.Add(2, 0, "=$tl=""KIỂM LẠI"""); $c3.Interior.Color = $AMBLT; $c3.Font.Color = $AMB
                }
                default { throw "op lạ: $($o.o)" }
            }
        } catch { throw "Lỗi ở op #$n ($($o.o) $($o.sh) $($o.a)): $($_.Exception.Message)" }
    }
    foreach ($o in $deferred) { $v = $wb.Worksheets.Item($o.sh).Range($o.a).Validation; $v.Delete(); $v.Add(3, 1, 1, [string]$o.lst); $v.InCellDropdown = $true }
    # Hoàn thiện từng sheet
    foreach ($s in $wb.Worksheets) { $s.Activate(); $xl.ActiveWindow.DisplayGridlines = ($s.Name -like 'BEAM FORCES*' -or $s.Name -like 'FRAME*' -or $s.Name -eq 'LocNoiLuc') }
    $td = $wb.Worksheets.Item('TinhDam')
    $r0 = [int]$spec.r0; $td.Rows.Item($r0-3).RowHeight = 18; $td.Rows.Item($r0-2).RowHeight = 40
    $lastRow = [int]$spec.r1; $lc = [string]$spec.lastcol
    [void]$td.Range("A$($r0-1):$lc$lastRow").Columns.AutoFit()
    for ($ci = 1; $ci -le $td.Range("A1:$($lc)1").Columns.Count; $ci++) { $col = $td.Columns.Item($ci); [double]$w = [double]$col.ColumnWidth + 1.5; if ($w -lt 5.0) { $w = 5.0 }; if ($w -gt 14.0) { $w = 14.0 }; Set-Width $col $w }
    $th = $wb.Worksheets.Item('THDL'); foreach ($c in 'B','C','D') { $th.Columns.Item($c).ColumnWidth = 12 }
    [void]$td.Outline.ShowLevels(0, 1)
    $ps = $td.PageSetup; $ps.Orientation = 2; $ps.PaperSize = 8; $ps.PrintTitleRows = ('$' + ($r0-3) + ':$' + ($r0-1)); $ps.PrintTitleColumns = '$A:$F'
    foreach ($nm in '00_ThongTin','THDL') { $p2 = $wb.Worksheets.Item($nm).PageSetup; $p2.PrintTitleRows = '$1:$4'; $p2.PaperSize = 9; $p2.Zoom = $false; $p2.FitToPagesWide = 1; $p2.FitToPagesTall = $false }
    $tmw = $wb.Worksheets.Item('TM_Dam'); $tml = $tmw.UsedRange.Row + $tmw.UsedRange.Rows.Count - 1; $p4 = $tmw.PageSetup; $p4.PrintTitleRows = '$1:$7'; $p4.PrintArea = ('$B$1:$F$' + $tml); $p4.PaperSize = 9; $p4.Zoom = $false; $p4.FitToPagesWide = 1; $p4.FitToPagesTall = $false
    $p3 = $wb.Worksheets.Item('TM_Bang').PageSetup; $p3.PrintTitleRows = '$15:$17'; $p3.Orientation = 2; $p3.PaperSize = 9; $p3.LeftMargin = $xl.CentimetersToPoints(0.8); $p3.RightMargin = $xl.CentimetersToPoints(0.8); $p3.TopMargin = $xl.CentimetersToPoints(1.0); $p3.BottomMargin = $xl.CentimetersToPoints(1.2); $p3.CenterHorizontally = $true; $p3.Zoom = $false; $p3.FitToPagesWide = 1; $p3.FitToPagesTall = $false
    $wb.Worksheets.Item('BEAM FORCES').Columns.Item('A:J').AutoFit() | Out-Null
    $xl.Calculation = -4105; $xl.CalculateFull()
    $wb.Worksheets.Item('TinhDam').Activate(); $td.Range('A1').Select()
    $xl.ScreenUpdating = $true
    if (Test-Path $Out) { throw "File đã tồn tại: $Out" }
    $wb.SaveAs($Out, 51)
    "Đã lưu: $Out ($n ops)"
    $wb.Close($false)
} catch { throw ("[sau op #$n] " + $_.Exception.Message + " @ " + $_.InvocationInfo.ScriptLineNumber + ": " + $_.InvocationInfo.Line.Trim()) } finally { $xl.Quit(); [void][Runtime.InteropServices.Marshal]::ReleaseComObject($xl); [GC]::Collect(); [GC]::WaitForPendingFinalizers() }
