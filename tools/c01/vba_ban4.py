r"""Bản 4 của C01 nhiều tổ hợp: mỗi tổ hợp tính bằng VBA chép đúng từng công thức của TinhCot (mục V, uốn dọc) và TT
(mô hình biến dạng phi tuyến), thay cho việc ghi vào TinhCot_NL rồi để Excel tính công thức (bản 2, 3).

Dùng trong gen_c01_nl.py khi gọi với tham số ban4: VBA = vba_ban4.ap_dung(VBA).
  - TinhDong: gọi TinhVBA thay cho Calculate.
  - ChayNL: nạp tiết diện (NapTietDien) mỗi lần chạy; tổ hợp nguy hiểm nhất vẫn ghi vào TinhCot_NL, Excel tính bằng công
    thức và VBA đối chiếu FS (lệch quá 1e-9 thì cảnh báo trên NoiLuc).
  - Excel ngầm (song song) cũng tính bằng TinhVBA.
Đã kiểm (04/12/2026): 5 tiết diện, 267 tổ hợp, FS VBA và công thức lệch tối đa 1,3e-15; các trường hợp "N≥Ncr", M = 0,
N vượt khả năng chịu nén cho cùng kết luận.
"""

KHAI_BAO = r'''
' ---------- ban 4: bien cua bo tinh VBA (TinhVBA, cuoi module) ----------
Private Const NIN As Long = 18
Private Const NOUT As Long = 12
Private mNapRoi As Boolean
Private fX() As Double, fY() As Double, fA() As Double, nTho As Long
Private bXX() As Double, bYY() As Double, bAA() As Double, nThep As Long, coDem As Boolean
Private cX As Double, cY As Double, tdH As Double, psiX As Double, psiY As Double, phiL As Double, e0Hai As Boolean
Private Rb As Double, Eb As Double, Rs As Double, Rsc As Double, Es As Double
Private eb0 As Double, eb1 As Double, eb2 As Double, esu As Double, PI_ As Double, KS(1 To 38) As Double
Private IsX As Double, IsY As Double
' ket qua lan danh gia cuoi
Private eN As Double, eM33 As Double, eM22 As Double, eP As Double, eU As Double, eV As Double, eW As Double
'''

