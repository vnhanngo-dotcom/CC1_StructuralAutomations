' ---------- Rev05: kiem tra chiu cat (TCVN 5574:2018 muc 8.1.3), moi to hop ----------
' Cach tinh: docs/tinh-toan/TCVN/C01_TCVN_04_ChiuCat.md (chot 07/12/2026). Giong cong thuc Excel muc V cua TinhCot / TinhCot_NL.
'   Qx = |V3|: b = Cy, h = Cx, nsw = nswX.  Qy = |V2|: b = Cx, h = Cy, nsw = nswY.
'   h0 = h - c - dsw - d/2.  sigma = P / A (A + Es/Eb.As khi mu > 3 %), P theo ETABS (am: nen).
'   phi_n: nen theo TCVN 8.1.3.3.2; keo: 1 - sigma_t/(2Rbt) >= 0 (sigma_t > Rbt: muon SP 63.13330.2018 sua doi 2, 8.1.34).
'   (88) Qb,max = 0,3.phi_n.Rb.b.h0.  (94) Qb,1 = 0,5.phi_n.Rbt.b.h0.  (92) qsw = Rsw.nsw.Asw/s.
'   (96) qsw >= 0,25.Rbt.b va (98) s <= Rbt.b.h0^2/Q: khong dat thi Qsw,1 = 0 (nhu DCE).  (95) Qsw,1 = qsw.h0.
'   Ti so = max(Q/Qb,max; Q/[Q] voi s1; Q/[Q] voi s2).  10.3.4.3: Q > Qb,1 thi max(s1, s2) <= min(0,5h0; 300).
' KetQua cot U..AA. Goi cuoi ChayNL. Doi chieu voi TinhCot_NL (to hop dang chon) bang ten KQ_CatX_Q, KQ_CatY_Q.
Private Const KQ_CAT_C0 As Long = 21

Private Function CatMot(ByVal P As Double, ByVal Q As Double, ByVal b As Double, ByVal h As Double, ByVal nsw As Double, _
        ByVal tc As Variant, phiN As Double, ok3 As Boolean, ghi As String) As Double
    ' tc: Array(Cx, Cy, c, d, dsw, s1, s2, Rb, Rbt, Rsw, Es, Eb, As)
    Dim h0 As Double, A As Double, sg As Double, st As Double, qb88 As Double, qb1 As Double, asw As Double
    Dim q1 As Double, q2 As Double, lim As Double, smax As Double, qs1 As Double, qs2 As Double, r As Double, rr As Double
    h0 = h - tc(2) - tc(4) - tc(3) / 2
    A = tc(0) * tc(1)
    If tc(12) / A > 0.03 Then A = A + tc(10) / tc(11) * tc(12)
    sg = P * 1000 / A
    If sg <= 0 Then
        st = -sg
        If st <= 0.25 * tc(7) Then
            phiN = 1 + st / tc(7)
        ElseIf st <= 0.75 * tc(7) Then
            phiN = 1.25
        Else
            phiN = 5 * (1 - st / tc(7)): If phiN < 0 Then phiN = 0
        End If
    Else
        phiN = 1 - sg / (2 * tc(8)): If phiN < 0 Then phiN = 0
        If sg > tc(8) Then ghi = "σt > Rbt: φn theo SP 63.13330.2018 (sửa đổi 2) 8.1.34"
    End If
    qb88 = 0.3 * phiN * tc(7) * b * h0 / 1000
    qb1 = 0.5 * phiN * tc(8) * b * h0 / 1000
    asw = PI_C() * tc(4) ^ 2 / 4
    q1 = tc(9) * nsw * asw / tc(5): q2 = tc(9) * nsw * asw / tc(6)
    lim = 0.25 * tc(8) * b
    If Q > 0 Then smax = tc(8) * b * h0 ^ 2 / (Q * 1000) Else smax = 1E+300
    If q1 >= lim And tc(5) <= smax Then qs1 = q1 * h0 / 1000
    If q2 >= lim And tc(6) <= smax Then qs2 = q2 * h0 / 1000
    If qs1 = 0 Or qs2 = 0 Then
        If Len(ghi) > 0 Then ghi = ghi & "; "
        ghi = ghi & "không kể đai (96)/(98)"
    End If
    r = TiSo(Q, qb88)
    rr = TiSo(Q, qb1 + qs1): If rr > r Then r = rr
    rr = TiSo(Q, qb1 + qs2): If rr > r Then r = rr
    ok3 = True
    If Q > qb1 Then
        If Application.WorksheetFunction.Max(tc(5), tc(6)) > Application.WorksheetFunction.Min(0.5 * h0, 300) Then ok3 = False
    End If
    CatMot = r
