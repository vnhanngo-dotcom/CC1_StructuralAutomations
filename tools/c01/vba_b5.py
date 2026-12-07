r"""VBA của C01 bản 5 (gọi từ gen_c01_b5.py).

Lấy VBA bản 4 (gen_c01_nl.py + vba_ban4.py, không chạy gen_c01_nl.py mà đọc chuỗi VBA trong đó), giữ nguyên phần chạy song
song nhiều Excel và bộ tính TinhVBA, thay:
  - DocNoiLuc: đọc bảng ETABS dán ở NoiLuc, tìm cột theo tên tiêu đề (Story, Column, Output Case, Step Type, Station, P, M2,
    M3), kiểm hàng đơn vị (kN, kN-m).
  - TinhDong: KetQua 20 cột, thêm Tầng, bỏ cột N = −P; Pu theo dấu ETABS. Bộ tính vẫn nhận lực nén dương (đổi dấu P tại đây).
  - ChayNL: 8 biểu đồ tính bằng VBA ghi vào BD_NL (7 góc 0–90° và góc nguy hiểm nhất), chung thang trục; chọn tổ hợp nguy
    hiểm nhất ở TinhCot_NL, Excel tính bằng công thức, đối chiếu FS.
  - NapTietDien: biến dạng giới hạn đọc ở TD_NL (EPS_*_Q).
Thêm: VeDuong, BuocTron, DatTruc, CapNhatDanhSach (danh sách chọn của TinhCot_NL), ChonToHop.
"""
import ast
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import vba_ban4  # noqa: E402

DAU = r'''' C01 ban 5: tinh nhieu to hop noi luc cot. Moi to hop tinh bang VBA (TinhVBA) chep dung tung cong thuc cua TinhCot/TT.
' Doc thong so, vat lieu, tho, thep o sheet an TD_NL (noi voi Report); noi luc o NoiLuc (bang ETABS dan nguyen).
' 8 bieu do tuong tac tinh bang VBA ghi vao BD_NL. To hop nguy hiem nhat chon o TinhCot_NL, Excel tinh bang cong thuc, doi chieu FS.
' Dau luc doc: moi o hien theo ETABS (am la nen). Bo tinh TinhVBA nhan luc nen duong: doi dau ngay khi goi (N = -P).
' Nhieu to hop: mo them vai Excel ngam (moi cai mo ban tam cua file nay), chia bang NoiLuc thanh khoi KHOI dong.
'''

