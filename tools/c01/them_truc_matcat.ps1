param([string]$File)
# Biểu đồ mặt cắt cột (TinhCot, TinhCot_NL, Report):
#   - hai trục −L..L chia nấc chẵn s (50, 100, 150, 200, 250, 300, 400, 500 …), chọn theo tiết diện: mỗi nửa trục ≤ 3 nấc,
#     ưu tiên bước mà số mép tiết diện không sát nấc (khỏi đè chữ);
#   - trục X thêm số ±Cx/2, trục Y thêm số ±Cy/2 (vạch ngắn + nhãn) khi không trùng nấc; nhãn nằm cùng hàng / cột
#     với số của trục (X: dưới trục, Y: trái trục).
# Số liệu là công thức ở TT / TT_NL (AT17:AZ29); module C01_MatCat (matcat_truc.bas) đặt trục, gọi từ
# Worksheet_Calculate / Worksheet_Activate nên đổi tiết diện thì tự chia lại.
# File phải đang đóng. Cần bật "Trust access to the VBA project object model". Chạy lại nhiều lần được.
$ErrorActionPreference = 'Stop'
$bas = Join-Path (Split-Path -Parent $MyInvocation.MyCommand.Path) 'matcat_truc.bas'
$xl = New-Object -ComObject Excel.Application
$xl.Visible = $false; $xl.DisplayAlerts = $false; $xl.AutomationSecurity = 1
try {
    $wb = $xl.Workbooks.Open($File)
    # ---- số liệu ----
    $ten = @{ 'TT' = @('TD_Cx', 'TD_Cy'); 'TT_NL' = @('TD_Cx_Q', 'TD_Cy_Q') }
    $buoc = 50, 100, 150, 200, 250, 300, 400, 500, 600, 800, 1000, 1500
    foreach ($sn in 'TT', 'TT_NL') {
        $t = $wb.Worksheets.Item($sn); $cx = $ten[$sn][0]; $cy = $ten[$sn][1]
        [void]$t.Range('AT17:AZ37').ClearContents()
        $M = "MAX($cx,$cy)"
        $t.Range('AX17').Value2 = 'Bước'; $t.Range('AY17').Value2 = '≤ 3 nấc'; $t.Range('AZ17').Value2 = 'không sát mép'
        for ($i = 0; $i -lt $buoc.Count; $i++) {
            $r = 18 + $i; $s = "`$AX$r"
            $t.Range("AX$r").Value2 = [double]$buoc[$i]
            $t.Range("AY$r").Formula = "=CEILING(0.6*$M,$s)/$s<=3"
            $kc = { param($a) "MIN(MOD($a,$s),$s-MOD($a,$s))" }
            $dx = & $kc "$cx/2"; $dy = & $kc "$cy/2"
            $t.Range("AZ$r").Formula = "=AND(AY$r,NOT(AND($dx>0.5,$dx<0.35*$s)),NOT(AND($dy>0.5,$dy<0.35*$s)))"
        }
        $t.Range('AT17').Value2 = 'Nấc s'; $t.Range('AT18').Value2 = 'L trục'; $t.Range('AT19').Value2 = 'Mốc X'; $t.Range('AT22').Value2 = 'Mốc Y'
        $t.Range('AU17').Formula = '=IFERROR(INDEX($AX$18:$AX$29,MATCH(TRUE,$AZ$18:$AZ$29,0)),INDEX($AX$18:$AX$29,MATCH(TRUE,$AY$18:$AY$29,0)))'
        $t.Range('AU18').Formula = "=CEILING(0.6*$M,`$AU`$17)"
        $tr = { param($a) "MIN(MOD($a,`$AU`$17),`$AU`$17-MOD($a,`$AU`$17))<0.5" }   # trùng nấc
        $ox = & $tr "$cx/2"; $oy = & $tr "$cy/2"
        $t.Range('AU19').Formula = "=IF($ox,NA(),-$cx/2)"; $t.Range('AV19').Formula = "=IF($ox,NA(),-`$AU`$18)"
        $t.Range('AU20').Formula = "=IF($ox,NA(),$cx/2)";  $t.Range('AV20').Formula = "=IF($ox,NA(),-`$AU`$18)"
        $t.Range('AU22').Formula = "=IF($oy,NA(),-`$AU`$18)"; $t.Range('AV22').Formula = "=IF($oy,NA(),-$cy/2)"
        $t.Range('AU23').Formula = "=IF($oy,NA(),-`$AU`$18)"; $t.Range('AV23').Formula = "=IF($oy,NA(),$cy/2)"
        foreach ($r in 19, 20, 22, 23) { $t.Range("AW$r").Formula = '=0.03*$AU$18' }
    }
    $xl.CalculateFull()
    # ---- chuỗi Mốc X, Mốc Y ----
    foreach ($ws in $wb.Worksheets) {
        foreach ($co in $ws.ChartObjects()) {
            $c = $co.Chart
            if ($c.SeriesCollection().Count -lt 1) { continue }
            if ([string]$c.SeriesCollection(1).Formula -notmatch "^=SERIES\([^,]*,'?(TT|TT_NL)'?!\`$AU\`$2:") { continue }
            $sn = $Matches[1]
            for ($i = $c.SeriesCollection().Count; $i -ge 1; $i--) {
                if ([string]$c.SeriesCollection($i).Formula -match '\$AU\$(19|2[0-9]|3[0-9])') { $c.SeriesCollection($i).Delete() }
            }
            $nLegend = $c.Legend.LegendEntries().Count
            $ax = $c.Axes(1)
            foreach ($k in @(@(19, 'X'), @(22, 'Y'))) {
                $r = $k[0]
                $s = $c.SeriesCollection().NewSeries()
                $s.Formula = "=SERIES(,$sn!`$AU`$$($r):`$AU`$$($r+1),$sn!`$AV`$$($r):`$AV`$$($r+1),$($c.SeriesCollection().Count))"
                $s.ChartType = -4169; $s.MarkerStyle = -4142
                $huong = if ($k[1] -eq 'X') { 1 } else { -4168 }          # xlY / xlX
                [void]$s.ErrorBar($huong, 1, -4114, "=$sn!`$AW`$$($r):`$AW`$$($r+1)", "=$sn!`$AW`$$($r):`$AW`$$($r+1)")
                $eb = $s.ErrorBars; $eb.EndStyle = 2
                $eb.Format.Line.Visible = -1; $eb.Format.Line.ForeColor.RGB = 4210752; $eb.Format.Line.Weight = [single]1
                $s.HasDataLabels = $true
                $dl = $s.DataLabels()
                $dl.ShowValue = ($k[1] -eq 'Y'); $dl.ShowCategoryName = ($k[1] -eq 'X')
                $dl.Position = if ($k[1] -eq 'X') { 1 } else { -4131 }    # dưới / trái: cùng hàng số của trục X, cùng cột số của trục Y
                $dl.NumberFormat = '0'
                $dl.Font.Size = 8; $dl.Font.Color = [int]$ax.TickLabels.Font.Color
            }
            if ($c.HasLegend) { for ($i = $c.Legend.LegendEntries().Count; $i -gt $nLegend; $i--) { $c.Legend.LegendEntries($i).Delete() } }
            foreach ($a in 1, 2) { $c.Axes($a).TickLabels.Font.Size = 8 }
            # khung vẽ vuông (cùng tỉ lệ X/Y)
            $pa = $c.PlotArea; $q = [Math]::Min([double]$pa.InsideWidth, [double]$pa.InsideHeight)
            $pa.InsideWidth = $q; $pa.InsideHeight = $q
        }
    }
    # ---- VBA ----
    $vp = $wb.VBProject
    foreach ($c in @($vp.VBComponents)) { if ($c.Name -eq 'C01_MatCat') { $vp.VBComponents.Remove($c) } }
    [void]$vp.VBComponents.Import($bas)
    foreach ($sn in 'TinhCot', 'TinhCot_NL', 'Report') {
        $ws = $wb.Worksheets.Item($sn)
        $cm = $vp.VBComponents.Item([string]$ws.CodeName).CodeModule
        foreach ($ev in 'Worksheet_Calculate', 'Worksheet_Activate') {
            $n = $cm.CountOfLines
            $txt = if ($n) { [string]$cm.Lines(1, $n) } else { '' }
            if ($txt -match "Sub $ev\(\)") {
                $dau = $cm.ProcBodyLine($ev, 0)
                $than = [string]$cm.Lines($dau, $cm.ProcCountLines($ev, 0))
                if ($than -notmatch 'CanTrucMatCat') { $cm.InsertLines($dau + 1, '    CanTrucMatCat Me') }
            } else {
                $cm.AddFromString("Private Sub $ev()`r`n    CanTrucMatCat Me`r`nEnd Sub")
            }
        }
        [void]$xl.Run('CanTrucMatCat', $ws)
        $t = if ($sn -eq 'TinhCot') { 'TT' } else { 'TT_NL' }
        $tt = $wb.Worksheets.Item($t)
        Write-Host "$sn ($($ws.CodeName)): nấc $($tt.Range('AU17').Text), L $($tt.Range('AU18').Text), mốc X $($tt.Range('AU20').Text), mốc Y $($tt.Range('AV23').Text)"
    }
    $wb.Save()
    $wb.Close($false)
} finally { $xl.Quit(); [void][Runtime.InteropServices.Marshal]::ReleaseComObject($xl) }
