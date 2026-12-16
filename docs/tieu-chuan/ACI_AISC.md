# Thư viện tiêu chuẩn — bộ Mỹ (ACI, AISC, ASCE)

Tiêu chuẩn cơ sở cho bảng tính bộ Mỹ (sheet `DanhMuc_ACI_AISC` của danh mục bảng tính). Việc D-01 trong `PhanCong.md`. Cập nhật ngày 16/12/2026, người lập: Đức. Mục lục ba tiêu chuẩn chính đã đối chiếu với PDF.

> **File PDF và `.md` chỉ nằm trên máy, không đưa lên git** (bản quyền và dung lượng). Chép vào `docs/tieu-chuan/ACI/`, `docs/tieu-chuan/AISC/`, `docs/tieu-chuan/ASCE/`. Chỉ file mục lục này và `README.md` được đưa lên git.

## 1. Danh mục

| Số hiệu | Nội dung | Vai trò | PDF | Bản `.md` | File trên máy |
|---|---|---|---|---|---|
| ACI 318-19 | Building Code Requirements for Structural Concrete, kèm Commentary ACI 318R-19 | Chính: bê tông cốt thép | Có, 628 trang, có bookmark, **bản đơn vị Inch-Pound** | Chưa | `ACI/ACI 318-19 Building Code Requirements and Commentary for Structural Concrete.pdf` |
| AISC 360-22 | Specification for Structural Steel Buildings, kèm Commentary | Chính: kết cấu thép | Có, 780 trang, **bản quét, không có lớp chữ, không có bookmark** | Chưa | `AISC/AISC360-22.pdf` |
| ASCE/SEI 7-22 | Minimum Design Loads and Associated Criteria for Buildings and Other Structures, kèm Commentary | Chính: tải trọng, tổ hợp, kiểm tra tổng thể (quyết định D25) | Có, 1046 trang, có bookmark | Chưa | `ASCE/ASCE 7-22.pdf` |
| AISC Steel Construction Manual, 16th Ed. | Bảng tiết diện thép cán W, HSS… (Part 1) | Phụ: dữ liệu tiết diện cho 0003 (QD02 mục 3) | **Chưa** | — | — |
| Companion to the AISC Manual v16.0, Vol. 1 | Design Examples, bản "First Semester" (chương C, D, E, F…; trích, không đủ bộ) | Phụ: nguồn ca kiểm cho 5301–5303 (M01–M03) | Có, 180 trang, có lớp chữ | — | Thư viện công ty `AISC/design-examples-v160.pdf` |
| Companion to the AISC Manual v16.0, Vol. 2 | Design Tables: Table 4-A…4-H (cột HSS, ống nhồi bê tông), 6-A…6-J (W, HSS, ống chịu lực kết hợp), 10-A, 10-B | Phụ: tra đối chiếu cho 5301, 5303 | Có, 774 trang, có lớp chữ | — | Thư viện công ty `AISC/v16-0-vol-2-design-tables-aisc.pdf` |
| AISC Design Guide 1 | Base Connection Design for Steel Structures | Phụ: 5306 M06 | Chưa | — | — |
| ASTM A615/A615M | Deformed and plain carbon-steel bars for concrete reinforcement | Phụ: cấp cốt thép cho 0003 | Chưa | — | — |

Tiêu chuẩn và bản dùng cho từng bảng tính lấy theo cột "Tiêu chuẩn sử dụng" của sheet `DanhMuc_ACI_AISC`. Chưa chốt năm bản của AISC Design Guide 1 và ASTM A615: chốt khi làm 5306 và 0003.

## 2. Mục lục theo chương và bảng tính dùng

Cột "Bảng tính dùng" lấy từ sheet `DanhMuc_ACI_AISC` (bản P04, 16/12/2026). Mục lục chi tiết đến điều khoản của từng mã viết trong tài liệu phương pháp (G0) của mã đó, ví dụ D-02 cho 1201 B01.

### 2.1 ASCE/SEI 7-22

Đã đối chiếu với bookmark của file PDF ngày 16/12/2026. Trang là số trang của file PDF.

