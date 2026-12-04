param([string]$Ban4, [string]$Out, [string]$Tang = 'Story')
# Nạp nội lực của bản 4 (NoiLuc B9:G..., gồm Tên cột, Station, Tổ hợp, P, M2, M3) vào bản 5 dạng bảng ETABS (A13...).
# Bản 4 không có cột tầng: trong cùng cột và tổ hợp, Station quay về (≤ Station trước) thì coi là sang tầng mới,
# đặt tên <Tang>1, <Tang>2... (chỉ để phân biệt khi đối chiếu, không phải tên tầng thật). Chạy ở tiến trình riêng sau apply_c01_ban5.ps1
# (ghi mảng lớn trong cùng tiến trình với các bước vá bị PowerShell COM hiểu sai kiểu).
$ErrorActionPreference = 'Stop'
$xl = New-Object -ComObject Excel.Application
$xl.Visible = $false; $xl.DisplayAlerts = $false; $xl.AutomationSecurity = 3; $xl.EnableEvents = $false
try {
    $b4 = $xl.Workbooks.Open($Ban4, 0, $true); $n4 = $b4.Worksheets.Item('NoiLuc')
    $last = $n4.Cells.Item($n4.Rows.Count, 2).End(-4162).Row; $n = $last - 8
    $old = $n4.Range("B9:G$last").Value2
    $b4.Close($false)
    $wb = $xl.Workbooks.Open($Out); $xl.Calculation = -4135; $nl = $wb.Worksheets.Item('NoiLuc')
    $d = New-Object 'object[,]' $n, 16
    $tg = 1; $kc = ''; $sc = -1e9
    for ($i = 1; $i -le $n; $i++) {
        $k = "$($old[$i,1])|$($old[$i,3])"; $st = [double]$old[$i,2]
        if ($k -ne $kc) { $tg = 1; $kc = $k } elseif ($st -le $sc) { $tg++ }
        $sc = $st
        $d[($i-1),0] = "$Tang$tg"; $d[($i-1),1] = $old[$i,1]; $d[($i-1),3] = $old[$i,3]; $d[($i-1),4] = 'Combination'
        $d[($i-1),6] = $old[$i,2]; $d[($i-1),7] = $old[$i,4]; $d[($i-1),11] = $old[$i,5]; $d[($i-1),12] = $old[$i,6]
    }
    $nl.Range('A13').Resize($n, 16).Value2 = $d
    $xl.Calculation = -4105
    $rp = $wb.Worksheets.Item('Report'); $rp.Activate()
    $wb.Save(); $wb.Close($false)
    "NoiLuc: nạp $n hàng (Story = $Tang + số thứ tự đoạn Station)"
} finally { $xl.Quit(); [void][Runtime.InteropServices.Marshal]::ReleaseComObject($xl); [GC]::Collect(); [GC]::WaitForPendingFinalizers() }
