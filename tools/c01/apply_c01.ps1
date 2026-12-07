param([string]$SpecPath, [string]$Out, [string]$Logo)
# Dựng bảng tính C01 bản cơ bản từ spec.json (gen_c01.py). Chỉ tạo file mới, không ghi đè.
$ErrorActionPreference = 'Stop'
$spec = Get-Content -Raw -Encoding UTF8 $SpecPath | ConvertFrom-Json

function Get-Bgr([string]$hex) { [Convert]::ToInt32($hex.Substring(1,2),16) + 256*[Convert]::ToInt32($hex.Substring(3,2),16) + 65536*[Convert]::ToInt32($hex.Substring(5,2),16) }
$G = Get-Bgr '#106B3C'; $GLT = Get-Bgr '#E8F5EE'; $BK = Get-Bgr '#3B3838'; $MU = Get-Bgr '#888884'; $BD = Get-Bgr '#E0E0DC'
$NEUT = Get-Bgr '#F0F0EE'; $BG = Get-Bgr '#F8F8F6'; $BL = Get-Bgr '#1A5F9E'; $AMB = Get-Bgr '#B8860B'; $AMBLT = Get-Bgr '#FFF6E5'
$R = Get-Bgr '#FF3100'; $ERRLT = Get-Bgr '#FDEAE6'; $WH = Get-Bgr '#FFFFFF'
$F = 'Arial'

