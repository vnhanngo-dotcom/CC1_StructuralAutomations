# Sinh file danh mục bảng tính: docs/XXX-CC1-XX-XX-SH-S-0001_DanhMucBangTinh.xlsx
# Chạy: python -P tools/danh_muc_bang_tinh.py <file xlsx ra> <logo png>
# Sửa danh mục: sửa mảng ITEMS bên dưới rồi chạy lại. Không sửa tay file xlsx.
import sys
from collections import Counter
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.drawing.image import Image
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.formatting.rule import FormulaRule

OUT, LOGO = sys.argv[1], sys.argv[2]
G, BK, MU, BD, NEU, GLT = "106B3C", "3B3838", "888884", "E0E0DC", "F0F0EE", "E8F5EE"
side = Side(style="thin", color=BD); box = Border(left=side, right=side, top=side, bottom=side)
fA = lambda **k: Font(name="Arial", size=10, color=BK, **k)
fill = lambda c: PatternFill("solid", fgColor=c)
wrap = Alignment(wrap_text=True, vertical="top")
TEN_FILE = "XXX-CC1-XX-XX-SH-S-0001_DanhMucBangTinh"
NGAY, REV = "16/12/2026", "P04"

NHOM = {"0": "Chung", "6": "Tải trọng", "7": "Kiểm tra tổng thể", "1": "Dầm", "2": "Cột, vách",
        "3": "Sàn", "4": "Móng, cọc", "5": "Kết cấu thép", "8": "Cấu kiện khác"}
BO = {"0": "Chung", "1": "TCVN", "2": "ACI / ASCE", "3": "AISC"}
NGUOI = {"1": "Huy", "2": "Đức", "3": "Đức"}
THU_TU = ["0", "6", "7", "1", "2", "3", "4", "5", "8"]  # thứ tự theo luồng thiết kế
DOT = ["Đợt 1", "Đợt 2", "Đợt 3", "v3"]