| Chương | Tên | Trang PDF | Bảng tính dùng |
|---|---|---|---|
| 1 | General | 62 | Chung |
| 2 | Combinations of Loads (§2.3 Strength Design tr. 68; §2.4 ASD tr. 69) | 68 | 6204 L04, 7205 A05 (danh mục chưa ghi điều khoản) |
| 3 | Dead Loads, Soil Loads, and Hydrostatic Pressure (§3.2 tr. 73) | 72 | 6201 L01, 6207 L07 |
| 4 | Live Loads | 74 | 6202 L02 |
| 5–10 | Flood, Tsunami, Snow, Rain, (9 để trống), Ice | 82–159 | Chưa dùng |
| 11 | Seismic Design Criteria (§11.4 Seismic Ground Motion Values tr. 167) | 160 | 6205 L05 |
| 12 | Seismic Design Requirements for Building Structures | 172 | 6205 L05, 7201–7204 (A01–A04) |
| | §12.2 Structural System Selection | 172 | 6205 L05 |
| | §12.3 Diaphragm Flexibility, Configuration Irregularities, and Redundancy | 179 | 7203 A03 |
| | §12.8.6 Displacement and Drift Determination | 187 | 7201 A01 |
| | §12.8.7 P-Delta Effects | 188 | 7202 A02 |
| | §12.9 Linear Dynamic Analysis | 188 | 7204 A04 |
| | §12.12 Drift and Deformation | 194 | 7201 A01 |
| 13–23 | Nonstructural, vật liệu, nonbuilding, NLRHA, cách chấn, giảm chấn, SSI, phân loại đất nền (20), phổ theo địa điểm (21), bản đồ (22), tài liệu tham chiếu (23) | 206–317 | Chương 20, 21 tra khi làm 6205; còn lại chưa dùng |
| 26 | Wind Loads: General Requirements | 322 | 6203 L03 |
| 27 | Wind Loads on Buildings: MWFRS (Directional Procedure) | 342 | 6203 L03, 6208 L08 |
| 28–30 | MWFRS Envelope; Appurtenances and Other Structures; Components and Cladding | 354–411 | 6208 L08 |
| 31, 32 | Wind Tunnel Procedure; Tornado Loads | 412–457 | Chưa dùng |
| Phụ lục C | Serviceability Considerations | 462 | Tham khảo cho 7201 |
| Commentary | Chương C1–C32 | từ 542 | Tra giải thích |

### 2.2 ACI 318-19

Đã đối chiếu với bookmark của file PDF ngày 16/12/2026. Trang là số trang của file PDF (bản gồm cả Commentary đặt song song).

| Chương | Tên | Trang PDF | Bảng tính dùng |
|---|---|---|---|
| 1–3 | General; Notation and Terminology; Referenced Standards | 11–52 | Chung |
| 4–6 | Structural System Requirements; Loads; Structural Analysis | 53–90 | Chung, 7207 A07 |
| 7 | One-Way Slabs | 91 | 3201 S01 |
| 8 | Two-Way Slabs | 101 | 3201 S01, 3202 S02 |
| 9 | Beams | 129 | 1201 B01, 1204 B04, 8201 X01 |
| | §9.9 Deep beams | 154 | 1202 B02 |
| 10 | Columns | 157 | 2201 C01 |
| 11 | Walls | 167 | 2201 C01, 2202 C02, 8202 X02 |
| 12 | Diaphragms | 177 | Chưa dùng |
| 13 | Foundations | 193 | 4201 F01, 4202 F02, 4204 F04, 4207 F07, 8203 X03 |
| 14 | Plain Concrete | 205 | Chưa dùng |
| 15 | Beam-Column and Slab-Column Joints | 213 | 2203 C03 |
| 16 | Connections Between Members | 219 | |
| | §16.5 Brackets and corbels | 229 | 1203 B03 |
| 17 | Anchoring to Concrete | 235 | 5306 M06, 8205 X05 |
| 18 | Earthquake-Resistant Structures | 287 | Để bản sau (ghi chú 2202 trong danh mục) |
| 19 | Concrete: Design and Durability Requirements | 357 | Mọi bảng tính BTCT, 0003 |
| 20 | Steel Reinforcement Properties, Durability, & Embedments | 373 | Mọi bảng tính BTCT, 0003 |
| 21 | Strength Reduction Factors | 393 | Mọi bảng tính BTCT |
| 22 | Sectional Strength | 399 | |
| | §22.2–22.4 Design assumptions; Flexural strength; Axial strength or combined flexural and axial strength | 399–402 | 1201 B01, 2201 C01 |
| | §22.5 One-way shear strength | 403 | 1201 B01, móng |
| | §22.6 Two-way shear strength | 413 | 3202 S02, 4201 F01, 4202 F02, 4204 F04 |
| | §22.7 Torsional strength | 422 | 1201 B01 |
| | §22.8 Bearing | 430 | 5306 M06 |
| | §22.9 Shear friction | 432 | 1203 B03 |
| 23 | Strut-and-Tie Method | 437 | 1202 B02, 4202 F02 (nếu dùng STM) |
| 24 | Serviceability | 457 | |
| | §24.2 Deflections due to service-level gravity loads | 457 | 1201 B01, 3201 S01 |
| | §24.3 Distribution of flexural reinforcement in one-way slabs and beams | 462 | 1201 B01, 3201 S01, 8202 X02 |
| 25 | Reinforcement Details (§25.4 Development tr. 473; §25.5 Splices tr. 490; §25.7 Transverse reinforcement tr. 496) | 469 | Mọi bảng tính BTCT |
| 26, 27 | Construction Documents and Inspection; Strength Evaluation of Existing Structures | 517–568 | Chưa dùng |
| Phụ lục A | Design Verification Using Nonlinear Response History Analysis | 569 | Chưa dùng |
| Phụ lục B, C | Steel Reinforcement Information; Equivalence Between SI-Metric, MKS-Metric, and U.S. Customary Units of Nonhomogenous Equations | 583, 587 | 0003, quy đổi đơn vị |