MOI = r'''
' ---------- ban 5: bang ETABS o NoiLuc ----------
Private Function ChuO(v As Variant) As String
    If IsError(v) Then
        ChuO = ""
    ElseIf IsEmpty(v) Then
        ChuO = ""
    Else
        ChuO = CStr(v)
    End If
End Function

Private Function ChuanTen(ByVal s As String) As String
    ChuanTen = LCase$(Trim$(Replace(s, ChrW(160), " ")))
End Function

Private Function TimCot(hdr As Variant, ByVal ten As String) As Long
    Dim j As Long
    For j = LBound(hdr, 2) To UBound(hdr, 2)
        If ChuanTen(ChuO(hdr(1, j))) = LCase$(ten) Then TimCot = j: Exit Function
    Next j
End Function

' don vi: P phai la kN; M2, M3 phai la kN-m (ETABS ghi kN-m)
Private Function LaDonVi(ByVal s As String, ByVal laM As Boolean) As Boolean
    s = Replace(Replace(Replace(Replace(Replace(LCase$(Trim$(s)), " ", ""), ChrW(183), "-"), ".", "-"), "*", "-"), "kn" & "m", "kn-m")
    If laM Then LaDonVi = (s = "kn-m") Else LaDonVi = (s = "kn")
End Function

' Hang tieu de: o cot A co chu Story, tu hang R0_NL den R0_NL + 5.
Private Function HangTieuDe(wsN As Worksheet) As Long
    Dim r As Long
    For r = R0_NL To R0_NL + 5
        If ChuanTen(ChuO(wsN.Cells(r, 1).Value2)) = "story" Then HangTieuDe = r: Exit Function
    Next r
End Function

' Doc bang ETABS. Tra v(1..n, 1..8): 1 tang, 2 cot, 3 vi tri, 4 to hop (Output Case + Step Type), 5 P, 6 M2, 7 M3, 8 hang NoiLuc.
' Loi (khong co tieu de, thieu cot): mLoiNL; don vi khac kN, kN-m: mCanhNL.
Private Function DocNoiLuc(wsN As Worksheet) As Variant
    Dim hR As Long, d0 As Long, dN As Long, hdr As Variant, dv As Variant, a As Variant, i As Long, n As Long, k As Variant
    Dim cT As Long, cC As Long, cTH As Long, cSt As Long, cS As Long, cP As Long, c2 As Long, c3 As Long, cMax As Long
    Dim v() As Variant, s As String, sb As String
    mLoiNL = "": mCanhNL = ""
    DocNoiLuc = Empty
    hR = HangTieuDe(wsN)
    If hR = 0 Then
        mLoiNL = "Không thấy hàng tiêu đề của bảng ETABS (ô cột A có chữ Story) ở hàng " & R0_NL & " đến " & (R0_NL + 5) & " của sheet NoiLuc."
        Exit Function
    End If
    hdr = wsN.Range(wsN.Cells(hR, 1), wsN.Cells(hR, 60)).Value2
    cT = TimCot(hdr, "Story"): cC = TimCot(hdr, "Column"): cTH = TimCot(hdr, "Output Case")
    If cTH = 0 Then cTH = TimCot(hdr, "Load Case/Combo")
    cSt = TimCot(hdr, "Step Type"): cS = TimCot(hdr, "Station")
    cP = TimCot(hdr, "P"): c2 = TimCot(hdr, "M2"): c3 = TimCot(hdr, "M3")
    s = ""
    If cC = 0 Then s = s & ", Column"
    If cTH = 0 Then s = s & ", Output Case"
    If cS = 0 Then s = s & ", Station"
    If cP = 0 Then s = s & ", P"
    If c2 = 0 Then s = s & ", M2"
    If c3 = 0 Then s = s & ", M3"
    If Len(s) > 0 Then
        mLoiNL = "Bảng ETABS ở sheet NoiLuc (hàng " & hR & ") thiếu cột: " & Mid$(s, 3) & "."
        Exit Function
    End If
    d0 = hR + 1
    If Not LaSo(wsN.Cells(hR + 1, cP).Value2) And Len(ChuO(wsN.Cells(hR + 1, cP).Value2)) > 0 Then
        d0 = hR + 2
        dv = wsN.Range(wsN.Cells(hR + 1, 1), wsN.Cells(hR + 1, 60)).Value2
        If Not (LaDonVi(ChuO(dv(1, cP)), False) And LaDonVi(ChuO(dv(1, c2)), True) And LaDonVi(ChuO(dv(1, c3)), True)) Then
            mCanhNL = "Hàng đơn vị của bảng ETABS ghi: P " & ChuO(dv(1, cP)) & ", M2 " & ChuO(dv(1, c2)) & ", M3 " & ChuO(dv(1, c3)) & _
                      ". Bảng tính cần kN và kN-m: đổi đơn vị trong ETABS rồi dán lại."
        End If
    End If
    dN = wsN.Cells(wsN.Rows.Count, 1).End(xlUp).Row
    If wsN.Cells(wsN.Rows.Count, cP).End(xlUp).Row > dN Then dN = wsN.Cells(wsN.Rows.Count, cP).End(xlUp).Row
    If dN < d0 Then
        mLoiNL = "Bảng ETABS ở sheet NoiLuc chưa có hàng số liệu nào."
        Exit Function
    End If
    cMax = cT
    For Each k In Array(cC, cTH, cSt, cS, cP, c2, c3)
        If k > cMax Then cMax = k
    Next k
    a = wsN.Range(wsN.Cells(d0, 1), wsN.Cells(dN, cMax)).Value2
    n = dN - d0 + 1
    ReDim v(1 To n, 1 To 8)
    For i = 1 To n
        If cT > 0 Then v(i, 1) = a(i, cT)
        v(i, 2) = a(i, cC): v(i, 3) = a(i, cS)
        sb = ""
        If cSt > 0 Then sb = ChuO(a(i, cSt))
        v(i, 4) = ChuO(a(i, cTH)) & IIf(Len(sb) > 0, " " & sb, "")
        v(i, 5) = a(i, cP): v(i, 6) = a(i, c2): v(i, 7) = a(i, c3)
        v(i, 8) = d0 + i - 1
    Next i
    DocNoiLuc = v
End Function

' Tinh mot to hop (dong i cua bang NoiLuc), ghi 20 cot ket qua vao kq(i, .). Bo tinh nhan luc nen duong: goi voi -P.
Private Function TinhDong(v As Variant, ByVal i As Long, kq() As Variant, ByVal fsyc As Double) As Boolean
    Dim p As Variant, m2 As Variant, m3 As Variant, m2s As Variant, m3s As Variant, md As Variant, fs As Variant, b As Double, r As Variant
    p = v(i, 5): m2 = v(i, 6): m3 = v(i, 7)
    kq(i, 1) = i: kq(i, 2) = v(i, 8)
    kq(i, 3) = v(i, 1): kq(i, 4) = v(i, 2): kq(i, 5) = v(i, 3): kq(i, 6) = v(i, 4)
    kq(i, 7) = p: kq(i, 8) = m2: kq(i, 9) = m3
    If IsEmpty(p) And IsEmpty(m2) And IsEmpty(m3) Then
        kq(i, 1) = Empty: kq(i, 20) = ""
    ElseIf Not (LaSo(p) And LaSo(m2) And LaSo(m3)) Then
        kq(i, 20) = "KIỂM LẠI": kq(i, 19) = "Thiếu số"
    Else
        r = TinhVBA(-p, m3, m2)
        kq(i, 10) = ChuVBA(r(0)): kq(i, 11) = ChuVBA(r(1))
        m2s = ChuVBA(r(2)): m3s = ChuVBA(r(3)): md = ChuVBA(r(4))
        kq(i, 12) = m2s: kq(i, 13) = m3s: kq(i, 14) = md
        If LaSo(m2s) And LaSo(m3s) Then
            If m2s = 0 And m3s = 0 Then b = 0 Else b = WorksheetFunction.Degrees(WorksheetFunction.Atan2(m3s, m2s))
            kq(i, 15) = b: kq(i, 16) = 15 * Int(b / 15 + 0.5)
        End If
        fs = r(7)
        If LaSo(fs) Then
            kq(i, 17) = -r(5): kq(i, 18) = r(6): kq(i, 19) = fs
            kq(i, 20) = IIf(fs >= fsyc, "OK", "Not OK")
        Else
            kq(i, 19) = "—": kq(i, 20) = "KIỂM LẠI"
        End If
    End If
    TinhDong = True
End Function

' ---------- ban 5: bieu do ----------
' Duong cong kha nang chiu luc tai goc beta (rad), nhu cot AC, AF cua TT: diem 0 la keo dung tam, 1..38 theo cac he so k.
' M >= 0; N nen duong (bieu do ve nen o tren).
Private Sub VeDuong(ByVal beta As Double, dm() As Double, dn() As Double)
    Dim i As Long, asT As Double
    If Not mNapRoi Then NapTietDien
    For i = 1 To nThep
        asT = asT + bAA(i)
    Next i
    dm(0) = 0: dn(0) = -Rs * asT / 1000
    For i = 1 To 38
        Diem KS(i), beta
        dm(i) = Sqr(eM33 * eM33 + eM22 * eM22): dn(i) = eN
    Next i
End Sub

' Buoc chia truc tron: 1, 2, 2.5, 5 x 10^k, khong nho hon x
Private Function BuocTron(ByVal x As Double) As Double
    Dim e As Double, f As Double
    If x <= 0 Then BuocTron = 1: Exit Function
    e = 10 ^ Int(Log(x) / Log(10#))
    f = x / e
    If f <= 1.000001 Then
        f = 1
    ElseIf f <= 2.000001 Then
        f = 2
    ElseIf f <= 2.500001 Then
        f = 2.5
    ElseIf f <= 5.000001 Then
        f = 5
    Else
        f = 10
    End If
    BuocTron = f * e
End Function

Private Sub DatTruc(ch As Object, ByVal n0 As Double, ByVal n1 As Double, ByVal bn As Double, ByVal m1 As Double, ByVal bm As Double)
    On Error Resume Next
    With ch.Axes(xlValue)
        .MinimumScale = n0: .MaximumScale = n1: .MajorUnit = bn: .CrossesAt = 0
    End With
    With ch.Axes(xlCategory)
        .MinimumScale = 0: .MaximumScale = m1: .MajorUnit = bm: .CrossesAt = 0
    End With
End Sub

' ---------- ban 5: danh sach chon cua TinhCot_NL ----------
Private Function GiongNhau(a As Variant, b As Variant) As Boolean
    If LaSo(a) And LaSo(b) Then
        GiongNhau = (CDbl(a) = CDbl(b))
    Else
        GiongNhau = (LCase$(Trim$(ChuO(a))) = LCase$(Trim$(ChuO(b))))
    End If
End Function

Private Function KhoaDS(a As Variant) As String
    If LaSo(a) Then KhoaDS = "#" & CStr(CDbl(a)) Else KhoaDS = "$" & LCase$(Trim$(ChuO(a)))
End Function

Private Sub GhiDS(wsB As Worksheet, ByVal c As Long, d As Object, ByVal ten As String)
    Dim a() As Variant, k As Variant, i As Long, n As Long
    n = d.Count
    If n = 0 Then
        wsB.Cells(4, c).Value2 = ""
        n = 1
    Else
        ReDim a(1 To n, 1 To 1)
        For Each k In d.Keys
            i = i + 1: a(i, 1) = d(k)
        Next k
        wsB.Cells(4, c).Resize(n, 1).Value2 = a
    End If
    ThisWorkbook.Names(ten).RefersTo = "='BD_NL'!" & wsB.Cells(4, c).Resize(n, 1).Address
End Sub

' Danh sach Tang; Cot cua tang da chon; Vi tri cua tang, cot da chon; To hop cua tang, cot, vi tri da chon. Theo thu tu bang ETABS.
Public Sub CapNhatDanhSach()
    Dim v As Variant, wsB As Worksheet, i As Long, sT As Variant, sC As Variant, sV As Variant
    Dim dT As Object, dC As Object, dV As Object, dH As Object, k As String
    On Error GoTo Het
    Set wsB = ThisWorkbook.Worksheets("BD_NL")
    Set dT = CreateObject("Scripting.Dictionary"): Set dC = CreateObject("Scripting.Dictionary")
    Set dV = CreateObject("Scripting.Dictionary"): Set dH = CreateObject("Scripting.Dictionary")
    v = DocNoiLuc(ThisWorkbook.Worksheets("NoiLuc"))
    sT = Nm("SEL_Tang_Q").Value2: sC = Nm("SEL_Cot_Q").Value2: sV = Nm("SEL_ViTri_Q").Value2
    If Not IsEmpty(v) Then
        For i = 1 To UBound(v, 1)
            If Len(ChuO(v(i, 2))) > 0 Then
                k = KhoaDS(v(i, 1)): If Not dT.Exists(k) Then dT.Add k, v(i, 1)
                If GiongNhau(v(i, 1), sT) Then
                    k = KhoaDS(v(i, 2)): If Not dC.Exists(k) Then dC.Add k, v(i, 2)
                    If GiongNhau(v(i, 2), sC) Then
                        k = KhoaDS(v(i, 3)): If Not dV.Exists(k) Then dV.Add k, v(i, 3)
                        If GiongNhau(v(i, 3), sV) Then
                            k = KhoaDS(v(i, 4)): If Not dH.Exists(k) Then dH.Add k, v(i, 4)
                        End If
                    End If
                End If
            End If
        Next i
    End If
    wsB.Range("BH4:BK" & Application.Max(4, wsB.Cells(wsB.Rows.Count, 60).End(xlUp).Row, wsB.Cells(wsB.Rows.Count, 61).End(xlUp).Row, _
        wsB.Cells(wsB.Rows.Count, 62).End(xlUp).Row, wsB.Cells(wsB.Rows.Count, 63).End(xlUp).Row)).ClearContents
    GhiDS wsB, 60, dT, "DS_Tang": GhiDS wsB, 61, dC, "DS_Cot": GhiDS wsB, 62, dV, "DS_ViTri": GhiDS wsB, 63, dH, "DS_ToHop"
Het:
End Sub

' Dat lua chon cua TinhCot_NL (khong goi su kien cua sheet), roi cap nhat danh sach
Public Sub ChonToHop(ByVal tang As Variant, ByVal cot As Variant, ByVal vt As Variant, ByVal th As Variant)
    Dim ev As Boolean
    ev = Application.EnableEvents
    Application.EnableEvents = False
    Nm("SEL_Tang_Q").Value2 = tang: Nm("SEL_Cot_Q").Value2 = cot: Nm("SEL_ViTri_Q").Value2 = vt: Nm("SEL_ToHop_Q").Value2 = th
    Application.EnableEvents = ev
    CapNhatDanhSach
End Sub

' ---------- Excel chinh ----------
Public Sub TinhNhieuToHop()
    ChayNL True
End Sub

' soExcel: -1 lay o NL_SoExcel (0 = tu chon), 1 = mot Excel. thuDung: chi de kiem (gia lap bam Esc sau bay nhieu to hop).
Public Function ChayNL(Optional ByVal hoi As Boolean = True, Optional ByVal soExcel As Long = -1, Optional ByVal thuDung As Long = 0, Optional ByVal luong As Long = 0) As Long
    Dim wsN As Worksheet, wsK As Worksheet, wsB As Worksheet, wsR As Worksheet
    Dim calcCu As Long, n As Long, i As Long, j As Long, g As Long, cnt As Long, w As Long, soW As Long, nTinh As Long
    Dim v As Variant, kq() As Variant, da() As Boolean, ok() As Boolean, map() As Long, pts() As Variant, ptsN(0 To 6) As Long
    Dim t0 As Double, t1 As Double, tg As Double, fsMin As Double, iMin As Long, dung As Boolean, daGuiDung As Boolean
    Dim fsyc As Double, s As String, sCu As String, tm As String, x As Object, pid As Long, ngay As String
    Dim nB As Long, bKe As Long, iM As Long, hetM As Long, coViec As Boolean, tdCu() As String, tMoi() As Double, tong As Long, conChay As Long, soCon As Long, soPass As Long
    Dim mSoMax As Long, mtCu As Long, mtSo As Long, rr As Variant, fsF As Variant, sKiem As String, tgian As Double
    Dim dm(0 To 38) As Double, dn(0 To 38) As Double, cv() As Variant, nh() As Variant, nLo As Double, nHi As Double, mHi As Double, bn As Double, bm As Double
    Dim ten As Variant, dongF As Variant

    If mDangChay Then
        MsgBox "Đang tính, chờ lần tính trước xong.", vbExclamation, "C01 nhiều tổ hợp"
        Exit Function
    End If
    Set wsN = ThisWorkbook.Worksheets("NoiLuc"): Set wsK = ThisWorkbook.Worksheets("KetQua")
    Set wsB = ThisWorkbook.Worksheets("BD_NL"): Set wsR = ThisWorkbook.Worksheets("Report")

    v = DocNoiLuc(wsN)
    If Len(mLoiNL) > 0 Then
        wsN.Range("B6").Value2 = mLoiNL
        If hoi Then MsgBox mLoiNL, vbExclamation, "C01 nhiều tổ hợp"
        Exit Function
    End If
    If Len(mCanhNL) > 0 And hoi Then
        If MsgBox(mCanhNL & vbLf & vbLf & "Vẫn tính?", vbYesNo + vbExclamation, "C01 nhiều tổ hợp") <> vbYes Then
            wsN.Range("B6").Value2 = "Chưa tính: " & mCanhNL
            Exit Function
        End If
    End If
    n = UBound(v, 1)
    For i = 1 To n
        If LaSo(v(i, 5)) And LaSo(v(i, 6)) And LaSo(v(i, 7)) Then nTinh = nTinh + 1
    Next i

    ' So Excel cung tinh (ca Excel nay). soW: so Excel ngam.
    If soExcel < 0 Then soExcel = Val(CStr(Nm("NL_SoExcel").Value2))
    If soExcel <= 0 Then soExcel = Val(Environ("NUMBER_OF_PROCESSORS")) \ 4
    If soExcel > 8 Then soExcel = 8
    soW = soExcel - 1
    If soW > nTinh \ 40 Then soW = nTinh \ 40
    If nTinh < NGUONG_SS Then soW = 0
    If soW < 0 Then soW = 0
    If soW > 0 And luong <= 0 Then luong = 2
    If luong < 1 Then luong = 1

    calcCu = Application.Calculation
    Application.Calculation = xlCalculationManual
    Application.EnableCancelKey = xlErrorHandler
    mDangChay = True: mEsc = False: mSoW = 0
    mtCu = Application.MultiThreadedCalculation.ThreadMode: mtSo = Application.MultiThreadedCalculation.ThreadCount
    On Error GoTo Loi
    wsN.Activate
    t0 = GiayNay()
    NhatKy "ban 5 bat dau: " & n & " dong, " & nTinh & " to hop co so, toi da " & (soW + 1) & " Excel, moi Excel " & luong & " luong", True
    DonExcelSot
    fsyc = Nm("KQ_FSyc_Q").Value2
    ReDim kq(1 To n, 1 To 20): ReDim da(1 To n)

    ' nap tiet dien cho bo tinh VBA (moi lan chay), do thoi gian mot to hop
    Application.Calculate
    NapTietDien
    t1 = Timer
    For i = 1 To n
        If LaSo(v(i, 5)) And LaSo(v(i, 6)) And LaSo(v(i, 7)) Then rr = TinhVBA(-v(i, 5), v(i, 7), v(i, 6)): Exit For
    Next i
    tg = Timer - t1
    If tg < 0.02 Then tg = 0.02
    If hoi And n > NGUONG Then
        If MsgBox("Có " & Format(n, "#,##0") & " tổ hợp (trên " & NGUONG & ")." & vbLf & _
                  "Thời gian dự kiến khoảng " & Format(n * tg * IIf(soW > 0, 1.2 / (soW + 1), 1) / 60 + IIf(soW > 0, 0.1 * soW, 0), "0") & _
                  " phút" & IIf(soW > 0, " (" & (soW + 1) & " Excel chạy song song)", "") & "." & vbLf & vbLf & "Tiếp tục tính?", _
                  vbYesNo + vbExclamation, "C01 nhiều tổ hợp") <> vbYes Then
            wsN.Range("B6").Value2 = "Đã hủy, chưa tính."
            GoTo Xong
        End If
    End If
    If soW > 0 Then
        tm = ThuMucGoc() & GetCurrentProcessId & "_" & Format(Now, "hhnnss") & "\"
        If Len(Dir(tm, vbDirectory)) = 0 Then MkDir Left$(tm, Len(tm) - 1)
        mThuMucChay = tm
        NhatKy "mot to hop: " & Format(tg, "0.000") & " s"
        ThisWorkbook.SaveCopyAs tm & TEN_TAM
        Application.MultiThreadedCalculation.ThreadMode = xlThreadModeManual
        Application.MultiThreadedCalculation.ThreadCount = luong
        NhatKy "da luu ban tam"
        ReDim mXw(1 To soW): ReDim mPid(1 To soW): ReDim mNgay(1 To soW): ReDim mTrang(1 To soW)
        ReDim tdCu(1 To soW): ReDim tMoi(1 To soW)
        For w = 1 To soW
            If mEsc Then
                mEsc = False
                If HoiDung() Then dung = True
            End If
            If dung Then Exit For
            s = "Đang mở Excel chạy song song " & w & "/" & soW & "..."
            wsN.Range("B6").Value2 = s: Application.StatusBar = s
            DoEvents
            t1 = GiayNay()
            Set x = MoExcel(tm & TEN_TAM, pid, ngay, luong)
            If x Is Nothing Then Exit For
            mSoW = w: Set mXw(w) = x: mPid(w) = pid: mNgay(w) = ngay: tMoi(w) = GiayNay()
            If KhoiChay(x, tm, w) Then mTrang(w) = 1 Else mTrang(w) = 0
            NhatKy "Excel ngam " & w & ": mo " & Format(GiayNay() - t1, "0.0") & " s, chay " & mTrang(w)
            Set x = Nothing
        Next w
    End If

    ' 7 duong cong 0..90 do (VBA), ghi BD_NL!A4:N42
    wsN.Range("B6").Value2 = "Đang dựng biểu đồ..." & IIf(mSoW > 0, " (" & mSoW & " Excel ngầm đang tính)", ""): DoEvents
    ReDim cv(1 To 39, 1 To 14)
    For g = 0 To 6
        VeDuong g * 15 * PI_ / 180, dm, dn
        For i = 0 To 38
            cv(i + 1, 2 * g + 1) = dm(i): cv(i + 1, 2 * g + 2) = dn(i)
            If dn(i) < nLo Then nLo = dn(i)
            If dn(i) > nHi Then nHi = dn(i)
            If dm(i) > mHi Then mHi = dm(i)
        Next i
    Next g
    wsB.Range("A4").Resize(39, 14).Value2 = cv
    NhatKy "xong 7 duong cong"

    ' cho cac Excel ngam
    If mSoW > 0 Then
        t1 = GiayNay(): sCu = "": nB = (n + KHOI - 1) \ KHOI: bKe = 0: iM = 0
        Do
            coViec = False
            If Not dung Then
                If iM = 0 Or iM > hetM Then
                    iM = 0
                    Do While bKe <= nB
                        bKe = bKe + 1
                        If bKe <= nB Then
                            If NhanKhoi(tm, bKe) Then
                                iM = (bKe - 1) * KHOI + 1: hetM = Application.Min(bKe * KHOI, n)
                                Exit Do
                            End If
                        End If
                    Loop
                End If
                If iM > 0 And iM <= hetM Then
                    If TinhDong(v, iM, kq, fsyc) Then da(iM) = True: soPass = soPass + 1
                    iM = iM + 1: coViec = True
                End If
            End If
            conChay = 0: tong = soPass
            For w = 1 To mSoW
                If mTrang(w) = 1 Then
                    If Len(Dir(tm & "kq" & w & ".bin")) > 0 Then
                        mTrang(w) = 2: tdCu(w) = DocTep(tm & "td" & w & ".txt")
                    Else
                        s = DocTep(tm & "td" & w & ".txt")
                        If s <> tdCu(w) Then tdCu(w) = s: tMoi(w) = GiayNay()
                        If GiayNay() - tMoi(w) > CHO_TOI_DA Then mTrang(w) = 3 Else conChay = conChay + 1
                    End If
                End If
                tong = tong + Val(tdCu(w))
            Next w
            If mEsc Then
                mEsc = False
                If HoiDung() Then dung = True
            End If
            If thuDung > 0 And tong >= thuDung Then dung = True
            If dung And Not daGuiDung Then GhiTep tm & "dung.txt", "1": daGuiDung = True
            If conChay = 0 And (dung Or Not coViec) Then Exit Do
            s = "Đang tính " & Format(tong, "#,##0") & "/" & Format(n, "#,##0") & " (" & Format(tong / n, "0.0%") & ") bằng " & (mSoW + 1) & " Excel song song"
            If tong > 0 Then s = s & ", còn khoảng " & Format((n - tong) * (GiayNay() - t1) / tong / 60, "0.0") & " phút"
            s = s & IIf(dung, ". Đang dừng...", ". Esc để dừng.")
            If s <> sCu Then wsN.Range("B6").Value2 = s: Application.StatusBar = s: sCu = s
            DoEvents
            If Not coViec Then Sleep 200: DoEvents
        Loop
        NhatKy "het cho; Excel chinh da tinh " & soPass
        For w = 1 To mSoW
            NhatKy "Excel ngam " & w & ": trang thai " & mTrang(w) & ", " & DocTep(tm & "nk" & w & ".txt") & " " & DocTep(tm & "loi" & w & ".txt")
            If mTrang(w) = 2 Then DocKetQua tm & "kq" & w & ".bin", kq, da
        Next w
        wsN.Range("B6").Value2 = "Đang đóng các Excel ngầm...": DoEvents
        mSoMax = mSoW
        DongTatCa
        NhatKy "da dong Excel ngam"
    End If

    TraLuong mtCu, mtSo
    ' tinh trong Excel nay: toan bo (mot Excel) hoac cac dong con thieu
    soCon = 0
    For i = 1 To n
        If Not da(i) Then soCon = soCon + 1
    Next i
    t1 = GiayNay(): soPass = 0
    For i = 1 To n
        If dung Then Exit For
        If Not da(i) Then
            da(i) = TinhDong(v, i, kq, fsyc)
            soPass = soPass + 1
            If thuDung > 0 And soPass >= thuDung Then dung = True
            If soPass Mod 5 = 0 Or soPass = soCon Then
                s = IIf(soCon < n, "Đang tính bù " & Format(soPass, "#,##0") & "/" & Format(soCon, "#,##0") & " tổ hợp còn thiếu", _
                    "Đang tính " & Format(soPass, "#,##0") & "/" & Format(n, "#,##0") & " (" & Format(soPass / n, "0.0%") & ")") & _
                    ", còn khoảng " & Format((soCon - soPass) * (GiayNay() - t1) / soPass / 60, "0.0") & " phút. Esc để dừng."
                wsN.Range("B6").Value2 = s: Application.StatusBar = s
                DoEvents
            End If
        End If
    Next i
    NhatKy "tinh bu " & soPass & " dong"

    ' tong hop
    ReDim ok(1 To n): ReDim map(1 To n)
    iMin = 0: fsMin = 1E+300: cnt = 0
    For i = 1 To n
        If da(i) Then
            cnt = cnt + 1: map(i) = cnt
            If LaSo(kq(i, 19)) Then
                ok(i) = LaSo(kq(i, 14)) And LaSo(kq(i, 15))
                If kq(i, 19) < fsMin Then fsMin = kq(i, 19): iMin = i
            End If
        End If
    Next i

    ' ghi KetQua
    With wsK.Range("A" & R0_KQ & ":T" & Application.Max(R0_KQ, wsK.Cells(wsK.Rows.Count, 1).End(xlUp).Row, wsK.Cells(wsK.Rows.Count, 20).End(xlUp).Row))
        .ClearContents: .Interior.ColorIndex = xlNone: .Font.Bold = False: .Borders.LineStyle = xlNone
    End With
    If cnt > 0 Then
        Dim outA() As Variant
        ReDim outA(1 To cnt, 1 To 20)
        For i = 1 To n
            If da(i) Then
                For j = 1 To 20: outA(map(i), j) = kq(i, j): Next j
            End If
        Next i
        With wsK.Range("A" & R0_KQ).Resize(cnt, 20)
            .Value2 = outA
            .Borders.LineStyle = xlContinuous: .Borders.Color = RGB(224, 224, 220)
            .HorizontalAlignment = xlCenter
        End With
        If iMin > 0 Then
            With wsK.Range("A" & (R0_KQ + map(iMin) - 1) & ":S" & (R0_KQ + map(iMin) - 1))
                .Interior.Color = RGB(253, 234, 230): .Font.Bold = True
            End With
        End If
    End If

    ' cham len 7 bieu do: (M*, -P), nen o tren
    wsB.Range("P4:AJ" & Application.Max(4, wsB.Cells(wsB.Rows.Count, 16).End(xlUp).Row + n + 5)).ClearContents
    ReDim pts(1 To Application.Max(cnt, 1), 0 To 20)
    For g = 0 To 6: ptsN(g) = 0: Next g
    For i = 1 To n
        If ok(i) Then
            g = kq(i, 16) / 15
            ptsN(g) = ptsN(g) + 1
            pts(ptsN(g), 3 * g) = kq(i, 14): pts(ptsN(g), 3 * g + 1) = -kq(i, 7): pts(ptsN(g), 3 * g + 2) = kq(i, 1)
            If -kq(i, 7) < nLo Then nLo = -kq(i, 7)
            If -kq(i, 7) > nHi Then nHi = -kq(i, 7)
            If kq(i, 14) > mHi Then mHi = kq(i, 14)
        End If
    Next i
    j = 1
    For g = 0 To 6
        If ptsN(g) > j Then j = ptsN(g)
    Next g
    Dim outP() As Variant
    ReDim outP(1 To j, 1 To 21)
    For i = 1 To j
        For g = 0 To 20
            If i <= ptsN(g \ 3) Then outP(i, g + 1) = pts(i, g) Else outP(i, g + 1) = Empty
        Next g
    Next i
    wsB.Range("P4").Resize(j, 21).Value2 = outP
    For g = 0 To 6
        If ptsN(g) = 0 Then
            wsB.Cells(4, 16 + 3 * g).Formula = "=NA()": wsB.Cells(4, 17 + 3 * g).Formula = "=NA()"
        End If
        With wsR.ChartObjects("BD_" & (g * 15)).Chart
            .SeriesCollection(2).XValues = wsB.Range(wsB.Cells(4, 16 + 3 * g), wsB.Cells(3 + Application.Max(1, ptsN(g)), 16 + 3 * g))
            .SeriesCollection(2).Values = wsB.Range(wsB.Cells(4, 17 + 3 * g), wsB.Cells(3 + Application.Max(1, ptsN(g)), 17 + 3 * g))
            DinhDangCham .SeriesCollection(2), RGB(26, 95, 158), 5
            .ChartTitle.Text = "BĐTT – " & (g * 15) & "°"
        End With
    Next g

    ' bieu do goc nguy hiem nhat: duong cong dung tai beta cua to hop do, tia OB, diem A
    ReDim nh(1 To 39, 1 To 8)
    For i = 1 To 39
        For j = 1 To 8: nh(i, j) = CVErr(xlErrNA): Next j
        If i > 2 Then nh(i, 4) = Empty: nh(i, 5) = Empty
        If i > 1 Then nh(i, 7) = Empty: nh(i, 8) = Empty
    Next i
    If iMin > 0 Then
        VeDuong kq(iMin, 15) * PI_ / 180, dm, dn
        For i = 0 To 38
            nh(i + 1, 1) = dm(i): nh(i + 1, 2) = dn(i)
            If dn(i) < nLo Then nLo = dn(i)
            If dn(i) > nHi Then nHi = dn(i)
            If dm(i) > mHi Then mHi = dm(i)
        Next i
        nh(1, 4) = 0: nh(1, 5) = 0: nh(2, 4) = kq(iMin, 18): nh(2, 5) = -kq(iMin, 17)
        nh(1, 7) = kq(iMin, 14): nh(1, 8) = -kq(iMin, 7)
        wsR.ChartObjects("BD_NH").Chart.ChartTitle.Text = "BĐTT – " & Format(kq(iMin, 15), "0.0") & "° (nguy hiểm nhất)"
    Else
        wsR.ChartObjects("BD_NH").Chart.ChartTitle.Text = "BĐTT – chưa có tổ hợp tính được FS"
    End If
    wsB.Range("AQ4").Resize(39, 8).Value2 = nh

    ' tam bieu do chung thang truc
    bn = BuocTron((nHi - nLo) / 8): bm = BuocTron(mHi / 6)
    nLo = bn * Int(nLo / bn - 0.000001): nHi = -bn * Int(-nHi / bn - 0.000001): mHi = -bm * Int(-mHi / bm - 0.000001)
    If nHi <= nLo Then nHi = nLo + bn
    If mHi <= 0 Then mHi = bm
    For Each ten In Array("BD_NH", "BD_0", "BD_15", "BD_30", "BD_45", "BD_60", "BD_75", "BD_90")
        DatTruc wsR.ChartObjects(ten).Chart, nLo, nHi, bn, mHi, bm
    Next ten

    ' doi chieu: to hop nguy hiem nhat chon o TinhCot_NL, Excel tinh bang cong thuc
    If iMin > 0 Then
        ChonToHop kq(iMin, 3), kq(iMin, 4), kq(iMin, 5), kq(iMin, 6)
        Application.Calculate
        dongF = Nm("NL_Dong_Q").Value2
        fsF = Nm("KQ_FS_Q").Value2
        If Not LaSo(dongF) Then
            sKiem = " CẢNH BÁO: TinhCot_NL không tìm được hàng nội lực của tổ hợp nguy hiểm nhất. Báo người lập bảng tính."
        ElseIf dongF <> kq(iMin, 2) Then
            sKiem = " TinhCot_NL lấy hàng NoiLuc " & dongF & ", tổ hợp nguy hiểm nhất ở hàng " & kq(iMin, 2) & _
                    " (trùng Tầng, Cột, Vị trí, Tổ hợp): không đối chiếu được."
        ElseIf LaSo(fsF) Then
            If Abs(fsF - kq(iMin, 19)) <= 0.000000001 * Abs(fsF) Then
                sKiem = " Tổ hợp nguy hiểm nhất tính lại bằng công thức Excel (TinhCot_NL): FS khớp."
            Else
                sKiem = " CẢNH BÁO: tổ hợp nguy hiểm nhất tính lại bằng công thức Excel ra FS = " & Format(fsF, "0.0000") & _
                        ", VBA ra " & Format(kq(iMin, 19), "0.0000") & ". Báo người lập bảng tính."
            End If
        Else
            sKiem = " CẢNH BÁO: tổ hợp nguy hiểm nhất tính lại bằng công thức Excel không ra FS. Báo người lập bảng tính."
        End If
        NhatKy "doi chieu to hop nguy hiem: hang " & CStr(dongF) & ", cong thuc " & CStr(fsF) & ", VBA " & CStr(kq(iMin, 19))
    End If

    Application.Calculate
    wsB.Range("B2").Value2 = IIf(dung, "dừng giữa chừng", wsB.Range("B1").Value2)
    wsB.Range("D2").Value2 = Now
    tgian = GiayNay() - t0
    s = IIf(dung, "Đã dừng, có kết quả ", "Xong ") & Format(cnt, "#,##0") & "/" & Format(n, "#,##0") & " tổ hợp trong " & _
        IIf(tgian < 120, Format(tgian, "0") & " giây", Format(tgian / 60, "0.0") & " phút") & _
        IIf(mSoMax > 0, " (" & (mSoMax + 1) & " Excel song song)", "") & "." & sKiem & IIf(Len(mCanhNL) > 0, " " & mCanhNL, "")
    wsN.Range("B6").Value2 = s
    NhatKy s
    ChayNL = cnt
Xong:
    TraLuong mtCu, mtSo
    Application.StatusBar = False
    Application.Calculation = calcCu
    Application.EnableCancelKey = xlInterrupt
    mDangChay = False
    If hoi Then MsgBox wsN.Range("B6").Value2, IIf(InStr(sKiem, "CẢNH BÁO") > 0, vbExclamation, vbInformation), "C01 nhiều tổ hợp"
    Exit Function
Loi:
    If Err.Number = 18 Then
        If HoiDung() Then dung = True
        Resume Next
    End If
    s = "Lỗi " & Err.Number & ": " & Err.Description
    DongTatCa
    TraLuong mtCu, mtSo
    Application.StatusBar = False
    Application.Calculation = calcCu
    Application.EnableCancelKey = xlInterrupt
    mDangChay = False
    MsgBox s, vbCritical, "C01 nhiều tổ hợp"
End Function
'''