End Function

Private Function TiSo(ByVal Q As Double, ByVal kn As Double) As Double
    If kn > 0 Then
        TiSo = Q / kn
    ElseIf Q > 0 Then
        TiSo = 999
    Else
        TiSo = 0
    End If
End Function

Private Function PI_C() As Double
    PI_C = 4 * Atn(1)
End Function

Public Sub TinhCatNL()
    Dim wsK As Worksheet, wsN As Worksheet, hR As Long, hdr As Variant, cV2 As Long, cV3 As Long
    Dim nK As Long, a As Variant, i As Long, dong As Long, dMax As Long, vv2 As Variant, vv3 As Variant
    Dim tc As Variant, out() As Variant, n As Long, P As Double, qx As Double, qy As Double
    Dim phX As Double, phY As Double, okX As Boolean, okY As Boolean, gX As String, gY As String, rX As Double, rY As Double
    Dim dongF As Variant, s As String, x As Variant, y As Variant, kq As String
    On Error GoTo Loi
    Set wsK = ThisWorkbook.Worksheets("KetQua"): Set wsN = ThisWorkbook.Worksheets("NoiLuc")
    nK = wsK.Cells(wsK.Rows.Count, 1).End(xlUp).Row
    With wsK.Range(wsK.Cells(R0_KQ, KQ_CAT_C0), wsK.Cells(Application.Max(R0_KQ, nK, wsK.Cells(wsK.Rows.Count, KQ_CAT_C0).End(xlUp).Row), KQ_CAT_C0 + 6))
        .ClearContents: .Borders.LineStyle = xlNone: .Font.Bold = False
    End With
    If nK < R0_KQ Then Exit Sub
    hR = HangTieuDe(wsN)
    If hR = 0 Then Exit Sub
    hdr = wsN.Range(wsN.Cells(hR, 1), wsN.Cells(hR, 60)).Value2
    cV2 = TimCot(hdr, "V2"): cV3 = TimCot(hdr, "V3")
    n = nK - R0_KQ + 1
    ReDim out(1 To n, 1 To 7)
    If cV2 = 0 Or cV3 = 0 Then
        out(1, 7) = "NoiLuc không có cột V2, V3: không tính cắt"
        wsK.Cells(R0_KQ, KQ_CAT_C0).Resize(n, 7).Value2 = out
        Exit Sub
    End If
    tc = Array(SoD(Nm("TD_Cx_Q").Value2), SoD(Nm("TD_Cy_Q").Value2), SoD(Nm("TD_c_Q").Value2), SoD(Nm("TD_d_Q").Value2), _
        SoD(Nm("TD_dsw_Q").Value2), SoD(Nm("TD_s1_Q").Value2), SoD(Nm("TD_s2_Q").Value2), SoD(Nm("VL_Rb_Q").Value2), _
        SoD(Nm("VL_Rbt_Q").Value2) * SoD(Nm("VL_gb1_Q").Value2), SoD(Nm("VL_Rsw_Q").Value2), SoD(Nm("VL_Es_Q").Value2), _
        SoD(Nm("VL_Eb_Q").Value2), SoD(Nm("TD_As_Q").Value2))
    a = wsK.Range(wsK.Cells(R0_KQ, 1), wsK.Cells(nK, 7)).Value2
    dMax = 0
    For i = 1 To n
        If LaSo(a(i, 2)) Then If a(i, 2) > dMax Then dMax = a(i, 2)
    Next i
    If dMax < 1 Then Exit Sub
    vv2 = wsN.Range(wsN.Cells(1, cV2), wsN.Cells(dMax, cV2)).Value2
    vv3 = wsN.Range(wsN.Cells(1, cV3), wsN.Cells(dMax, cV3)).Value2
    dongF = Nm("NL_Dong_Q").Value2
    For i = 1 To n
        If LaSo(a(i, 1)) And LaSo(a(i, 2)) And LaSo(a(i, 7)) Then
            dong = a(i, 2): P = a(i, 7)
            qx = Abs(SoD(vv3(dong, 1))): qy = Abs(SoD(vv2(dong, 1)))
            gX = "": gY = ""
            rX = CatMot(P, qx, tc(1), tc(0), SoD(Nm("TD_nswX_Q").Value2), tc, phX, okX, gX)
            rY = CatMot(P, qy, tc(0), tc(1), SoD(Nm("TD_nswY_Q").Value2), tc, phY, okY, gY)
            out(i, 1) = qx: out(i, 2) = qy: out(i, 3) = phX: out(i, 4) = rX: out(i, 5) = rY
            out(i, 6) = IIf(rX <= 1 And rY <= 1 And okX And okY, "OK", "Not OK")
            s = ""
            If Len(gX) > 0 Then s = "X: " & gX
            If Len(gY) > 0 Then s = s & IIf(Len(s) > 0, " | ", "") & "Y: " & gY
            If Not okX Then s = s & IIf(Len(s) > 0, " | ", "") & "X: bước đai > 10.3.4.3"
            If Not okY Then s = s & IIf(Len(s) > 0, " | ", "") & "Y: bước đai > 10.3.4.3"
            out(i, 7) = s
            If LaSo(dongF) Then
                If dong = dongF Then x = rX: y = rY
            End If
        End If
    Next i
    With wsK.Cells(R0_KQ, KQ_CAT_C0).Resize(n, 7)
        .Value2 = out
        .Borders.LineStyle = xlContinuous: .Borders.Color = RGB(224, 224, 220)
        .HorizontalAlignment = xlCenter
    End With
    wsK.Cells(R0_KQ, KQ_CAT_C0 + 6).Resize(n, 1).HorizontalAlignment = xlLeft
    ' doi chieu voi cong thuc Excel o TinhCot_NL (to hop dang chon)
    If Not IsEmpty(x) Then
        Application.Calculate
        If Abs(SoD(Nm("KQ_CatX_Q").Value2) - x) <= 0.000000001 * (1 + Abs(x)) And Abs(SoD(Nm("KQ_CatY_Q").Value2) - y) <= 0.000000001 * (1 + Abs(y)) Then
            kq = " Cắt: tổ hợp đang chọn ở TinhCot_NL tính lại bằng công thức Excel: tỉ số khớp."
        Else
            kq = " CẢNH BÁO cắt: TinhCot_NL ra " & Format(SoD(Nm("KQ_CatX_Q").Value2), "0.0000") & " | " & Format(SoD(Nm("KQ_CatY_Q").Value2), "0.0000") & _
                 ", VBA ra " & Format(x, "0.0000") & " | " & Format(y, "0.0000") & ". Báo người lập bảng tính."
        End If
        wsN.Range("B6").Value2 = CStr(wsN.Range("B6").Value2) & kq
        NhatKy "cat: TinhCot_NL " & CStr(Nm("KQ_CatX_Q").Value2) & " " & CStr(Nm("KQ_CatY_Q").Value2) & ", VBA " & CStr(x) & " " & CStr(y)
    End If
    Exit Sub
Loi:
    wsN.Range("B6").Value2 = CStr(wsN.Range("B6").Value2) & " Lỗi tính cắt " & Err.Number & ": " & Err.Description
End Sub