THU_TUC = r'''

' ---------- ban 4: bo tinh VBA chep dung tung cong thuc cua TinhCot (muc V, uon doc) va TT (mo hinh bien dang) ----------
' Doc tiet dien, thep, vat lieu tu ban sao an TinhCot_NL/TT_NL (NapTietDien, moi lan chay), roi moi to hop chi tinh trong bo nho.
' Cung thu tu phep tinh nhu cong thuc: kiem tren 5 tiet dien, FS lech toi da 1,3e-15 (sai so lam tron cua may).
Private Function SoD(v As Variant) As Double
    If IsError(v) Then
        SoD = 0
    ElseIf IsEmpty(v) Then
        SoD = 0
    ElseIf VarType(v) = vbString Then
        SoD = 0
    Else
        SoD = CDbl(v)
    End If
End Function


' Doc du lieu tiet dien sau khi da Calculate (thep, tho, vat lieu khong phu thuoc noi luc).
Public Sub NapTietDien()
    Dim a As Variant, b As Variant, c As Variant, i As Long, k As Variant
    a = Nm("F_X_Q").Value2: b = Nm("F_Y_Q").Value2: c = Nm("F_A_Q").Value2
    nTho = UBound(a, 1)
    ReDim fX(1 To nTho): ReDim fY(1 To nTho): ReDim fA(1 To nTho)
    For i = 1 To nTho
        fX(i) = SoD(a(i, 1)): fY(i) = SoD(b(i, 1)): fA(i) = SoD(c(i, 1))
    Next i
    a = Nm("B_X_Q").Value2: b = Nm("B_Y_Q").Value2: c = Nm("B_A_Q").Value2
    nThep = UBound(a, 1)
    ReDim bXX(1 To nThep): ReDim bYY(1 To nThep): ReDim bAA(1 To nThep)
    coDem = False: IsX = 0: IsY = 0
    For i = 1 To nThep
        bXX(i) = SoD(a(i, 1)): bYY(i) = SoD(b(i, 1)): bAA(i) = SoD(c(i, 1))
        If Not (bAA(i) > 0) Then coDem = True
        IsX = IsX + bAA(i) * bXX(i) ^ 2: IsY = IsY + bAA(i) * bYY(i) ^ 2
    Next i
    cX = SoD(Nm("TD_Cx_Q").Value2): cY = SoD(Nm("TD_Cy_Q").Value2): tdH = SoD(Nm("TD_H_Q").Value2)
    psiX = SoD(Nm("TD_PsiX_Q").Value2): psiY = SoD(Nm("TD_PsiY_Q").Value2): phiL = SoD(Nm("TD_PhiL_Q").Value2)
    e0Hai = (CStr(Nm("TD_E0Hai_Q").Value2) = ChrW(67) & ChrW(243))   ' "Co" co dau
    Rb = SoD(Nm("VL_Rb_Q").Value2): Eb = SoD(Nm("VL_Eb_Q").Value2): Rs = SoD(Nm("VL_Rs_Q").Value2)
    Rsc = SoD(Nm("VL_Rsc_Q").Value2): Es = SoD(Nm("VL_Es_Q").Value2)
    eb0 = SoD(Nm("EPS_b0").Value2): eb1 = SoD(Nm("EPS_b1").Value2): eb2 = SoD(Nm("EPS_b2").Value2): esu = SoD(Nm("EPS_su").Value2)
    PI_ = WorksheetFunction.Pi()
    i = 0
    For Each k In Array(0.01, 0.02, 0.035, 0.05, 0.07, 0.09, 0.11, 0.13, 0.15, 0.18, 0.21, 0.24, 0.27, 0.3, 0.34, 0.38, 0.42, 0.46, 0.5, _
                        0.55, 0.6, 0.65, 0.7, 0.75, 0.8, 0.85, 0.9, 0.95, 1, 1.06, 1.13, 1.22, 1.35, 1.55, 1.9, 2.6, 4.5, 20)
        i = i + 1: KS(i) = CDbl(k)
    Next k
    mNapRoi = True
End Sub

' Mot hang cua TT: goc P, he so k. Ghi eN, eM33, eM22 (va U, V, W cho ket qua).
Private Sub DanhGia(ByVal P As Double, ByVal k As Double)
    Dim Q As Double, R As Double, S As Double, T As Double, U As Double, V As Double, W As Double, ebu As Double
    Dim i As Long, x As Double, tb As Double, cc As Double, ca As Double, sg As Double, tr As Double
    Dim sN As Double, s33 As Double, s22 As Double, bN As Double, b33 As Double, b22 As Double
    Q = Sin(P): R = Cos(P)
    S = cX / 2 * Abs(Q) + cY / 2 * Abs(R)
    T = 2 * S
    U = k * T
    ' V = SUMPRODUCT(MAX((B_A>0)*(S-(B_X*Q+B_Y*R))))
    If coDem Then V = 0 Else V = -1E+307
    For i = 1 To nThep
        If bAA(i) > 0 Then
            x = S - (bXX(i) * Q + bYY(i) * R)
            If x > V Then V = x
        End If
    Next i
    If U > T Then ebu = eb2 - (eb2 - eb0) * (1 - T / U) Else ebu = eb2
    If V > U Then
        W = esu * U / (V - U)
        If ebu < W Then W = ebu
    Else
        W = ebu
    End If
    ' be tong: (1+|t|-|t-1|)/2*F_A*F_Y ; t = W*(1-(S-(X*Q+Y*R))/U)/eps_b1 ; t <= 0 cho dung 0
    sN = 0: s33 = 0: s22 = 0
    For i = 1 To nTho
        tb = W * (1 - (S - (fX(i) * Q + fY(i) * R)) / U) / eb1
        If tb > 0 Then
            cc = (1 + Abs(tb) - Abs(tb - 1)) / 2
            ca = cc * fA(i)
            sN = sN + ca: s33 = s33 + ca * fY(i): s22 = s22 + ca * fX(i)
        End If
    Next i
    ' thep: ((Rsc-Rs+|Es*W*(..)+Rs|-|Es*W*(..)-Rsc|)/2 - Rb*(1+|t|-|t-1|)/2)*B_A*B_Y
    bN = 0: b33 = 0: b22 = 0
    For i = 1 To nThep
        tr = 1 - (S - (bXX(i) * Q + bYY(i) * R)) / U
        x = Es * W * tr
        tb = W * tr / eb1
        sg = (Rsc - Rs + Abs(x + Rs) - Abs(x - Rsc)) / 2 - Rb * (1 + Abs(tb) - Abs(tb - 1)) / 2
        ca = sg * bAA(i)
        bN = bN + ca: b33 = b33 + ca * bYY(i): b22 = b22 + ca * bXX(i)
    Next i
    eN = (Rb * sN + bN) / 1000
    eM33 = (Rb * s33 + b33) / 1000000
    eM22 = (Rb * s22 + b22) / 1000000
    eP = P: eU = U: eV = V: eW = W
End Sub

' IFERROR(ATAN2(x, y), 0) nhu Excel
Private Function Atan2E(ByVal x As Double, ByVal y As Double) As Double
    If x = 0 And y = 0 Then Atan2E = 0 Else Atan2E = WorksheetFunction.Atan2(x, y)
End Function

' Mot diem tren kinh tuyen goc beta: do goc 18 lan (19 lan danh gia).
Private Sub Diem(ByVal k As Double, ByVal beta As Double)
    Dim lo As Double, hi As Double, P As Double, s As Long
    lo = 0: hi = PI_ / 2
    P = (lo + hi) / 2
    DanhGia P, k
    For s = 1 To NIN
        If Atan2E(eM33, eM22) < beta Then lo = P Else hi = P
        P = (lo + hi) / 2
        DanhGia P, k
    Next s
End Sub

' Tinh mot to hop. N (kN, nen duong), M33, M22 (kN.m). Tra mang 0..13:
' 0 etaX, 1 etaY, 2 M22*, 3 M33*, 4 Md, 5 NB, 6 MB, 7 FS, 8 k, 9 theta (do), 10 x, 11 eb, 12 es, 13 beta (do)
' Gia tri chu ("N>=Ncr", "-") tra ve dang chuoi ma: "NCR", "-"; loi tra "-".
Public Function TinhVBA(ByVal Nn As Double, ByVal M33 As Double, ByVal M22 As Double) As Variant
    Dim r(0 To 13) As Variant, i As Long, d As Long
    Dim Cc As Double, Bb As Double, aM As Double, L0 As Double, ii As Double, lam As Double, ea As Double, e As Double
    Dim e0 As Double, de As Double, kb As Double, II_ As Double, Is_ As Double, DD As Double, Ncr As Double
    Dim eta(0 To 1) As Variant, ms(0 To 1) As Variant, md As Variant, beta As Double, ah As Double, j As Long
    Dim klo As Double, khi As Double, k As Double, mb As Double
    If Not mNapRoi Then NapTietDien
    On Error GoTo Loi
    For d = 0 To 1
        If d = 0 Then
            Cc = cX: Bb = cY: aM = Abs(M22): L0 = psiX * tdH: Is_ = IsX
        Else
            Cc = cY: Bb = cX: aM = Abs(M33): L0 = psiY * tdH: Is_ = IsY
        End If
        ii = Cc / Sqr(12)
        lam = L0 / ii
        ea = tdH / 600
        If Cc / 30 > ea Then ea = Cc / 30
        If 10 > ea Then ea = 10
        If Nn > 0 Then e = aM / Nn * 1000 Else e = 0
        If e0Hai Or e > 0 Then
            If e > ea Then e0 = e Else e0 = ea
        Else
            e0 = 0
        End If
        If Nn <= 0 Then
            eta(d) = 1#
        ElseIf lam <= 14 Then
            eta(d) = 1#
        Else
            de = e0 / Cc
            If de < 0.15 Then de = 0.15
            If de > 1.5 Then de = 1.5
            kb = 0.15 / (phiL * (0.3 + de))
            II_ = Bb * Cc ^ 3 / 12
            DD = kb * Eb * II_ + 0.7 * Es * Is_
            Ncr = PI_ ^ 2 * DD / L0 ^ 2 / 1000
            If Nn < Ncr Then eta(d) = 1 / (1 - Nn / Ncr) Else eta(d) = "NCR"
        End If
        If Nn <= 0 Then
            ms(d) = aM
        ElseIf LaSo(eta(d)) Then
            ms(d) = Nn * eta(d) * e0 / 1000
        Else
            ms(d) = "-"
        End If
    Next d
    r(0) = eta(0): r(1) = eta(1): r(2) = ms(0): r(3) = ms(1)
    If LaSo(ms(0)) And LaSo(ms(1)) Then
        md = Sqr(ms(1) ^ 2 + ms(0) ^ 2)
        beta = Atan2E(ms(1), ms(0))
        If ms(1) = 0 And ms(0) = 0 Then r(13) = "-" Else r(13) = WorksheetFunction.Degrees(beta)
    Else
        md = "-": beta = 0: r(13) = "-"
    End If
    r(4) = md
    For i = 5 To 12: r(i) = "-": Next i
    If Not LaSo(md) Then GoTo Xong
    ' kinh tuyen: diem dau tien co N_j*Md - M_j*N >= 0 (MATCH tren AH4:AH41)
    j = 0
    For i = 1 To 38
        Diem KS(i), beta
        ah = eN * md - Sqr(eM33 * eM33 + eM22 * eM22) * Nn
        If ah >= 0 Then j = i: Exit For
    Next i
    If j = 0 Then GoTo Xong          ' #N/A trong Excel
    If j = 1 Then klo = KS(1) / 10 Else klo = KS(j - 1)
    khi = KS(j)
    For i = 1 To NOUT
        k = Sqr(klo * khi)
        Diem k, beta
        If i < NOUT Then
            ah = eN * md - Sqr(eM33 * eM33 + eM22 * eM22) * Nn
            If ah < 0 Then klo = k Else khi = k
        End If
    Next i
    mb = Sqr(eM33 * eM33 + eM22 * eM22)
    r(5) = eN: r(6) = mb
    If md > 0 Then r(7) = mb / md Else r(7) = "-"
    r(8) = k: r(9) = WorksheetFunction.Degrees(eP): r(10) = eU: r(11) = eW: r(12) = eW * (eV - eU) / eU
Xong:
    TinhVBA = r
    Exit Function
Loi:
    For i = 0 To 13
        If IsEmpty(r(i)) Then r(i) = "-"
    Next i
    For i = 5 To 12: r(i) = "-": Next i
    TinhVBA = r
End Function

' Chuoi ma cua TinhVBA -> chu hien tren bang (nhu cong thuc TinhCot)
Private Function ChuVBA(x As Variant) As Variant
    If VarType(x) = vbString Then
        If x = "NCR" Then ChuVBA = "N≥Ncr" Else ChuVBA = "—"
    Else
        ChuVBA = x
    End If
End Function
'''