### 2.3 AISC 360-22

Đã đối chiếu với trang mục lục in trong file PDF (đọc bằng ảnh vì PDF là bản quét) ngày 16/12/2026. **Trang PDF = trang in 16.1-N + 68** (đã thử ở trang in 16.1-1, 16.1-121, 16.1-283).

| Chương | Tên | Trang in 16.1- | Trang PDF | Bảng tính dùng |
|---|---|---|---|---|
| A | General Provisions (A3 Material) | 1 | 69 | Chung, 0003 |
| B | Design Requirements | 15 | 83 | 5301–5303 (M01–M03), 5307 M07 |
| | B4.1 Classification of Sections for Local Buckling | 19 | 87 | 5301–5303, 5307 |
| C | Design for Stability | 26 | 94 | 5301 M01, 5303 M03 |
| D | Design of Members for Tension | 32 | 100 | 5301 M01 |
| E | Design of Members for Compression | 38 | 106 | 5301 M01 |
| F | Design of Members for Flexure | 50 | 118 | 5302 M02 |
| G | Design of Members for Shear | 75 | 143 | 5302 M02 |
| H | Design of Members for Combined Forces and Torsion | 82 | 150 | 5303 M03 |
| I | Design of Composite Members | 89 | 157 | 5307 M07 |
| J | Design of Connections | 121 | 189 | 5304 M04, 5305 M05, 5306 M06 |
| | J8 Column Bases and Bearing on Concrete; J9 Anchor Rods and Embedments | 148, 149 | 216, 217 | 5306 M06 |
| K | Additional Requirements for HSS and Box-Section Connections | 157 | 225 | Chưa dùng |
| L | Design for Serviceability | 174 | 242 | 5302 M02, 5307 M07 |
| M, N | Fabrication and Erection; Quality Control and Quality Assurance | 176, 182 | 244, 250 | Chưa dùng |
| Phụ lục 1 | Design by Advanced Analysis | 195 | 263 | Chưa dùng |
| Phụ lục 2 | Design of Filled Composite Members (High Strength) | 202 | 270 | Chưa dùng |
| Phụ lục 3 | Fatigue | 204 | 272 | Chưa dùng |
| Phụ lục 4 | Structural Design for Fire Conditions | 230 | 298 | Chưa dùng |
| Phụ lục 5 | Evaluation of Existing Structures | 267 | 335 | Chưa dùng |
| Phụ lục 6 | Member Stability Bracing | 271 | 339 | 5301–5303 |
| Phụ lục 7 | Alternative Methods of Design for Stability | 279 | 347 | 5301 M01, 5303 M03 (nếu dùng phương pháp chiều dài tính toán) |
| Phụ lục 8 | Approximate Analysis (8.1 Approximate Second-Order Elastic Analysis) | 283 | 351 | 5303 M03 |
| Commentary | Commentary on the Specification | 287 | 355 | Tra giải thích |

Khác AISC 360-16: tính đọng nước (ponding) nay nằm ở B3.10, không còn là Phụ lục 2.

## 3. Nguồn

**Thư viện công ty:** `D:\cc1.vn\CC1_PhongThietKe-BIM - 2000_ThuVien-ThietKe\2010_TieuChuan-QuyChuan\2110_TieuChuan-QuyChuan\2114_TieuChuanMy` (thư mục con `ACI318`, `AISC`, `ASCE`, `AISI`, `AWS`, `FEMA`, `IBC`, `MBMA`, `decking`). Rà ngày 16/12/2026.

