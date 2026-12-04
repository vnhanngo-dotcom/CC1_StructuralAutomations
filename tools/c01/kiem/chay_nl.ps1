param([string]$File, [string]$Cases, [string]$OutJson, [int]$SoTinhCot = 3, [switch]$Show, [int]$SoExcel = -1, [int]$ThuDung = 0, [int]$Luong = 0)
# Kiểm bản 2: chép file sang bản tạm, dán tổ hợp vào NoiLuc, chạy ChayNL, đọc KetQua.
# Đưa thêm vài tổ hợp vào TinhCot (bản tạm) để so FS hai đường tính. Không sửa file gốc.
$ErrorActionPreference = 'Stop'
function Get-Bits($x) { if ($x -is [double]) { [BitConverter]::DoubleToInt64Bits($x) } else { $null } }
$cs = Get-Content -Raw -Encoding UTF8 $Cases | ConvertFrom-Json
$tmp = Join-Path ([IO.Path]::GetDirectoryName($OutJson)) ("kiem_" + [IO.Path]::GetFileName($File))
Copy-Item $File $tmp -Force
$xl = New-Object -ComObject Excel.Application
$xl.Visible = [bool]$Show; $xl.DisplayAlerts = $false
if ($Show) { $xl.WindowState = -4137 }
try {
    $wb = $xl.Workbooks.Open($tmp)
    $nl = $wb.Worksheets.Item('NoiLuc')
    $nl.Range('B9:G100000').ClearContents()
    $n = @($cs).Count
    $arr = New-Object 'object[,]' $n, 6
    for ($i = 0; $i -lt $n; $i++) { $c = $cs[$i]
        $arr[$i,0] = [string]$c.ten; $arr[$i,1] = [string]$c.vt; $arr[$i,2] = [string]$c.th
        $k3 = 3; foreach ($v in $c.P, $c.M2, $c.M3) { if ($null -eq $v) { } elseif ($v -is [string]) { $arr[$i,$k3] = $v } else { $arr[$i,$k3] = [double]$v }; $k3++ } }
    $nl.Range('B9').Resize($n, 6).Value2 = $arr
    $nl.Activate(); $nl.Range('B6').Select()
    $t = [DateTime]::Now
    $k = $xl.Run('ChayNL', $false, $SoExcel, $ThuDung, $Luong)
    $sec = ([DateTime]::Now - $t).TotalSeconds
    $kq = $wb.Worksheets.Item('KetQua').Range('A8').Resize($n, 20).Value2
    $res = @()
    for ($i = 1; $i -le $n; $i++) {
        $fsv = $kq[$i,19]; $mdv = $kq[$i,14]
        $res += [pscustomobject]@{ stt = $kq[$i,1]; m2s = $kq[$i,12]; m3s = $kq[$i,13]; beta = $kq[$i,15]; goc = $kq[$i,16]; fs = $fsv; fsx = (Get-Bits $fsv); kl = $kq[$i,20]; mdx = (Get-Bits $mdv) }
    }
    # cùng tổ hợp đưa vào TinhCot (bản gốc của bản 1) phải ra cùng FS
    $tc = $wb.Worksheets.Item('TinhCot'); $soTC = @()
    # bản tạm: đưa thông số cột của Report sang TinhCot (chỉ các ô nhập) để hai bên cùng một cột
    $rp0 = $wb.Worksheets.Item('Report')
    foreach ($a in 'D9','D10','D11','D12','D13','D14','E14','D15','E15','D16','D17','D18','E18','D19','E19','D20','D21','D22','E22','D23','D24','D25','D26') {
        $tc.Range($a).Value2 = $rp0.Range($a).Value2 }
    for ($i = 0; $i -lt [Math]::Min($SoTinhCot, $n); $i++) { $c = $cs[$i * 7 % $n]
        $wb.Names.Item('NL_N').RefersToRange.Value2 = -[double]$c.P
        $wb.Names.Item('NL_M33').RefersToRange.Value2 = [double]$c.M3
        $wb.Names.Item('NL_M22').RefersToRange.Value2 = [double]$c.M2
        $xl.Calculate()
        $soTC += [pscustomobject]@{ idx = ($i * 7 % $n); fs_tinhcot = $wb.Names.Item('KQ_FS').RefersToRange.Value2 }
    }
    $rp = $wb.Worksheets.Item('Report')
    $tom = @{ noiluc = $wb.Worksheets.Item("NoiLuc").Range("B6").Text; status = $rp.Range("B6").Text; fsmin = $rp.Range('D30').Text; th = $rp.Range('D31').Text; ket = $rp.Range('D36').Text
              tieude = @($rp.ChartObjects() | ForEach-Object { $_.Chart.ChartTitle.Text }) }
    [pscustomobject]@{ so = $k; giay = $sec; ketqua = $res; tinhcot = $soTC; report = $tom } | ConvertTo-Json -Depth 5 | Set-Content -Encoding UTF8 $OutJson
    "Đã chạy $k tổ hợp trong $([Math]::Round($sec,1)) s"
    $wb.Close($false)
} finally { $xl.Quit(); [void][Runtime.InteropServices.Marshal]::ReleaseComObject($xl); [GC]::Collect(); [GC]::WaitForPendingFinalizers() }