THAY = [
    # Excel ngam: hoi WMI "Excel chinh con song" toi da 10 giay mot lan (truoc day hoi o moi khoi, ke ca khoi da bi nhan:
    # voi bo tinh VBA nhanh, viec nay lam Excel ngam cham gap 3 lan)
    (r'''    Dim t0 As Double, soKhoi As Long, dung As Boolean
''',
     r'''    Dim t0 As Double, soKhoi As Long, dung As Boolean, tKiem As Double
'''),
    (r'''        If NgayTaoPid(mPidChinh) <> mNgayChinh Then Exit For
''',
     r'''        If GiayNay() - tKiem > 10 Then
            If NgayTaoPid(mPidChinh) <> mNgayChinh Then Exit For
            tKiem = GiayNay()
        End If
'''),
    (r'''' C01 ban 2: tinh nhieu to hop noi luc cot, vach bang dung cac cong thuc cua TinhCot/TT (ban sao an TinhCot_NL, TT_NL).
' Khong ghi vao TinhCot, TT. Moi to hop: ghi N, M3, M2 vao TinhCot_NL, Calculate, doc FS.''',
     r'''' C01 ban 4: tinh nhieu to hop noi luc cot, vach. Moi to hop tinh bang VBA (TinhVBA, cuoi module) chep dung tung cong thuc
' cua TinhCot/TT. To hop nguy hiem nhat ghi vao TinhCot_NL, Excel tinh bang cong thuc, doi chieu FS. Khong ghi vao TinhCot, TT.'''),
    # khai bao bien cua bo tinh: ngay sau bien cua Excel ngam
    (r'''Private mThuMuc As String, mSo As Long, mPidChinh As Long, mNgayChinh As String
''',
     r'''Private mThuMuc As String, mSo As Long, mPidChinh As Long, mNgayChinh As String
@@KHAI_BAO@@'''),
    (r'''    Dim p As Variant, m2 As Variant, m3 As Variant, m2s As Variant, m3s As Variant, md As Variant, fs As Variant, b As Double
''',
     r'''    Dim p As Variant, m2 As Variant, m3 As Variant, m2s As Variant, m3s As Variant, md As Variant, fs As Variant, b As Double, r As Variant
'''),
    (r'''        Nm("NL_N_Q").Value2 = -p: Nm("NL_M33_Q").Value2 = m3: Nm("NL_M22_Q").Value2 = m2
        Nm("TOHOP_Q").Value2 = CStr(v(i, 3)) & " — " & CStr(v(i, 1)) & " " & CStr(v(i, 2))
        Application.Calculate
        kq(i, 9) = -p
        kq(i, 10) = Nm("ETA_X_Q").Value2: kq(i, 11) = Nm("ETA_Y_Q").Value2
        m2s = Nm("NL_M22t_Q").Value2: m3s = Nm("NL_M33t_Q").Value2: md = Nm("NL_Md_Q").Value2
''',
     r'''        r = TinhVBA(-p, m3, m2)
        kq(i, 9) = -p
        kq(i, 10) = ChuVBA(r(0)): kq(i, 11) = ChuVBA(r(1))
        m2s = ChuVBA(r(2)): m3s = ChuVBA(r(3)): md = ChuVBA(r(4))
'''),
    (r'''        fs = Nm("KQ_FS_Q").Value2
        If LaSo(fs) Then
            kq(i, 17) = Nm("TT_NB_Q").Value2: kq(i, 18) = Nm("TT_MB_Q").Value2: kq(i, 19) = fs
''',
     r'''        fs = r(7)
        If LaSo(fs) Then
            kq(i, 17) = r(5): kq(i, 18) = r(6): kq(i, 19) = fs
'''),
    (r'''    Dim rN As Range, rM3 As Range, rM2 As Range, rTH As Range, mSoMax As Long, mtCu As Long, mtSo As Long
''',
     r'''    Dim rN As Range, rM3 As Range, rM2 As Range, rTH As Range, mSoMax As Long, mtCu As Long, mtSo As Long
    Dim rr As Variant, fsF As Variant, sKiem As String, tgian As Double
'''),
    (r'''        If g = 0 Then tg = Timer - t1
''',
     r'''        If g = 0 Then
            ' nap tiet dien cho bo tinh VBA (moi lan chay: thong so cot co the vua doi), do thoi gian mot to hop
            NapTietDien
            t1 = Timer
            For i = 1 To n
                If LaSo(v(i, 4)) And LaSo(v(i, 5)) And LaSo(v(i, 6)) Then rr = TinhVBA(-v(i, 4), v(i, 6), v(i, 5)): Exit For
            Next i
            tg = Timer - t1
        End If
'''),
    (r'''            If tg < 0.05 Then tg = 0.05
''',
     r'''            If tg < 0.02 Then tg = 0.02
'''),
    # Excel ngam: nap tiet dien truoc khi tinh
    (r'''    Application.Calculation = xlCalculationManual
    v = DocNoiLuc(ThisWorkbook.Worksheets("NoiLuc"))
''',
     r'''    Application.Calculation = xlCalculationManual
    Application.Calculate
    NapTietDien
    v = DocNoiLuc(ThisWorkbook.Worksheets("NoiLuc"))
'''),
    (r'''        Application.Calculate
        wsR.ChartObjects("BD_NH").Chart.ChartTitle.Text = "Góc nguy hiểm nhất β = "''',
     r'''        Application.Calculate
        ' doi chieu: to hop nguy hiem nhat tinh lai bang cong thuc TinhCot_NL/TT_NL
        fsF = Nm("KQ_FS_Q").Value2
        If LaSo(fsF) Then
            If Abs(fsF - kq(iMin, 19)) <= 0.000000001 * Abs(fsF) Then
                sKiem = " Tổ hợp nguy hiểm nhất tính lại bằng công thức Excel: FS khớp."
            Else
                sKiem = " CẢNH BÁO: tổ hợp nguy hiểm nhất tính lại bằng công thức Excel ra FS = " & Format(fsF, "0.0000") & _
                        ", VBA ra " & Format(kq(iMin, 19), "0.0000") & ". Báo người lập bảng tính."
            End If
            NhatKy "doi chieu to hop nguy hiem: cong thuc " & CStr(fsF) & ", VBA " & CStr(kq(iMin, 19))
        Else
            sKiem = " CẢNH BÁO: tổ hợp nguy hiểm nhất tính lại bằng công thức Excel không ra FS. Báo người lập bảng tính."
            NhatKy "doi chieu to hop nguy hiem: cong thuc khong ra so, VBA " & CStr(kq(iMin, 19))
        End If
        wsR.ChartObjects("BD_NH").Chart.ChartTitle.Text = "Góc nguy hiểm nhất β = "'''),
    (r'''    s = IIf(dung, "Đã dừng, có kết quả ", "Xong ") & Format(cnt, "#,##0") & "/" & Format(n, "#,##0") & " tổ hợp trong " & _
        Format((GiayNay() - t0) / 60, "0.0") & " phút" & IIf(mSoMax > 0, " (" & (mSoMax + 1) & " Excel song song)", "") & "."
''',
     r'''    tgian = GiayNay() - t0
    s = IIf(dung, "Đã dừng, có kết quả ", "Xong ") & Format(cnt, "#,##0") & "/" & Format(n, "#,##0") & " tổ hợp trong " & _
        IIf(tgian < 120, Format(tgian, "0") & " giây", Format(tgian / 60, "0.0") & " phút") & _
        IIf(mSoMax > 0, " (" & (mSoMax + 1) & " Excel song song)", "") & "." & sKiem
'''),
    (r'''    If hoi Then MsgBox wsN.Range("B6").Value2, vbInformation, "C01 nhiều tổ hợp"
    Exit Function''',
     r'''    If hoi Then MsgBox wsN.Range("B6").Value2, IIf(InStr(sKiem, "CẢNH BÁO") > 0, vbExclamation, vbInformation), "C01 nhiều tổ hợp"
    Exit Function'''),
]


