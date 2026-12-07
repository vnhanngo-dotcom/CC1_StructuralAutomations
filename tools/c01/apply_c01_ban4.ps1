param([string]$Base, [string]$SpecPath, [string]$Vba, [string]$Out)
# Dựng bản 4 bằng cách vá lên file bản 3 (giữ nguyên mọi thứ anh đã chỉnh trên file):
#   - thay mã module C01_NhieuToHop bằng VBA bản 4 (gen_c01_nl.py ... ban4);
#   - ghi lại hai ô chữ đổi theo cách tính mới: NoiLuc!B7 và chân trang Report (lấy từ spec bản 4).
# Đường dẫn phải là đường dẫn đầy đủ. Cần bật "Trust access to the VBA project object model".
$ErrorActionPreference = 'Stop'
if (Test-Path $Out) { throw "Đã có $Out, xóa trước nếu muốn dựng lại." }
$spec = Get-Content -Raw -Encoding UTF8 $SpecPath | ConvertFrom-Json
$b7 = @($spec.ops | Where-Object { $_.o -eq 'set' -and $_.sh -eq 'NoiLuc' -and $_.a -eq 'B7' })
$foot = @($spec.ops | Where-Object { $_.o -eq 'foot' -and $_.sh -eq 'Report' -and ([string]$_.v).StartsWith('Cách tính như sheet TinhCot') })
if ($b7.Count -ne 1 -or $foot.Count -ne 1) { throw "Spec không có đúng một ô NoiLuc!B7 và một chân trang cách tính ở Report." }
Copy-Item $Base $Out
$xl = New-Object -ComObject Excel.Application
$xl.Visible = $false; $xl.DisplayAlerts = $false; $xl.AutomationSecurity = 3
try {
    $wb = $xl.Workbooks.Open($Out)
    $cm = $wb.VBProject.VBComponents.Item('C01_NhieuToHop').CodeModule
    $cm.DeleteLines(1, $cm.CountOfLines)
    $cm.AddFromString([IO.File]::ReadAllText($Vba))
    $wb.Worksheets.Item('NoiLuc').Range('B7').Value2 = [string]$b7[0].v
    $o = $foot[0].a.Split(':')[0]
    $cu = [string]$wb.Worksheets.Item('Report').Range($o).Value2
    if (-not $cu.StartsWith('Cách tính như sheet TinhCot')) { throw "Report!$o không phải chân trang cách tính: '$cu'" }
    $wb.Worksheets.Item('Report').Range($o).Value2 = [string]$foot[0].v
    $wb.Save()
    "Đã dựng: $Out (VBA $($cm.CountOfLines) dòng; NoiLuc!B7, Report!$o)"
    $wb.Close($false)
} finally { $xl.Quit(); [void][Runtime.InteropServices.Marshal]::ReleaseComObject($xl); [GC]::Collect(); [GC]::WaitForPendingFinalizers() }
