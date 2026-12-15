param([string]$Ban4, [string]$Out, [string]$Tam)
# Dựng C01 bản 5 bằng cách vá bản 4 (giữ định dạng anh đã chỉnh). $Tam: thư mục tạm cho kế hoạch và mã VBA.
#   powershell -ExecutionPolicy Bypass -File tools\c01\dung_ban5.ps1 -Ban4 <...\CC1-TKB-CAL-S-Column-Rev03.xlsm> -Out <...\CC1-TKB-CAL-S-Column-Rev04.xlsm> -Tam <thư mục tạm>
# Đường dẫn đầy đủ. Cần bật "Trust access to the VBA project object model". Khoảng 3 phút.
$ErrorActionPreference = 'Stop'
$here = Split-Path -Parent $MyInvocation.MyCommand.Path
New-Item -ItemType Directory -Force $Tam | Out-Null
& python -I "$here\gen_c01_b5.py" "$Tam\spec_b5.json" "$Tam\c01_b5.bas" | Out-Null   # chỉ lấy mã VBA bản 5
& python -I "$here\ke_hoach_ban5.py" "$Tam\ke_hoach.json"
& python -I -c "import sys; sys.path.insert(0, sys.argv[1]); import vba_b5; open(sys.argv[2], 'w', encoding='ascii', newline='').write(vba_b5.tao_sheet_tcq(sys.argv[3]))" $here "$Tam\tcq_sheet.bas" ((Get-Content -Raw -Encoding UTF8 "$Tam\ke_hoach.json" | ConvertFrom-Json).sel)
foreach ($b in 1, 2, 3) {
    & powershell -NoProfile -ExecutionPolicy Bypass -File "$here\apply_c01_ban5.ps1" -Base $Ban4 -Plan "$Tam\ke_hoach.json" -Vba "$Tam\c01_b5.bas" -SheetVba "$Tam\tcq_sheet.bas" -Out $Out -Buoc $b
    if ($LASTEXITCODE) { throw "Bước $b lỗi" }
}
& powershell -NoProfile -ExecutionPolicy Bypass -File "$here\nap_noiluc_ban5.ps1" -Ban4 $Ban4 -Out $Out
# trục X biểu đồ mặt cắt hiện tọa độ mép tiết diện (±Cx/2)
& powershell -NoProfile -ExecutionPolicy Bypass -File "$here\them_truc_matcat.ps1" -File $Out