def ap_dung(vba, nguong_ss=None, hs_ss=None, nguong_hoi=None):
    """Trả VBA bản 4 từ VBA bản 3. nguong_ss: số tổ hợp tối thiểu để mở Excel ngầm; hs_ss: hệ số thời gian dự kiến
    khi chạy song song; nguong_hoi: trên số tổ hợp này thì hỏi Tiếp tục / Hủy."""
    for cu, moi in THAY:
        assert vba.count(cu) == 1, ("bản 4: không thấy đúng một chỗ", cu[:90], vba.count(cu))
        vba = vba.replace(cu, moi.replace("@@KHAI_BAO@@", KHAI_BAO.lstrip("\n")))
    if nguong_ss is not None:
        cu = "Private Const NGUONG_SS As Long = 80\n"
        assert vba.count(cu) == 1
        vba = vba.replace(cu, f"Private Const NGUONG_SS As Long = {nguong_ss}\n")
    if nguong_hoi is not None:
        cu = "Private Const NGUONG As Long = 1000\n"
        assert vba.count(cu) == 1
        vba = vba.replace(cu, f"Private Const NGUONG As Long = {nguong_hoi}\n")
    if hs_ss is not None:
        cu = "IIf(soW > 0, 2.3 / (soW + 1), 1)"
        assert vba.count(cu) == 1
        vba = vba.replace(cu, f"IIf(soW > 0, {hs_ss} / (soW + 1), 1)")
    return vba.rstrip() + "\n" + THU_TUC