# (số, mã, mô tả file, tiêu chuẩn, nội dung, kiểm tra chính, đầu vào chính, đợt, giai đoạn, bản hiện có, ghi chú)
# Đợt 1 = kế hoạch đã chốt đến quý 2/2027; Đợt 2 = sau bản đầu; Đợt 3 = khi dự án cần; v3 = ngoài v2
ITEMS = [
 # ---- 0 Chung
 ("0001","—","CalcTemplate","—","Mẫu khởi tạo bảng tính","Header, 00_ThongTin theo ISO 19650, THDL, kiểu ô, ô nhập tay","—","Đợt 1","GĐ0","Chưa có","Mọi bảng tính tạo từ mẫu này"),
 ("0002","—","ComparisonTemplate","—","Mẫu đối chiếu công cụ ngoài","Nhập kết quả DCE, ETABS; tính chênh lệch; đánh cờ vượt dung sai","Kết quả hai bên","Đợt 1","GĐ2","Chưa có","Dùng cho cổng G3"),
 ("0003","—","MaterialLibrary","TCVN 5574:2018, ASTM A615, AISC Manual 16th","Thư viện vật liệu và tiết diện","Cấp bê tông, cốt thép (TCVN, ASTM), tiết diện thép cán W, HSS, I, H","—","Đợt 1","GĐ1","Chưa có","Huy phần TCVN, Đức phần Mỹ; dữ liệu chép vào từng bảng tính"),
 # ---- 6 Tải trọng
 ("6101","L01","DeadLoad","TCVN 2737:2023","Tĩnh tải","Lớp cấu tạo sàn, tường xây quy về tải phân bố, vách ngăn, thiết bị","Mặt cắt lớp cấu tạo, mặt bằng tường","Đợt 2","","Chưa có",""),
 ("6201","L01","DeadLoad","ASCE 7-22","Dead load","Superimposed dead load, partitions, equipment","Floor build-up, wall layout","Đợt 2","","Chưa có",""),
 ("6102","L02","LiveLoad","TCVN 2737:2023","Hoạt tải","Hoạt tải theo công năng, hệ số giảm hoạt tải theo diện tích, số tầng","Công năng từng phòng","Đợt 2","","Chưa có",""),
 ("6202","L02","LiveLoad","ASCE 7-22","Live load","Occupancy live load, live load reduction","Occupancy","Đợt 2","","Chưa có",""),
 ("6103","L03","WindLoad","TCVN 2737:2023, QCVN 02:2022/BXD","Tải trọng gió, thành phần tĩnh","Áp lực gió theo độ cao, dạng địa hình, hệ số khí động; tải gió từng tầng để gán vào ETABS","Vùng gió, địa hình, kích thước công trình, cao độ tầng","Đợt 2","","Chưa có","Ưu tiên cao trong đợt 2"),
 ("6203","L03","WindLoad","ASCE 7-22 Ch.26–27","Wind load (MWFRS)","Velocity pressure, gust effect factor, Cp; story wind forces","Basic wind speed, exposure, geometry","Đợt 2","","Chưa có",""),
 ("6104","L04","LoadCombination","TCVN 2737:2023","Tổ hợp tải trọng","Hệ số tin cậy, hệ số tổ hợp; danh sách tổ hợp cơ bản, đặc biệt; đối chiếu tổng tải với phản lực đáy","Các trường hợp tải ETABS","Đợt 1","GĐ3","Bản nháp (templates/_nhap)","Trước đây đánh số 0101"),
 ("6204","L04","LoadCombination","ASCE 7-22 §2.3, §2.4","Load combinations","Strength (LRFD) and service combinations","Load cases","Đợt 2","","Chưa có","Trước đây đánh số 0201"),
 ("6105","L05","Seismic","TCVN 9386-1:2025","Tải trọng động đất","Phổ thiết kế, hệ số ứng xử q, lực cắt đáy theo phương pháp tĩnh lực ngang tương đương, phân phối theo tầng","Gia tốc nền, loại đất nền, chu kỳ, khối lượng tầng","Đợt 2","","Chưa có","Ưu tiên cao trong đợt 2"),
 ("6205","L05","Seismic","ASCE 7-22 Ch.11–12","Seismic load","Design spectrum, R, Cd, Ω0, ELF base shear, vertical distribution","Ss, S1, site class, period, story weights","Đợt 2","","Chưa có",""),
 ("6106","L06","DynamicWind","TCVN 2737:2023","Tải trọng gió, thành phần động","Tần số dao động riêng, thành phần động theo các dạng dao động","Chu kỳ, dạng dao động, khối lượng tầng từ ETABS","Đợt 2","","Chưa có","Bộ Mỹ đã gồm trong 6203"),
 ("6107","L07","SoilWaterPressure","TCVN 2737:2023","Áp lực đất, áp lực nước","Áp lực đất tĩnh, chủ động; áp lực nước ngầm; phụ tải mặt đất","Chỉ tiêu đất, mực nước ngầm, chiều sâu hầm","Đợt 2","","Chưa có","Dùng cho tường tầng hầm, tường chắn, bể"),
 ("6108","L08","RoofCladdingWind","TCVN 2737:2023","Gió lên mái, bao che","Hệ số áp lực mái dốc một, hai phía, mái vòm, mái bằng, mái bốn phía, mái che; tường chắn mái, biển quảng cáo; tải gió lên xà gồ, tôn","Vùng gió, địa hình, hình dạng mái, độ dốc","Đợt 2","","Chưa có","Nhà công nghiệp khung thép (thêm 16/12/2026, đối chiếu DCE)"),
 ("6208","L08","RoofCladdingWind","ASCE 7-22 Ch.27–30","Wind on roofs, components and cladding","GCp for gable, monoslope, hip roofs; parapets; canopies; signs","Wind speed, exposure, roof geometry","Đợt 3","","Chưa có",""),
 ("6207","L07","SoilWaterPressure","ASCE 7-22 §3.2","Soil and hydrostatic pressure","At-rest, active pressure; groundwater; surcharge","Soil data, water table","Đợt 3","","Chưa có",""),
 # ---- 7 Kiểm tra tổng thể
 ("7101","A01","StoryDrift","TCVN 5574:2018, TCVN 9386-1:2025","Chuyển vị ngang","Chuyển vị đỉnh, chuyển vị lệch tầng do gió và động đất so với giới hạn","ETABS: Story Drifts, Joint Displacements","Đợt 2","","Chưa có",""),
 ("7201","A01","StoryDrift","ASCE 7-22 §12.8.6, §12.12","Story drift","Design story drift with Cd, Ie; allowable drift","ETABS: Story Drifts","Đợt 2","","Chưa có",""),
 ("7102","A02","PDeltaStability","TCVN 9386-1:2025","Hiệu ứng P-Delta, ổn định tổng thể","Hệ số độ nhạy θ từng tầng; khi nào phải kể P-Delta","ETABS: Story Forces, Story Drifts","Đợt 2","","Chưa có",""),
 ("7202","A02","PDeltaStability","ASCE 7-22 §12.8.7","P-Delta stability","Stability coefficient θ, θmax","ETABS: Story Forces, Story Drifts","Đợt 2","","Chưa có",""),
 ("7103","A03","Irregularity","TCVN 9386-1:2025","Tính đều đặn của kết cấu","Xoắn (chuyển vị lớn nhất / trung bình), tầng mềm, phân bố khối lượng, độ lệch tâm","ETABS: Diaphragm Max/Avg Drifts, Story Stiffness, Mass","Đợt 2","","Chưa có",""),
 ("7203","A03","Irregularity","ASCE 7-22 §12.3","Structural irregularity","Torsional, soft story, weight, geometric irregularities","ETABS: Diaphragm drifts, story stiffness","Đợt 2","","Chưa có",""),
 ("7104","A04","ModelCheck","TCVN 9386-1:2025","Kiểm tra kết quả mô hình","Chu kỳ dao động, khối lượng tham gia ≥ 90%, tổng tải so với phản lực chân cột, lực cắt đáy phổ so với tĩnh","ETABS: Modal Participating Mass Ratios, Base Reactions","Đợt 2","","Chưa có","Nên làm sớm: bắt lỗi mô hình trước khi tính cấu kiện"),
 ("7204","A04","ModelCheck","ASCE 7-22 §12.9","Model check","Modal mass ≥ 90%, base reactions vs. applied loads, RSA scaling to ELF","ETABS: Modal ratios, Base Reactions","Đợt 2","","Chưa có",""),
 ("7105","A05","OverturningSliding","TCVN 2737:2023, TCVN 9362:2026","Lật, trượt tổng thể","Hệ số an toàn chống lật, chống trượt của công trình","Phản lực đáy, tổng tải trọng","Đợt 3","","Chưa có",""),
 ("7205","A05","OverturningSliding","ASCE 7-22","Overturning and sliding","Global overturning and sliding factors","Base reactions","Đợt 3","","Chưa có",""),
 ("7106","A06","PeakAcceleration","TCVN 2737:2023","Gia tốc đỉnh do gió","Gia tốc dao động đỉnh so với ngưỡng tiện nghi","Chu kỳ, khối lượng, tải gió động","Đợt 3","","Chưa có","Nhà cao tầng"),
 ("7107","A07","PreliminarySizing","TCVN 5574:2018, TCVN 9386-1:2025","Sơ bộ tiết diện","Chọn sơ bộ dầm, cột, vách, sàn; tỷ số nén cột, vách","Diện truyền tải, số tầng, nhịp","Đợt 2","","Chưa có",""),
 ("7108","A08","IndustrialFrameDrift","TCVN 5575:2024, TCVN 2737:2023","Chuyển vị khung nhà công nghiệp","Chuyển vị ngang đỉnh cột, chuyển vị đứng kèo, chuyển vị ngang tại cao trình ray cầu trục so với giới hạn","SAP2000/ETABS: chuyển vị nút","Đợt 2","","Chưa có","Nhà công nghiệp khung thép (thêm 16/12/2026, đối chiếu DCE)"),
 ("7207","A07","PreliminarySizing","ACI 318-19","Preliminary sizing","Initial member sizes, minimum thickness, axial ratio","Tributary area, spans","Đợt 3","","Chưa có",""),
 # ---- 1 Dầm
 ("1101","B01","RCBeam","TCVN 5574:2018","Dầm bê tông cốt thép","Uốn, cắt, xoắn, bề rộng vết nứt, độ võng, cấu tạo thép","ETABS: Element Forces – Beams; kích thước, thép","Đợt 1","GĐ1–2","Beam-Rev12 (tag B01-TCVN-rev12)","Đã so sơ bộ với DCE 3 bộ số"),
 ("1201","B01","RCBeam","ACI 318-19","RC beam","Flexure, shear, torsion, deflection, crack control, detailing","ETABS: Element Forces – Beams","Đợt 1","GĐ1–2","Chưa có","Đức làm đầu tiên"),
 ("1102","B02","DeepBeamSTM","TCVN 5574:2018","Dầm cao, dầm chuyển","Mô hình thanh chống – thanh giằng, cốt thép phân bố","ETABS: nội lực dầm chuyển, phản lực cột đỡ","Đợt 3","","Chưa có","TCVN chưa có mục riêng: chọn phương pháp ở cổng G0"),
 ("1202","B02","DeepBeamSTM","ACI 318-19 Ch.23","Deep beam (strut-and-tie)","Strut, tie, nodal zone capacity, distributed reinforcement","Transfer forces","Đợt 3","","Chưa có",""),
 ("1103","B03","Corbel","TCVN 5574:2018","Console ngắn, vai cột","Nén cục bộ, cắt, cốt thép ngang","Phản lực dầm gối lên vai","Đợt 2","","Chưa có",""),
 ("1203","B03","Corbel","ACI 318-19 §16.5","Corbel, bracket","Shear friction, tension tie, bearing","Reaction at corbel","Đợt 2","","Chưa có",""),
 ("1104","B04","BeamOpening","TCVN 5574:2018","Dầm có lỗ mở","Cắt, uốn tại lỗ kỹ thuật; cốt thép gia cường quanh lỗ","Vị trí, kích thước lỗ; nội lực dầm","Đợt 2","","Chưa có","Hay gặp do ống kỹ thuật xuyên dầm"),
 ("1204","B04","BeamOpening","ACI 318-19","Beam with web opening","Shear and flexure at opening, reinforcement around opening","Opening size, beam forces","Đợt 3","","Chưa có",""),
 # ---- 2 Cột, vách
 ("2101","C01","RCColumnWall","TCVN 5574:2018","Cột, vách bê tông cốt thép","Nén uốn hai phương theo mô hình biến dạng phi tuyến, uốn dọc, cắt, cấu tạo","ETABS: Column Forces, Pier Forces","Đợt 1","GĐ1–2","Column-Rev06 (tag C01-TCVN-rev06)","Huy chọn phương án tính"),
 ("2201","C01","RCColumnWall","ACI 318-19","RC column, wall","Biaxial P-M interaction, slenderness, shear, detailing","ETABS: Column Forces, Pier Forces","Đợt 1","GĐ2–3","Chưa có",""),
 ("2102","C02","StructuralWall","TCVN 5574:2018, TCVN 9386-1:2025","Vách, lõi chịu cắt","Cắt trong mặt phẳng, vùng biên, cấu tạo kháng chấn","ETABS: Pier Forces, Spandrel Forces","Đợt 2","","Chưa có",""),
 ("2202","C02","StructuralWall","ACI 318-19 Ch.11","Structural wall","In-plane shear, axial-flexure, minimum reinforcement","ETABS: Pier Forces","Đợt 2","","Chưa có","Chi tiết kháng chấn ACI Ch.18 để v3"),
 ("2103","C03","BeamColumnJoint","TCVN 9386-1:2025, TCVN 5574:2018","Nút khung dầm – cột","Cắt trong nút, cốt đai trong nút, cột khỏe – dầm yếu","Nội lực dầm, cột tại nút","Đợt 2","","Chưa có",""),
 ("2203","C03","BeamColumnJoint","ACI 318-19 Ch.15","Beam-column joint","Joint shear, transverse reinforcement","Beam, column forces","Đợt 3","","Chưa có",""),
 # ---- 3 Sàn
 ("3101","S01","RCSlab","TCVN 5574:2018","Sàn có dầm","Bản kê bốn cạnh, bản dầm: uốn, nứt, võng","ETABS/SAFE: mô men dải; nhịp, chiều dày","Đợt 1","GĐ3","Chưa có",""),
 ("3201","S01","RCSlab","ACI 318-19 Ch.7–8","RC slab (one-way, two-way)","Flexure, deflection, minimum reinforcement","Strip moments","Đợt 1","GĐ4","Chưa có",""),
 ("3102","S02","FlatPlatePunching","TCVN 5574:2018","Sàn phẳng không dầm","Uốn theo dải, chọc thủng quanh cột, cốt thép chống chọc thủng, võng","SAFE/ETABS: mô men dải, phản lực cột","Đợt 2","","Chưa có",""),
 ("3202","S02","FlatPlatePunching","ACI 318-19 Ch.8, §22.6","Flat plate, punching shear","Two-way shear with unbalanced moment, shear reinforcement","Column reactions, unbalanced moments","Đợt 2","","Chưa có",""),
 ("3103","S03","CompositeDeckSlab","TCVN 5575:2024, TCVN 5574:2018","Sàn liên hợp tôn sàn","Tôn sàn khi thi công, bản liên hợp khi sử dụng: uốn, cắt dọc, võng; chốt hàn","Loại tôn sàn, nhịp, tải","Đợt 3","","Chưa có","Cần chốt tiêu chuẩn sàn liên hợp (TCVN chưa có mục riêng)"),
 # ---- 4 Móng, cọc
 ("4101","F01","Footing","TCVN 5574:2018, TCVN 9362:2026","Móng đơn, móng băng","Áp lực đáy móng, chọc thủng, uốn bản móng, cắt","ETABS: Joint Reactions; chỉ tiêu đất","Đợt 1","GĐ4","Chưa có",""),
 ("4201","F01","Footing","ACI 318-19 Ch.13","Isolated, strip footing","Bearing pressure, punching, one-way shear, flexure","Joint Reactions, allowable bearing","Đợt 1","GĐ4","Chưa có",""),
 ("4102","F02","PileCap","TCVN 5574:2018, TCVN 10304:2025","Đài cọc","Phản lực đầu cọc, chọc thủng do cột và cọc, uốn, cắt","ETABS: Joint Reactions; sơ đồ cọc","Đợt 1","GĐ4","Chưa có",""),
 ("4202","F02","PileCap","ACI 318-19 Ch.13","Pile cap","Pile reactions, punching, shear, flexure (or STM)","Joint Reactions, pile layout","Đợt 2","","Chưa có",""),
 ("4103","F03","PileCapacity","TCVN 10304:2025","Sức chịu tải cọc","Theo đất nền (chỉ tiêu cơ lý, SPT, CPT), theo vật liệu; cọc khoan nhồi, cọc ép","Hố khoan, thông số cọc","Đợt 1","GĐ4","Chưa có",""),
 ("4104","F04","MatFoundation","TCVN 5574:2018, TCVN 9362:2026","Móng bè","Áp lực đáy, chọc thủng, uốn theo dải","SAFE: phản lực, mô men dải","Đợt 2","","Chưa có",""),
 ("4204","F04","MatFoundation","ACI 318-19 Ch.13","Mat foundation","Bearing, punching, strip flexure","SAFE strip forces","Đợt 3","","Chưa có",""),
 ("4105","F05","Settlement","TCVN 9362:2026, TCVN 10304:2025","Lún nền, lún móng cọc","Lún móng nông (cộng lún từng lớp), lún khối móng quy ước của móng cọc","Hố khoan, tải đáy móng","Đợt 2","","Chưa có",""),
 ("4106","F06","LateralPile","TCVN 10304:2025","Cọc chịu tải ngang","Chuyển vị, góc xoay đầu cọc, mô men thân cọc","Lực ngang đầu cọc, chỉ tiêu đất","Đợt 2","","Chưa có",""),
 ("4107","F07","PileSection","TCVN 5574:2018, TCVN 10304:2025","Kết cấu thân cọc","Cốt thép cọc khoan nhồi theo chiều sâu; cọc đúc sẵn khi cẩu, dựng","Nội lực thân cọc (F06), thông số cọc","Đợt 2","","Chưa có",""),
 ("4207","F07","PileSection","ACI 318-19 Ch.13","Pile section design","Axial-flexure of pile section","Pile forces","Đợt 3","","Chưa có",""),
 # ---- 5 Kết cấu thép
 ("5301","M01","SteelTensionCompression","AISC 360-22 Ch.D, E","Steel tension, compression member","Yielding, rupture, flexural and torsional buckling","ETABS: steel frame forces","Đợt 1","GĐ4","Chưa có",""),
 ("5302","M02","SteelBeam","AISC 360-22 Ch.F, G","Steel beam","Flexure (yielding, LTB, local buckling), shear, deflection","ETABS: steel frame forces","Đợt 1","GĐ3–4","Chưa có","AISC làm đầu tiên"),
 ("5303","M03","SteelBeamColumn","AISC 360-22 Ch.H","Steel beam-column","Combined axial and flexure interaction","ETABS: steel frame forces","Đợt 1","GĐ4","Chưa có",""),
 ("5304","M04","BoltedConnection","AISC 360-22 Ch.J","Bolted connection","Bolt shear, tension, bearing, slip-critical, block shear","Connection forces","Đợt 2","","Chưa có",""),
 ("5305","M05","WeldedConnection","AISC 360-22 Ch.J","Welded connection","Fillet, groove weld strength","Connection forces","Đợt 2","","Chưa có",""),
 ("5306","M06","BasePlate","AISC 360-22, AISC DG1, ACI 318-19 Ch.17","Base plate, anchor rods","Concrete bearing, plate bending, anchor tension and shear, shear lug","Column base reactions","Đợt 2","","Chưa có",""),
 ("5307","M07","CompositeBeam","AISC 360-22 Ch.I","Composite steel beam","Shear studs, composite flexure, construction and service deflection","Beam forces, deck data","Đợt 3","","Chưa có",""),
 ("5101","M01","SteelTensionCompression","TCVN 5575:2024","Cấu kiện thép chịu kéo, nén","Bền, ổn định tổng thể, ổn định cục bộ","Nội lực ETABS","Đợt 2","","Chưa có","Nhà công nghiệp khung thép (thêm 16/12/2026, đối chiếu DCE)"),
 ("5102","M02","SteelBeam","TCVN 5575:2024","Dầm thép","Bền uốn, cắt, ổn định tổng thể, võng","Nội lực ETABS","Đợt 2","","Chưa có",""),
 ("5103","M03","SteelBeamColumn","TCVN 5575:2024","Cấu kiện thép nén uốn","Bền, ổn định trong và ngoài mặt phẳng","Nội lực ETABS","Đợt 2","","Chưa có",""),
 ("5104","M04","BoltedConnection","TCVN 5575:2024","Liên kết bu lông","Bu lông chịu cắt, kéo, ép mặt; bu lông cường độ cao; cắt khối","Nội lực tại liên kết","Đợt 3","","Chưa có",""),
 ("5105","M05","WeldedConnection","TCVN 5575:2024","Liên kết hàn","Đường hàn góc, hàn đối đầu","Nội lực tại liên kết","Đợt 3","","Chưa có",""),
 ("5106","M06","BasePlate","TCVN 5575:2024, TCVN 5574:2018","Chân cột thép, bu lông neo","Chân cột khớp, ngàm: ép mặt bê tông, uốn bản đế, sườn, bu lông neo chịu kéo, cắt, chốt chống cắt","Phản lực chân cột","Đợt 2","","Chưa có","Nhà công nghiệp khung thép (thêm 16/12/2026, đối chiếu DCE)"),
 ("5108","M08","MomentConnection","TCVN 5575:2024","Liên kết mô men","Dầm – cột, nách khung, đỉnh mái, nối dầm, nối cột: bu lông, bản mã, sườn, đường hàn","Nội lực tại nút khung","Đợt 2","","Chưa có","Nhà công nghiệp khung thép (thêm 16/12/2026, đối chiếu DCE)"),
 ("5109","M09","ShearConnection","TCVN 5575:2024","Liên kết chịu cắt","Dầm vào cánh cột, bụng cột, dầm phụ vào dầm chính: bu lông, bản mã, đường hàn","Phản lực đầu dầm","Đợt 3","","Chưa có",""),
 ("5110","M10","Purlin","TCVN 5575:2024","Xà gồ mái, xà gồ tường","Xà gồ C, Z: uốn hai phương, ổn định, võng; ty giằng xà gồ","Nhịp, bước xà gồ, tải mái, gió từ L08","Đợt 2","","Chưa có","Thép thành mỏng: cần chốt tiêu chuẩn tham chiếu"),
 ("5111","M11","CraneBeam","TCVN 5575:2024, TCVN 2737:2023","Dầm cầu trục","Tải cầu trục, bền, ổn định, võng, mỏi; vai cột đỡ dầm","Thông số cầu trục, nhịp","Đợt 3","","Chưa có",""),
 ("5112","M12","SteelTruss","TCVN 5575:2024","Giàn thép, nút giàn","Thanh giàn chịu kéo, nén; nút giàn: bản mã, đường hàn","Nội lực thanh giàn","Đợt 3","","Chưa có",""),
 ("5113","M13","Bracing","TCVN 5575:2024","Hệ giằng","Giằng mái, giằng cột: thanh thép tròn, cáp, thép góc; độ mảnh, lực căng trước","Lực gió đầu hồi, lực dọc nhà","Đợt 3","","Chưa có",""),
 ("5114","M14","SteelFireResistance","TCVN 5575:2024, QCVN 06:2022/BXD, EN 1993-1-2","Chịu lửa kết cấu thép","Hệ số tiết diện Am/V, nhiệt độ tới hạn, chiều dày lớp bảo vệ cho xà gồ, cột, dầm","Giới hạn chịu lửa yêu cầu, tiết diện","Đợt 3","","Chưa có","Cần chốt phương pháp tính chịu lửa"),
 # ---- 8 Cấu kiện khác
 ("8101","X01","RCStair","TCVN 5574:2018","Cầu thang bê tông cốt thép","Bản thang, bản chiếu nghỉ, dầm chiếu nghỉ: uốn, cắt, võng","Kích thước thang, tải","Đợt 2","","Chưa có",""),
 ("8201","X01","RCStair","ACI 318-19","RC stair","Flight and landing flexure, shear, deflection","Stair geometry, loads","Đợt 3","","Chưa có",""),
 ("8102","X02","BasementWall","TCVN 5574:2018","Tường tầng hầm","Uốn ngoài mặt phẳng do áp lực đất, nước; nứt","Áp lực từ 6107, cao độ sàn hầm","Đợt 2","","Chưa có",""),
 ("8202","X02","BasementWall","ACI 318-19 Ch.11","Basement wall","Out-of-plane flexure, shear, crack control","Lateral pressure, floor levels","Đợt 3","","Chưa có",""),
 ("8103","X03","RetainingWall","TCVN 9362:2026, TCVN 5574:2018","Tường chắn đất","Ổn định lật, trượt, sức chịu tải nền; kết cấu thân, bản đáy","Chỉ tiêu đất, chiều cao tường","Đợt 3","","Chưa có",""),
 ("8203","X03","RetainingWall","ACI 318-19","Retaining wall","Overturning, sliding, bearing; stem and footing design","Soil data, wall height","Đợt 3","","Chưa có",""),
 ("8104","X04","RCTank","TCVN 5574:2018","Bể chứa bê tông cốt thép","Uốn thành, đáy bể; bề rộng vết nứt giới hạn chặt","Kích thước bể, mực nước, áp lực đất","Đợt 3","","Chưa có","Bộ Mỹ dùng ACI 350: ngoài v2"),
 ("8205","X05","PostInstalledAnchor","ACI 318-19 Ch.17","Anchors in concrete","Steel, concrete breakout, pullout, pryout; post-installed rebar","Anchor forces, product data","Đợt 2","","Chưa có","TCVN không có mục riêng"),
]

