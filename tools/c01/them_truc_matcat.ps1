param([string]$File)
# Biểu đồ mặt cắt cột (TinhCot, TinhCot_NL, Report): trục X hiện thêm vạch và số tại mép tiết diện (Cx = 300 → −150, 150),
# tự đổi theo tiết diện. Cách làm:
#   - TT / TT_NL: AU18 = L (nửa khoảng trục, làm tròn 100), AU19:AV20 = (∓Cx/2, −L) — công thức;
#   - chuỗi "Mốc X" trên biểu đồ: vạch ngắn (error bar) và nhãn giá trị X ở dưới trục;
#   - module C01_MatCat (matcat_truc.bas): CanTrucMatCat cố định hai trục −L..L, gọi từ Worksheet_Calculate/Activate.
# File phải đang đóng (mở bằng Excel ẩn). Cần bật "Trust access to the VBA project object model". Chạy lại nhiều lần được.
$ErrorActionPreference = 'Stop'
$bas = Join-Path (Split-Path -Parent $MyInvocation.MyCommand.Path) 'matcat_truc.bas'
$xl = New-Object -ComObject Excel.Application
$xl.Visible = $false; $xl.DisplayAlerts = $false; $xl.AutomationSecurity = 1
try {
    $wb = $xl.Workbooks.Open($File)
    # ---- số liệu ----
    $ten = @{ 'TT' = @('TD_Cx', 'TD_Cy'); 'TT_NL' = @('TD_Cx_Q', 'TD_Cy_Q') }
    foreach ($sn in 'TT', 'TT_NL') {
        $t = $wb.Worksheets.Item($sn); $cx = $ten[$sn][0]; $cy = $ten[$sn][1]
        [void]$t.Range('AU18:AV37').ClearContents()
        $t.Range('AT18').Value2 = 'L trục'; $t.Range('AT19').Value2 = 'Mốc X'
        $t.Range('AU18').Formula = "=CEILING(0.6*MAX($cx,$cy),100)"
        $t.Range('AU19').Formula = "=-$cx/2"; $t.Range('AV19').Formula = '=-$AU$18'
        $t.Range('AU20').Formula = "=$cx/2";  $t.Range('AV20').Formula = '=-$AU$18'
        $t.Range('AW19').Formula = '=0.03*$AU$18'; $t.Range('AW20').Formula = '=0.03*$AU$18'
    }
    # ---- chuỗi Mốc X ----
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
            $s = $c.SeriesCollection().NewSeries()
            $s.Formula = "=SERIES(,$sn!`$AU`$19:`$AU`$20,$sn!`$AV`$19:`$AV`$20,$($c.SeriesCollection().Count))"
            $s.ChartType = -4169; $s.MarkerStyle = -4142
            # vạch ngắn cắt trục X
            # độ dài vạch: AW19:AW20 = 3% của L (xlY, xlBoth, xlCustom)
            [void]$s.ErrorBar(1, 1, -4114, "=$sn!`$AW`$19:`$AW`$20", "=$sn!`$AW`$19:`$AW`$20")
            $eb = $s.ErrorBars; $eb.EndStyle = 2           # xlNoCap
            $eb.Format.Line.Visible = -1; $eb.Format.Line.ForeColor.RGB = 4210752; $eb.Format.Line.Weight = [single]1
            $s.HasDataLabels = $true
            $dl = $s.DataLabels(); $dl.ShowValue = $false; $dl.ShowCategoryName = $true; $dl.Position = 1   # dưới
            $dl.NumberFormat = '0'
            $dl.Font.Size = [single]$ax.TickLabels.Font.Size; $dl.Font.Color = [int]$ax.TickLabels.Font.Color
            if ($c.HasLegend) { for ($i = $c.Legend.LegendEntries().Count; $i -gt $nLegend; $i--) { $c.Legend.LegendEntries($i).Delete() } }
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
        $xl.Calculate()
        [void]$xl.Run('CanTrucMatCat', $ws)
        Write-Host "$sn ($($ws.CodeName)): đã gắn mốc X và CanTrucMatCat"
    }
    $wb.Save()
    $wb.Close($false)
} finally { $xl.Quit(); [void][Runtime.InteropServices.Marshal]::ReleaseComObject($xl) }
