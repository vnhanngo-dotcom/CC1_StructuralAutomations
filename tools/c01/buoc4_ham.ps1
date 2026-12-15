# Hàm dùng chung cho Bước 4, Bước 5 của dung_rev05.ps1 (dot-source; dùng $wb, $xl và các hàm của dung_rev05.ps1).
$N_IN = 10379034; $F_IN = 16185592

function GhiCmt4($c, [string]$t) {
    if ($c.Comment) { $c.Comment.Delete() }
    $cm = $c.AddComment($t); $cm.Shape.TextFrame.Characters().Font.Size = 9; $cm.Shape.Width = 280
    $cm.Shape.Height = [double](16 * [Math]::Ceiling($t.Length / 52.0) + 6)
}
# chép định dạng không qua clipboard (Range.Copy(Destination)), rồi xóa nội dung, ghi chú, kiểm tra dữ liệu chép theo
# -Giu: giữ nội dung (công thức) đã có ở ô đích, chỉ lấy định dạng
function DanDD($src, $dst, [switch]$Giu) {
    if ($Giu) { $cu = @(foreach ($o in $dst.Cells) { $o.Formula }) }
    $h = $src.Rows.Count; $w = $src.Columns.Count
    if ($dst.Rows.Count -gt $h -or $dst.Columns.Count -gt $w) {
        for ($r = 0; $r -lt $dst.Rows.Count; $r += $h) { for ($c = 0; $c -lt $dst.Columns.Count; $c += $w) {
            [void]$src.Copy($dst.Cells.Item($r + 1, $c + 1)) } }
    } else { [void]$src.Copy($dst) }
    [void]$dst.ClearContents()
    # xóa ghi chú từng ô: Range.ClearComments() làm mất biểu đồ BD_0 ở Report (thử 07/12/2026)
    foreach ($o in $dst.Cells) { if ($o.Comment) { $o.Comment.Delete() } }
    if ($Giu) { $i = 0; foreach ($o in $dst.Cells) { if ($cu[$i] -ne '') { $o.Formula = $cu[$i] }; $i++ } }
    try { $dst.Validation.Delete() } catch {}
}
# chèn $so hàng ngay dưới hàng $sau, định dạng lấy từ các hàng $mau.. (trước khi chèn)
function ChenHang($ws, [int]$sau, [int]$mau, [int]$so = 1, [int]$soMau = 0) {
    if ($soMau -le 0) { $soMau = $so }
    [void]$ws.Range("$($sau + 1):$($sau + $so)").EntireRow.Insert(-4121)
    if ($mau -gt $sau) { $mau += $so }
    # chỉ chép ô A:H (chép cả hàng bằng Range.Copy(Destination) làm mất biểu đồ neo ở hàng đích, ví dụ BD_0 ở Report)
    DanDD ($ws.Range("A$($mau):H$($mau + $soMau - 1)")) ($ws.Range("A$($sau + 1):H$($sau + $so)"))
    for ($r = 0; $r -lt $so; $r++) { $ws.Rows.Item($sau + 1 + $r).RowHeight = $ws.Rows.Item($mau + ($r % $soMau)).RowHeight }
}
function DatO($ws, [int]$r, [string]$B, [string]$C, $D, [string]$E) {
    if ($B -ne '') { $ws.Cells.Item($r, 2).Value2 = $B }
    if ($C -ne '') { $ws.Cells.Item($r, 3).Value2 = $C }
    if ($null -ne $D) { if ($D -is [string] -and $D.StartsWith('=')) { $ws.Cells.Item($r, 4).Formula = $D } else { $ws.Cells.Item($r, 4).Formula = [Convert]::ToString($D, [Globalization.CultureInfo]::InvariantCulture) } }
    if ($E -ne '') { if ($E.StartsWith('=')) { $ws.Cells.Item($r, 5).Formula = $E } else { $ws.Cells.Item($r, 5).Value2 = $E } }
}
function DatTen([string]$ten, [string]$ref) {
    foreach ($n in @($wb.Names)) { if ($n.Name -eq $ten) { $n.Delete() } }
    [void]$wb.Names.Add($ten, $ref)
}
function Hang($ws, [string]$re, [int]$col = 2) { TimHang $ws $col $re 1 (Cuoi $ws) }
function KhongDat($rg) {
    $fc = $rg.FormatConditions.Add(1, 3, '="Not OK"'); $fc.Font.Color = 255; $fc.Font.Bold = $true
    $fc = $rg.FormatConditions.Add(2, [Type]::Missing, '=LEFT(' + $rg.Cells.Item(1, 1).Address(0, 0) + ',1)="⚠"'); $fc.Font.Color = 255; $fc.Font.Bold = $true
}