# Kiểm dữ liệu: số không trùng, chữ số nhóm và bộ hợp lệ, mô tả đúng quy tắc
so = [i[0] for i in ITEMS]
assert len(so) == len(set(so)), "trùng số"
for i in ITEMS:
    assert len(i) == 11 and i[0][0] in NHOM and i[0][1] in BO and i[7] in DOT, i[0]
    assert len(i[2]) <= 30 and "-" not in i[2] and " " not in i[2], i[2]
ITEMS.sort(key=lambda i: (THU_TU.index(i[0][0]), i[0][2:], i[0][1]))


def ten_file(s, ma, mota, tc):
    """Tên file mẫu trong thư viện: <Mã>_<Bộ>_<MoTa>, ví dụ B01_TCVN_RCBeam. Bảng chung (mã —): <Số>_<MoTa>.
    Khi xuất cho dự án, công cụ tự động ghép tên ISO 19650: <DuAn>-CC1-<Khoi>-<Tang>-CA-S-<Số>_<MoTa>."""
    return f"{s}_{mota}" if ma == "—" else f"{ma}_{tc.split()[0]}_{mota}"


def header(ws, ten, ncol):
    last = ws.cell(1, ncol).column_letter
    ws.merge_cells("A1:A3")
    for c, (lab, val) in zip("BCDE", [("DỰ ÁN", "XXX — Thư viện bảng tính kết cấu"), ("NGÀY LẬP", NGAY), ("LẦN SỬA", REV), ("NGƯỜI LẬP", "Nhân")]):
        ws[f"{c}1"] = lab; ws[f"{c}1"].font = Font(name="Segoe UI", size=8, bold=True, color=MU)
        ws[f"{c}2"] = val; ws[f"{c}2"].font = Font(name="Segoe UI", size=10, color=BK)
    ws.merge_cells(f"B3:{last}3")
    ws["B3"] = f"DANH MỤC   {TEN_FILE} — {ten}"
    ws["B3"].font = Font(name="Segoe UI", size=11, bold=True, color="FFFFFF")
    for col in range(2, ncol + 1): ws.cell(3, col).fill = fill(G)
    for r in (1, 2, 3):
        for col in range(1, ncol + 1): ws.cell(r, col).border = box
    for r, h in ((1, 14), (2, 22), (3, 24), (4, 6)): ws.row_dimensions[r].height = h
    img = Image(LOGO); s = 52 / img.height; img.height, img.width = 52, img.width * s
    ws.add_image(img, "A1")
    ws.print_title_rows = "1:5"; ws.freeze_panes = "A6"
    ws.oddFooter.left.text = f"{TEN_FILE} · {REV}"; ws.oddFooter.right.text = "Trang &P/&N"
    ws.page_setup.orientation = "landscape"; ws.page_setup.paperSize = 9
    ws.page_setup.fitToWidth = 1; ws.page_setup.fitToHeight = 0; ws.sheet_properties.pageSetUpPr.fitToPage = True