SHEET_TCQ = r'''' C01 ban 5: danh sach chon Tang, Cot, Vi tri, To hop lay tu bang ETABS o NoiLuc
Private Sub Worksheet_Activate()
    C01_NhieuToHop.CapNhatDanhSach
End Sub

Private Sub Worksheet_Change(ByVal Target As Range)
    If Not Intersect(Target, Me.Range("@@SEL@@")) Is Nothing Then C01_NhieuToHop.CapNhatDanhSach
End Sub
'''


def lay_vba_ban4():
    src = (HERE / "gen_c01_nl.py").read_text(encoding="utf-8")
    for nd in ast.parse(src).body:
        if isinstance(nd, ast.Assign) and any(isinstance(t, ast.Name) and t.id == "VBA" for t in nd.targets):
            return vba_ban4.ap_dung(ast.literal_eval(nd.value), nguong_ss=300, hs_ss=1.2, nguong_hoi=5000)
    raise KeyError("không thấy VBA trong gen_c01_nl.py")


def tach(vba):
    """Tách đầu module (khai báo) và từng thủ tục (kèm chú thích ngay trước nó)."""
    lines = vba.splitlines()
    i0 = next(i for i, ln in enumerate(lines) if re.match(r"^(Public |Private )?(Sub|Function) ", ln))
    # chú thích ngay trước thủ tục đầu thuộc về thủ tục
    while i0 > 0 and lines[i0 - 1].startswith("'"):
        i0 -= 1
    dau, procs, buf, ten = lines[:i0], [], [], None
    for ln in lines[i0:]:
        buf.append(ln)
        m = re.match(r"^(?:Public |Private )?(?:Sub|Function) (\w+)", ln)
        if m:
            ten = m.group(1)
        if re.match(r"^End (Sub|Function)", ln):
            procs.append((ten, "\n".join(buf))); buf, ten = [], None
    if any(x.strip() for x in buf):
        procs.append((None, "\n".join(buf)))
    return dau, procs