function Set-Text($rng, [string]$t) { if ($t -match '^[\d\(\-\+\.=]') { $t = "'" + $t }; $rng.Value2 = $t }
function Set-Num($rng, [double]$x) { $rng.Value2 = $x }
function Set-Form($rng, [string]$f) { $rng.Formula = $f }
function Set-Border($rng, $col = $BD) { foreach ($i in 7,8,9,10,11,12) { $b = $rng.Borders.Item($i); $b.LineStyle = 1; $b.Weight = 2; $b.Color = $col } }
function Set-Style($rng, [string]$s) {
    switch ($s) {
        'title'   { $rng.Font.Bold = $true; $rng.Font.Size = 11; $rng.Font.Color = $G }
        'w_title' { $rng.Font.Bold = $true; $rng.Font.Size = 12; $rng.Font.Color = $G; $rng.HorizontalAlignment = -4108 }
        'w_h1'    { $rng.Interior.Color = $G; $rng.Font.Bold = $true; $rng.Font.Size = 10; $rng.Font.Color = $WH; $rng.VerticalAlignment = -4108; Set-Border $rng 0 }
        'th'      { $rng.Interior.Color = $NEUT; $rng.Font.Bold = $true; $rng.Font.Color = $BK; $rng.HorizontalAlignment = -4108; $rng.VerticalAlignment = -4108; $rng.WrapText = $true; Set-Border $rng 0 }
        'in'      { $rng.Interior.Color = $BG; $rng.Font.Color = $BL; $rng.HorizontalAlignment = -4108; $rng.Locked = $false; Set-Border $rng 0 }
        'in_l'    { $rng.Interior.Color = $BG; $rng.Font.Color = $BL; $rng.HorizontalAlignment = -4131; $rng.IndentLevel = 1; $rng.Locked = $false; Set-Border $rng 0 }
        'calc'    { $rng.HorizontalAlignment = -4108; Set-Border $rng 0 }
        'calc_c'  { $rng.HorizontalAlignment = -4108; Set-Border $rng }
        'b_l'     { $rng.HorizontalAlignment = -4131; $rng.WrapText = $true; $rng.VerticalAlignment = -4108; Set-Border $rng 0 }
        'b_c'     { $rng.HorizontalAlignment = -4108; Set-Border $rng 0 }
        'sym'     { $rng.HorizontalAlignment = -4152; $rng.Font.Italic = $true; Set-Border $rng 0 }
        'note'    { $rng.Font.Size = 9; $rng.Font.Color = $MU }
        'note_b'  { $rng.Font.Size = 8; $rng.Font.Color = $MU; $rng.WrapText = $true; $rng.VerticalAlignment = -4108; Set-Border $rng 0 }
        'b_title' { $rng.Font.Bold = $true; $rng.Font.Size = 10 }
        'fs'      { $rng.HorizontalAlignment = -4108; $rng.Font.Bold = $true; $rng.Font.Size = 11; Set-Border $rng 0 }
        'kt'      { $rng.HorizontalAlignment = -4108; $rng.Font.Bold = $true; Set-Border $rng 0 }
        'interp'  { $rng.Interior.Color = $AMBLT }
        'border'  { Set-Border $rng 0 }
        default   { }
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
        $r1.Font.Size = 8; $r1.Font.Color = $MU; $r1.VerticalAlignment = -4107; $r1.HorizontalAlignment = -4131; $r1.IndentLevel = 1
        $r2.Font.Size = 10; $r2.Font.Color = $BK; $r2.VerticalAlignment = -4108; $r2.HorizontalAlignment = -4131; $r2.IndentLevel = 1
    }
    $ws.Range("$($m.ngay.Split(':')[0])2").NumberFormat = 'dd/mm/yyyy'
    $bar = $ws.Range($h.bar); $bar.Merge(); Set-Form $bar.Cells.Item(1,1) '="BẢNG TÍNH   "&BT_Ma&" — "&BT_Ten'
    $bar.Interior.Color = $G; $bar.Font.Bold = $true; $bar.Font.Size = 11; $bar.Font.Color = $WH; $bar.VerticalAlignment = -4108; $bar.HorizontalAlignment = -4131; $bar.IndentLevel = 1
    $last = $h.bar.Split(':')[1] -replace '\d',''
    Set-Border ($ws.Range("A1:$($last)3"))
    $cell = $ws.Range($h.logo); $pad = 3
    $pic = $ws.Shapes.AddPicture($Logo, $false, $true, $cell.Left + $pad, $cell.Top + $pad, -1, -1)
    $pic.LockAspectRatio = -1
    $maxW = $cell.Width - 2*$pad; $maxH = $cell.Height - 2*$pad
    if ($pic.Width / $pic.Height -gt $maxW / $maxH) { $pic.Width = $maxW } else { $pic.Height = $maxH }
    $pic.Left = $cell.Left + ($cell.Width - $pic.Width)/2; $pic.Top = $cell.Top + ($cell.Height - $pic.Height)/2; $pic.Placement = 1
    $ps = $ws.PageSetup; $ps.LeftFooter = '&"Arial,Regular"&8&K888884C01 · Rev 00'; $ps.RightFooter = '&"Arial,Regular"&8&K888884Trang &P/&N'
    $ps.PrintTitleRows = '$1:$4'
}
function Add-Chart($ws, $o) {
    $a = $ws.Range($o.anchor)
    $sh = $ws.Shapes.AddChart2(240, -4169, $a.Left, $a.Top, $a.Width, $a.Height)
    $ch = $sh.Chart
    while ($ch.SeriesCollection().Count -gt 0) { $ch.SeriesCollection(1).Delete() }
    foreach ($s in $o.series) {
        $se = $ch.SeriesCollection().NewSeries()
        $se.Name = [string]$s.name; $se.XValues = [string]$s.x; $se.Values = [string]$s.y
        switch ($s.kind) {
            'line'  { $se.ChartType = 75; $se.Format.Line.ForeColor.RGB = $G; $se.Format.Line.Weight = 2 }
            'dash'  { $se.ChartType = 75; $se.Format.Line.ForeColor.RGB = $MU; $se.Format.Line.DashStyle = 4; $se.Format.Line.Weight = 1.25 }
            'point' { $se.ChartType = -4169; $se.MarkerStyle = 8; $se.MarkerSize = 8; $se.MarkerBackgroundColor = $R; $se.MarkerForegroundColor = $R }
            'bar'   { $se.ChartType = -4169; $se.MarkerStyle = 8; $se.MarkerSize = 5; $se.MarkerBackgroundColor = $BK; $se.MarkerForegroundColor = $BK }
        }
    }
    $ch.HasTitle = $true; $ch.ChartTitle.Text = [string]$o.title; $ch.ChartTitle.Format.TextFrame2.TextRange.Font.Size = 10
    $ch.HasLegend = $true; $ch.Legend.Position = -4107
    $ax = $ch.Axes(1); $ax.HasTitle = $true; $ax.AxisTitle.Text = [string]$o.xlab
    $ay = $ch.Axes(2); $ay.HasTitle = $true; $ay.AxisTitle.Text = [string]$o.ylab
    $ax.TickLabelPosition = -4134; $ay.TickLabelPosition = -4134
    $ch.ChartArea.Format.TextFrame2.TextRange.Font.Name = $F
    $sh.Placement = 2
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
    # tên vùng trước (công thức dùng tên)
    foreach ($o in $spec.ops) { if ($o.o -eq 'name') { [void]$wb.Names.Add([string]$o.n, [string]$o.ref) } }
    $n = 0; $deferred = @(); $charts = @(); $headers = @()
    foreach ($o in $spec.ops) {
        $n++
        try {
            if ($o.sh) { $ws = $wb.Worksheets.Item([string]$o.sh) }
            switch ($o.o) {
                'name' { }
                'set' {
                    $rng = $ws.Range($o.a); $v = $o.v
                    if ($v -is [string]) {
                        if ($v -eq '=TODAYDATE') { Set-Num $rng ([double]([DateTime]::Today.ToOADate())) }
                        elseif ($v -eq '=USERNAME') { Set-Text $rng $env:USERNAME }
                        elseif ($v.StartsWith('=')) { Set-Form $rng $v }
                        elseif ($v -ne '') { Set-Text $rng $v }
                    } elseif ($null -ne $v) { Set-Num $rng ([double]$v) }
                    if ($o.nf) { $rng.NumberFormat = [string]$o.nf }
                    if ($o.s) { Set-Style $rng ([string]$o.s) }
                }
                'block' {
                    $rows = @($o.rows); $nr = $rows.Count; $nc = @($rows[0]).Count
                    $arr = New-Object 'object[,]' $nr, $nc
                    for ($i = 0; $i -lt $nr; $i++) { $row = @($rows[$i]); for ($j = 0; $j -lt $nc; $j++) {
                        $v = $row[$j]; if ($v -is [string]) { if ($v -ne '') { $arr[$i,$j] = [string]$v } } elseif ($null -ne $v) { $arr[$i,$j] = [double]$v } } }
                    $rng = $ws.Range($o.a).Resize($nr, $nc); $rng.Value2 = $arr
                    if ($o.s) { Set-Style $rng ([string]$o.s) }
                }
                'fill'   { Set-Form $ws.Range($o.a) ([string]$o.f) }
                'style'  { Set-Style $ws.Range($o.a) ([string]$o.s) }
                'merge'  { $ws.Range($o.a).Merge() }
                'foot'   { $rg = $ws.Range($o.a); $rg.Merge(); Set-Text $rg.Cells.Item(1,1) ([string]$o.v); $rg.WrapText = $true; $rg.VerticalAlignment = -4160; $rg.Font.Size = 8; $rg.Font.Color = $MU; $rg.RowHeight = 34 }
                'valid'  { $deferred += ,$o }
                'pbreak' { [void]$ws.HPageBreaks.Add($ws.Range("A$([int]$o.row)")) }
                'header' { $headers += ,$o }
                'chart'  { $charts += ,$o }
                'cf_ok' {
                    $rng = $ws.Range($o.a); $tl = $o.a.Split(':')[0] -replace '\$',''
                    $c1 = $rng.FormatConditions.Add(2, 0, "=$tl=""Not OK"""); $c1.Interior.Color = $ERRLT; $c1.Font.Color = $R
                    $c2 = $rng.FormatConditions.Add(2, 0, "=$tl=""OK"""); $c2.Interior.Color = $GLT; $c2.Font.Color = $G
                    $c3 = $rng.FormatConditions.Add(2, 0, "=$tl=""KIỂM LẠI"""); $c3.Interior.Color = $AMBLT; $c3.Font.Color = $AMB
                }
                default { throw "op lạ: $($o.o)" }
            }
        } catch { throw "Lỗi ở op #$n ($($o.o) $($o.sh) $($o.a) $($o.n)): $($_.Exception.Message)" }
        if ($n % 2000 -eq 0) { "  đã ghi $n ops" }
    }
    foreach ($o in $headers) { Set-Header ($wb.Worksheets.Item([string]$o.sh)) $o }
    foreach ($o in $deferred) { $v = $wb.Worksheets.Item([string]$o.sh).Range($o.a).Validation; $v.Delete(); $v.Add(3, 1, 1, [string]$o.lst); $v.InCellDropdown = $true }
    $xl.Calculation = -4105; $xl.CalculateFull()
    foreach ($o in $charts) { Add-Chart ($wb.Worksheets.Item([string]$o.sh)) $o }
    foreach ($s in $wb.Worksheets) { $s.Activate(); $xl.ActiveWindow.DisplayGridlines = ($s.Name -eq 'TT') }
    $tc = $wb.Worksheets.Item('TinhCot'); $ps = $tc.PageSetup
    $ps.PrintArea = [string]$spec.print.TinhCot; $ps.PaperSize = 9; $ps.Orientation = 1; $ps.Zoom = $false; $ps.FitToPagesWide = 1; $ps.FitToPagesTall = $false
    $ps.LeftMargin = $xl.CentimetersToPoints(1.5); $ps.RightMargin = $xl.CentimetersToPoints(1.0); $ps.CenterHorizontally = $true
    $tc.Activate(); $xl.ActiveWindow.FreezePanes = $false; $tc.Range('A5').Select(); $xl.ActiveWindow.FreezePanes = $true; $tc.Range('D9').Select()
    $wb.Worksheets.Item('TT').Tab.Color = $MU
    $xl.ScreenUpdating = $true
    if (Test-Path $Out) { throw "File đã tồn tại: $Out" }
    $wb.SaveAs($Out, 51)
    "Đã lưu: $Out ($n ops)"
    $wb.Close($false)
} catch { throw ("[op #$n] " + $_.Exception.Message) } finally { $xl.Quit(); [void][Runtime.InteropServices.Marshal]::ReleaseComObject($xl); [GC]::Collect(); [GC]::WaitForPendingFinalizers() }