def head_row(ws, cols):
    for i, c in enumerate(cols, 1):
        x = ws.cell(5, i, c); x.font = Font(name="Segoe UI", size=10, bold=True, color=BK); x.fill = fill(NEU); x.border = box; x.alignment = wrap


def table(ws, cols, rows, widths):
    head_row(ws, cols)
    for r, row in enumerate(rows, 6):
        for i, v in enumerate(row, 1):
            x = ws.cell(r, i, v); x.font = fA(); x.border = box; x.alignment = wrap
    for i, w in enumerate(widths, 1): ws.column_dimensions[ws.cell(5, i).column_letter].width = w
    ws.auto_filter.ref = f"A5:{ws.cell(5, len(cols)).column_letter}{5 + len(rows)}"
    return 5 + len(rows)


wb = Workbook()

# 00_ThongTin
ws = wb.active; ws.title = "00_ThongTin"
info = [("Mã dự án", "XXX", "Thay bằng mã dự án theo BEP khi dùng cho dự án"), ("Đơn vị thực hiện", "CC1", "Tổng công ty CC1 (Phòng Thiết kế BIM lập)"),
        ("Bộ môn", "S", "Kết cấu"), ("Loại tài liệu", "SH", "Bảng danh mục. Bảng tính dùng CA"),
        ("Tên tài liệu", "Danh mục bảng tính Excel — CC1 Structural Automation", ""), ("Trạng thái", "S0", "Đang làm"),
        ("Lần sửa", REV, "P01: 22 bảng tính. P02: đủ luồng thiết kế, thêm nhóm tải trọng, kiểm tra tổng thể, cấu kiện khác. P03: tách hai bảng TCVN và Mỹ, có cột tiêu chuẩn sử dụng"),
        ("Nguồn", "docs/KienTruc_CC1-StructuralAutomation.md, docs/quy-dinh/QD02_MaBangTinh_TieuChuan.md", ""),
        ("Cách sửa", "Sửa mảng ITEMS trong tools/danh_muc_bang_tinh.py rồi chạy lại", "Không sửa tay file này"),
        ("Ghi chú", "Mã loại SH, CA, bộ môn S, trạng thái và lần sửa theo quy ước phụ lục Anh của ISO 19650-2; cần đối chiếu bản phụ lục gốc", "")]