def vb_lit(m):
    s = m.group(1)
    if all(ord(ch) < 128 for ch in s):
        return m.group(0)
    parts, buf = [], ""
    for ch in s:
        if ord(ch) < 128:
            buf += ch
        else:
            if buf:
                parts.append('"' + buf + '"'); buf = ""
            parts.append(f"ChrW({ord(ch)})")
    if buf:
        parts.append('"' + buf + '"')
    return "(" + " & ".join(parts) + ")"


def ma_hoa(vba):
    out = []
    for ln in vba.splitlines():
        if ln.lstrip().startswith("'"):
            out.append(ln); continue
        out.append(re.sub(r'"((?:[^"]|"")*)"', vb_lit, ln))
    code = "\r\n".join(out) + "\r\n"
    bad = [ln for ln in code.splitlines() if any(ord(ch) >= 128 for ch in ln)]
    assert not bad, ("VBA còn ký tự ngoài ASCII", bad[:3])
    assert max(len(x) for x in code.splitlines()) < 1000
    return code


def tao_vba(R0_NL, R0_KQ):
    dau, procs = tach(lay_vba_ban4())
    bo = {"DocNoiLuc", "TinhDong", "ChayNL", "TinhNhieuToHop"}
    giu = [(t, s) for t, s in procs if t not in bo]
    assert len(giu) == len(procs) - len(bo), "thiếu thủ tục cần thay"
    i = dau.index("Option Explicit")
    dau = dau[i:]
    h = "\n".join(dau)
    for cu, moi in [("Private Const R0_NL As Long = 9\n", f"Private Const R0_NL As Long = {R0_NL}\n"),
                    ("Private Const R0_KQ As Long = 8\n", f"Private Const R0_KQ As Long = {R0_KQ}\n")]:
        assert h.count(cu) == 1, cu
        h = h.replace(cu, moi)
    h += "\n' ban 5: loi, canh bao khi doc bang ETABS\nPrivate mLoiNL As String, mCanhNL As String\n"
    body = []
    for t, s in giu:
        if t == "NapTietDien":
            for e in ("EPS_b0", "EPS_b1", "EPS_b2", "EPS_su"):
                cu = f'Nm("{e}")'
                assert s.count(cu) == 1, cu
                s = s.replace(cu, f'Nm("{e}_Q")')
            s = s.replace("' Doc du lieu tiet dien sau khi da Calculate", "' Doc du lieu tiet dien o TD_NL sau khi da Calculate")
        body.append(s)
    vba = DAU + h + "\n" + "\n\n".join(body) + "\n" + MOI
    return ma_hoa(vba)


def tao_sheet_tcq(sel_rng):
    return ma_hoa(SHEET_TCQ.replace("@@SEL@@", sel_rng))
