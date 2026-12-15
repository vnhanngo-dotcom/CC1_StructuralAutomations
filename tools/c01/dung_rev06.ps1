param([string]$In, [string]$Out)
# Dựng CC1-TKB-CAL-S-Column-Rev06 từ Rev04, như bản Rev05 đã kiểm (Bước 1–4 của dung_rev05.ps1), rồi Bước 5. Đường dẫn đầy đủ.
#   powershell -ExecutionPolicy Bypass -File tools\c01\dung_rev06.ps1 -In <...\templates\CC1-TKB-CAL-S-Column-Rev04.xlsm> -Out <...\Column-Rev06.xlsm>
# (templates Rev05 chỉ mới qua Bước 1–2, không dùng làm đầu vào.)
# Bước 4 (buoc4_cotdai_cat.ps1): cốt đai, kiểm tra cấu tạo, V2/V3, kiểm tra chịu cắt, KetQua U:AA.
# Bước 5 (buoc5_rev06.ps1): sắp lại mục I, cmin theo điều kiện làm việc (Bảng 19), mục II. KIỂM TRA CẤU TẠO,
#   đánh số lại mục, Report III a) / b), hàng 3, hàng 5, bỏ hình trạng thái giới hạn ở TinhCot_NL.
# Bước 6 (buoc6_rev06.ps1): trục mặt cắt, chấm thép, đai magenta, kẻ ô, chiều cao hàng, ngắt trang theo mục, Report BĐTT 2 + 6 hình.
# Cần bật "Trust access to the VBA project object model".
$ErrorActionPreference = 'Stop'
$here = Split-Path -Parent $MyInvocation.MyCommand.Path
& powershell -NoProfile -ExecutionPolicy Bypass -File "$here\dung_rev05.ps1" -In $In -Out $Out -Buoc 0
if ($LASTEXITCODE) { throw 'Bước 1–4 lỗi' }
foreach ($b in 5, 6) {
    & powershell -NoProfile -ExecutionPolicy Bypass -File "$here\dung_rev05.ps1" -In $In -Out $Out -Buoc $b
    if ($LASTEXITCODE) { throw "Bước $b lỗi" }
}