header(ws, "Thông tin", 5)
table(ws, ["Mục", "Giá trị", "Ghi chú"], info, [26, 60, 60, 14, 18])

# Hai bảng danh mục: TCVN (Huy) và Mỹ ACI/ASCE/AISC (Đức). Mục dùng chung (bộ 0) có ở cả hai bảng.
BANG = [("DanhMuc_TCVN", "Danh mục bảng tính — tiêu chuẩn Việt Nam (Huy)", ("0", "1")),
        ("DanhMuc_ACI_AISC", "Danh mục bảng tính — tiêu chuẩn Mỹ ACI, ASCE, AISC (Đức)", ("0", "2", "3"))]
COLS = ["STT", "Nhóm", "Tên file mẫu (thư viện)", "Số", "Mã", "Nội dung", "Tiêu chuẩn sử dụng", "Kiểm tra chính", "Đầu vào chính",
        "Phụ trách", "Đợt", "Giai đoạn", "Cổng", "Bản hiện có", "Ghi chú"]
END = {}
for name, title, bos in BANG:
    ws = wb.create_sheet(name)
    header(ws, title, len(COLS))
    data = []
    for (s, ma, mota, tc, nd, kt, dv, dot, gd, ban, gc) in ITEMS:
        if s[1] not in bos: continue
        if s in ("0001", "0002"): ng = "Huy"
        elif s[0] == "0": ng = "Huy, Đức"
        elif dot == "v3": ng = "—"
        else: ng = NGUOI[s[1]]
        data.append((len(data) + 1, NHOM[s[0]], ten_file(s, ma, mota, tc), s, ma, nd, tc, kt, dv, ng, dot, gd,
                     "Chưa" if ban == "Chưa có" else "Xem ghi chú", ban, gc))
    end = END[name] = table(ws, COLS, data, [5, 13, 42, 6, 6, 24, 26, 40, 28, 9, 8, 9, 9, 20, 28])
    dvl = DataValidation(type="list", formula1='"Chưa,G0,G1,G2,G3,G4,G5,Xem ghi chú"', allow_blank=True)
    ws.add_data_validation(dvl); dvl.add(f"M6:M{end}")
    ws.conditional_formatting.add(f"A6:O{end}", FormulaRule(formula=['$K6="Đợt 1"'], fill=fill(GLT)))
    ws.conditional_formatting.add(f"A6:O{end}", FormulaRule(formula=['$K6="v3"'], font=Font(color=MU)))