| Tài liệu | Bản trong repo (`docs/tieu-chuan/`) | Thư viện công ty |
|---|---|---|
| ACI 318-19 (Inch-Pound) | Có | Có, **trùng từng byte** (SHA-256) với bản trong repo |
| ACI 318M-19 (SI) | Không | Không. Bản SI mới nhất là ACI 318M-14 |
| ACI 318-25 | Không | Có. Bản mới hơn bản đã chốt (N-03) |
| AISC 360-22 | Có (bản quét) | Không. Có AISC 360-16 (có lớp chữ), 360-10, 360-05 |
| AISC Manual 16th | Không | Không. Có Manual 13th; `aisc-shapes-database-v15.0.xlsx`; Companion v15.1 (vol. 1, vol. 2) |
| Companion v16.0 (theo AISC 360-22) | Không | Có, thêm ngày 16/12/2026: vol. 1 bản "First Semester" (180 trang), vol. 2 Design Tables (774 trang). **Không có bảng tính chất tiết diện** (Part 1 của Manual) |
| AISC Design Guide 1 | Không | Không |
| ASTM A615 | Không | Không |
| ASCE 7-22 | Có (149,5 MB) | Có (188 MB), **trùng từng byte** với bản trên Desktop; cùng số trang và bookmark với bản trong repo |

Ghi chú:

- Ba file PDF trong repo do Đức chép vào ngày 16/12/2026. **Chưa xác nhận nguồn mua, bản quyền.**
- ACI 318-19 là **bản Inch-Pound** (trang bìa ghi "Inch-Pound Units", ứng suất theo psi). ACI có bản SI riêng là ACI 318M-19.
- AISC 360-22 là bản quét: tìm chữ trong PDF không được; muốn có bản `.md` phải nhận dạng chữ (OCR).
- Companion v16.0 theo AISC 360-22: dùng được làm ca kiểm nguồn `doc_lap` cho M01–M03. Bản vol. 2 trong Downloads có tên tiền tố của một trang tải lại tài liệu Scribd, **không phải nguồn của AISC**: cần tải lại từ aisc.org trước khi ghi là nguồn hợp pháp.
- Bộ ví dụ AISC v15.1 và cơ sở dữ liệu tiết diện v15.0 viết theo AISC 360-16. Dùng làm ca kiểm cho bộ 360-22 thì phải kiểm điều khoản liên quan không đổi giữa hai bản.
- Trên máy Đức còn 4 file tiếng Việt `ASCE_7-22_…pdf` (trích dịch, không phải bản chính thức): chỉ để đọc hiểu, không làm căn cứ.
- Năm bản của ACI 318 và AISC 360 theo quyết định N-03 (15/12/2026); ASCE 7-22 theo quyết định D25.

## 4. Cách dùng

Giống bộ TCVN (`README.md` mục 3): **bản `.md` chỉ để tìm và định vị; số liệu, công thức phải đọc trên trang PDF.**

1. Tìm chương theo bảng tính ở mục 2.
2. Mở PDF đúng trang (bookmark của PDF hoặc cột "Trang PDF" ở mục 2). AISC 360-22 không có bookmark: dùng cột "Trang PDF" ở mục 2.3.
3. Ghi số điều khoản (ví dụ `ACI 318-19 §22.5.5.1`, `ASCE 7-22 §12.8.6`) vào tài liệu phương pháp và thuyết minh `TM_*`.

Đơn vị: tiêu chuẩn Mỹ dùng cả US customary và SI. Ca kiểm ghi đầu vào theo SI (QD03 mục 2); công thức thực nghiệm chỉ đúng với một hệ đơn vị (ví dụ √f'c) phải ghi rõ hệ đơn vị trong tài liệu phương pháp.

## 5. Việc còn lại

- [ ] Nhân chốt: dùng ACI 318-19 bản Inch-Pound đang có hay mua ACI 318M-19 (SI); thư viện công ty không có bản SI. Ca kiểm ghi đầu vào theo SI.
- [ ] Nhân xác nhận nguồn, bản quyền của ba file PDF.
- [ ] Bổ sung vào thư viện công ty: AISC Manual 16th hoặc AISC Shapes Database v16.0 (bảng tính chất tiết diện cho 0003; Companion v16.0 không có), AISC Design Guide 1, ASTM A615.
- [ ] Tải lại Companion v16.0 vol. 2 từ aisc.org thay bản đang có.
- [ ] Chuyển ASCE 7-22, ACI 318-19 sang `.md` bằng skill `pdf-sang-md`. AISC 360-22 cần OCR trước.