# TongHop: đếm bằng công thức từ hai bảng; mục dùng chung chỉ đếm một lần (ở bảng TCVN)
ws = wb.create_sheet("TongHop")
header(ws, "Tổng hợp số bảng tính", 10)
head_row(ws, ["Nhóm", "TCVN Đợt 1", "TCVN Đợt 2", "TCVN Đợt 3", "TCVN v3", "Mỹ Đợt 1", "Mỹ Đợt 2", "Mỹ Đợt 3", "Tổng", "Thứ tự trong luồng"])
r = 6
for k in THU_TU:
    ws.cell(r, 1, NHOM[k])
    for j, (sh, d) in enumerate([("DanhMuc_TCVN", x) for x in DOT] + [("DanhMuc_ACI_AISC", x) for x in DOT[:3]], 2):
        e = END[sh]
        ws.cell(r, j, 0 if (k == "0" and sh != "DanhMuc_TCVN") else f'=COUNTIFS({sh}!$B$6:$B${e},$A{r},{sh}!$K$6:$K${e},"{d}")')
    ws.cell(r, 9, f"=SUM(B{r}:H{r})"); ws.cell(r, 10, THU_TU.index(k) + 1)
    r += 1
ws.cell(r, 1, "Tổng")
for j in range(2, 10):
    L = ws.cell(5, j).column_letter; ws.cell(r, j, f"=SUM({L}6:{L}{r-1})")
for rr in range(6, r + 1):
    for c in range(1, 11):
        x = ws.cell(rr, c); x.font = fA(bold=(rr == r)); x.border = box
for i, w in enumerate([22, 11, 11, 11, 10, 11, 11, 11, 9, 16], 1): ws.column_dimensions[ws.cell(5, i).column_letter].width = w
ws.cell(r + 2, 1, "Đợt 1 = kế hoạch đã chốt đến quý 2/2027. Đợt 2 = làm sau bản đầu. Đợt 3 = khi dự án cần. v3 = ngoài phạm vi v2. Mục dùng chung có ở cả hai bảng, chỉ đếm một lần.").font = fA(italic=True)


# LuongTinh
def nums(*pre):
    return ", ".join(f"{i[0]} {i[1]}" for i in ITEMS if i[0][0] in pre and i[7] != "v3")


def pick(*ids):
    return ", ".join(f"{i[0]} {i[1]}" for i in ITEMS if i[0] in ids)


ws = wb.create_sheet("LuongTinh")
header(ws, "Luồng thiết kế và bảng tính dùng", 4)
lt = [
 (1, "Sơ bộ tiết diện", "Chọn kích thước dầm, cột, vách, sàn ban đầu", pick("7107", "7207")),
 (2, "Tải trọng", "Tĩnh tải, hoạt tải, gió, động đất, áp lực đất nước; tổ hợp", nums("6")),
 (3, "Mô hình ETABS, SAFE", "Ngoài danh mục: kỹ sư dựng mô hình, gán tải, chạy phân tích", "—"),
 (4, "Kiểm tra tổng thể", "Kiểm mô hình, chuyển vị, P-Delta, tính đều đặn, lật trượt, gia tốc đỉnh", ", ".join(f"{i[0]} {i[1]}" for i in ITEMS if i[0][0] == "7" and i[0] not in ("7107", "7207"))),
 (5, "Cấu kiện bê tông bên trên", "Dầm, cột, vách, nút, sàn, cầu thang", nums("1", "2", "3") + ", " + pick("8101", "8201")),
 (6, "Móng, cọc, tầng hầm", "Sức chịu tải cọc, lún, đài, móng, tường hầm, tường chắn", nums("4") + ", " + pick("8102", "8202", "8103", "8203")),
 (7, "Kết cấu thép, cấu kiện khác", "Cấu kiện, liên kết, bản đế thép; bể; neo cấy", nums("5") + ", " + pick("8104", "8205")),
 (8, "So với phần mềm khác", "Đối chiếu kết quả với DCE Pro, ETABS", "0002"),
]
table(ws, ["Bước", "Việc", "Nội dung", "Bảng tính dùng (số, mã)"], lt, [7, 26, 50, 80])

# QuyTacDatTen
ws = wb.create_sheet("QuyTacDatTen")
header(ws, "Quy tắc đặt tên", 5)
q = [
 ("Mẫu", "Tên file mẫu (thư viện)", "<Mã>_<Bộ>_<MoTa>", "Mã: chữ cái tiếng Anh + 2 chữ số. Bộ: TCVN / ACI / ASCE / AISC. Mô tả tiếng Anh, giống nhau ở mọi bộ", "B01_TCVN_RCBeam.xlsx; B01_ACI_RCBeam.xlsx; C01_TCVN_RCColumnWall.xlsm"),
 ("Mẫu", "Bảng chung (không có mã)", "<Số>_<MoTa>", "Mẫu, thư viện dùng chung các bộ", "0001_CalcTemplate.xlsx"),
 ("Mẫu", "Chữ cái của mã", "L, A, B, C, S, F, M, X", "L tải trọng (Load), A kiểm tra tổng thể (Analysis check), B dầm (Beam), C cột vách (Column/wall), S sàn (Slab), F móng cọc (Foundation), M kết cấu thép (steel Member), X cấu kiện khác", "Không dùng G (trùng tên cổng G0–G5)"),
 ("Dự án", "Tên ISO 19650 khi xuất cho dự án", "<DuAn>-CC1-<Khoi>-<Tang>-CA-S-<Số>_<MoTa>", "Công cụ tự động ghép khi chép mẫu sang dự án (chưa làm). Các trường bên dưới", "DHIA-CC1-T1-ZZ-CA-S-1101_RCBeam.xlsx"),
 (1, "Dự án", "XXX", "Mã dự án theo BEP; XXX khi là file mẫu thư viện", "Trường Project"),
 (2, "Đơn vị thực hiện", "CC1", "Tổng công ty CC1", "Trường Originator"),
 (3, "Phân chia chức năng", "XX / ZZ / T1…", "Khối, hạng mục; XX = không áp dụng (file mẫu); ZZ = nhiều khối", "Trường Functional breakdown"),
 (4, "Phân chia không gian", "XX / ZZ / B1, 01…", "Tầng; XX = không áp dụng; ZZ = nhiều tầng", "Trường Spatial breakdown"),
 (5, "Loại tài liệu", "CA / SH", "CA = bản tính; SH = bảng danh mục", "Trường Form; cần đối chiếu bản phụ lục gốc"),
 (6, "Bộ môn", "S", "Kết cấu", "Trường Discipline"),
 (7, "Số", "4 chữ số", "Chữ số 1: nhóm (0 chung, 1 dầm, 2 cột vách, 3 sàn, 4 móng cọc, 5 thép, 6 tải trọng, 7 tổng thể, 8 cấu kiện khác). Chữ số 2: bộ (0 chung, 1 TCVN, 2 ACI/ASCE, 3 AISC). Hai số cuối: số của mã", "B01 TCVN = 1101; L04 TCVN = 6104; A01 ASCE = 7201"),
 (8, "Mô tả", "_<MoTa>", "Tiếng Anh, không khoảng trắng, không gạch ngang, viết hoa chữ đầu mỗi từ, ≤ 30 ký tự; giống nhau ở mọi bộ", "Không phải trường ISO"),
 ("—", "Trạng thái", "S0, S1, S2, S3, S4, A1…, CR", "Metadata trong 00_ThongTin, không đưa vào tên", "Đang làm = S0; gửi kiểm = S3; phê duyệt = A1"),
 ("—", "Lần sửa", "P01.01 / P01 / C01", "Metadata trong 00_ThongTin, không đưa vào tên", "Đang làm / chia sẻ / phát hành"),
 ("Ví dụ", "File mẫu", "B01_TCVN_RCBeam.xlsx", "Dầm B01 TCVN trong thư viện", ""),
 ("Ví dụ", "File dự án", "DHIA-CC1-T1-ZZ-CA-S-1101_RCBeam.xlsx", "Dầm B01 TCVN, dự án DHIA, khối T1, nhiều tầng", "Nhiều file cùng số trong một dự án: tách theo khối, tầng"),
]
table(ws, ["Thứ tự", "Trường", "Giá trị", "Ý nghĩa", "Ghi chú"], q, [8, 22, 34, 70, 44])

# UngDung
ws = wb.create_sheet("UngDung")
header(ws, "Ứng dụng cần có", 5)
u = [
 ("Bắt buộc", "Microsoft Excel 2016 trở lên (Windows)", "Tất cả", "Không hỗ trợ LibreOffice, Google Sheets"),
 ("Bắt buộc", "Git + GitHub Desktop, tài khoản GitHub", "Huy, Đức", "Đức cần tạo tài khoản"),
 ("Bắt buộc", "Python 3.12 (openpyxl) + PowerShell 5.1", "Huy, Đức", "Chạy bài thử, so khác file"),
 ("Nguồn số liệu", "ETABS, SAFE", "Tất cả", "Xuất bảng nội lực, chuyển vị, phản lực"),
 ("Đối chiếu", "DCE Pro", "Huy", "Có bản quyền; chỉ đối chiếu"),
 ("Đối chiếu", "ETABS — module thiết kế ACI 318-19, AISC 360-22", "Đức", "Có bản quyền"),
 ("Đối chiếu", "Ví dụ mẫu đã công bố (AISC Design Examples, ví dụ ACI)", "Đức", "Cho phần ETABS không thiết kế"),
 ("Hỗ trợ", "Claude Code", "Không bắt buộc", "Không cần để chạy bảng tính"),
 ("Cần viết", "tools/kiem/chay_ca_kiem.ps1 — chạy mọi bài thử JSON", "Huy", ""),
 ("Cần viết", "tools/kiem/so_khac_excel.py — so từng ô giữa 2 bản", "Huy", "Từ tools/b01/xl_dump.py"),
 ("Cần viết", "tools/kiem/kiem_ten_file.py — kiểm tên file và 00_ThongTin", "Đức", ""),
 ("v3", ".NET 8 SDK, Visual Studio, Excel-DNA", "—", "Engine C# để v3"),
]
table(ws, ["Loại", "Ứng dụng", "Ai dùng", "Ghi chú"], u, [14, 60, 16, 44])

# LoTrinh
ws = wb.create_sheet("LoTrinh")
header(ws, "Lộ trình (chốt 15/12/2026)", 5)
l = [
 ("GĐ0 Chuẩn bị", "16–31/12/2026", "Sắp xếp repo, đổi tên file; mẫu 0001; chay_ca_kiem.ps1", "Mục lục tiêu chuẩn Mỹ; cài công cụ; kiem_ten_file.py", "Cài GitHub"),
 ("GĐ1", "01/2027", "1101, 2101: nhập tay, đổi tên sheet, bài thử → G2; 0003 phần TCVN", "1201: G0 → G1; 0003 phần Mỹ", "Duyệt tuần; duyệt G0"),
 ("GĐ2", "02/2027", "1101, 2101: đối chiếu DCE → G3; mẫu 0002", "1201 → G2; 2201 → G0, G1", "Chọn dự án cũ để thử"),
 ("GĐ3", "03/2027", "6104 tổ hợp; 3101 → G1", "2201 → G2; 5302 → G0, G1", ""),
 ("GĐ4", "Quý 2/2027", "Thử trên dự án cũ → G4, G5; 4101, 4102, 4103", "5302 → G2, G3; 5301, 5303; 4201, 3201; 1201 → G3", "Phát hành bản đầu"),
 ("Đợt 2", "Sau bản đầu", "Tải trọng 6101–6108, tổng thể 7101–7104, 7107, 7108; cấu kiện đợt 2; thép nhà công nghiệp 5101–5103, 5106, 5108, 5110", "Tải trọng, tổng thể bộ Mỹ; liên kết thép; neo cấy", "Chốt thứ tự đợt 2 khi phát hành bản đầu"),
 ("Đợt 3", "Khi dự án cần", "Dầm cao, tường chắn, bể, gia tốc đỉnh; liên kết, dầm cầu trục, giàn, giằng, chịu lửa thép; sàn liên hợp…", "Các mục đợt 3 bộ Mỹ", ""),
]
table(ws, ["Giai đoạn", "Thời gian", "Huy (TCVN)", "Đức (ACI, AISC)", "Nhân"], l, [14, 16, 55, 55, 30])

for w in wb.worksheets: w.sheet_view.showGridLines = False
wb.active = 1
wb.save(OUT)

# Dữ liệu cho trang tiến độ: docs/tien-do/danhmuc.js (tên tiếng Việt cho mọi bảng tính)
import json, pathlib
TEN_VN = {i[1]: i[4] for i in ITEMS if i[0][1] == "1"}
TEN_VN.update({"M04": "Liên kết bu lông", "M05": "Liên kết hàn", "M06": "Bản đế chân cột, bu lông neo",
               "M07": "Dầm liên hợp thép – bê tông", "X05": "Neo vào bê tông, cấy thép"})
dm = []
for (s, ma, mota, tc, nd, kt, dv, dot, gd, ban, gc) in ITEMS:
    ten = nd if s[1] in "01" else TEN_VN[ma]
    ben = "chung" if s[1] == "0" else ("vn" if s[1] == "1" else "us")
    dm.append([s, ma, NHOM[s[0]], ten, tc, dot, gd, ben, ten_file(s, ma, mota, tc) + ".xlsx"])
# Ghi dữ liệu vào trang tiến độ, giữa hai dòng đánh dấu DM:BAT_DAU / DM:KET_THUC
html = pathlib.Path(OUT).parent / "tien-do" / "index.html"
h = html.read_text(encoding="utf-8")
i, j = h.index("// DM:BAT_DAU"), h.index("// DM:KET_THUC")
block = ("// DM:BAT_DAU — sinh tự động từ tools/danh_muc_bang_tinh.py, không sửa tay\n"
         "// [số, mã, nhóm, tên, tiêu chuẩn sử dụng, đợt, giai đoạn, bảng, tên file dự kiến]\nconst DM=" +
         json.dumps(dm, ensure_ascii=False).replace("], [", "],\n[") + ";\n")
html.write_text(h[:i] + block + h[j:], encoding="utf-8")
