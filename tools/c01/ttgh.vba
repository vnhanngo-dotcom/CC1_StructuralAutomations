' ---------- Rev05: hinh trang thai gioi han (TTGH) ----------
' (Report khong co hinh nay: bo theo gop y 07/12/2026.)
' TinhCot_NL (canh muc IV): to hop dang xet o muc I, so lieu lay tu TT_NL (TT_Theta_Q, TT_x_Q, TT_eb_Q, TT_es_Q,
'   thanh thep B_X_Q, B_Y_Q, B_A_Q nhu cong thuc TT_NL). Ve lai khi doi to hop (Worksheet_Calculate goi VeTTGHNL) va cuoi ChayNL. Nhom hinh "TTGH_NL".
' Ve bang VeHinhTTGH: vung be tong nen, truc trung hoa, thanh thep nen / keo, so lieu.
' (Chu co dau duoc dung_rev05.ps1 doi sang ChrW truoc khi nap vao module C01_NhieuToHop.)

' TinhCot_NL: to hop dang xet, so lieu tu TT_NL. buoc = True: ve lai du so lieu khong doi.
Public Sub VeTTGHNL(Optional ByVal buoc As Boolean = False)
    Static khoa As String
    Dim ws As Worksheet, wsT As Worksheet, sh As Shape, vTh As Variant, vU As Variant, vEb As Variant, vEs As Variant, vFS As Variant
    Dim hX As Variant, hY As Variant, nhan As String, k As String, v As Variant, nB As Long, i As Long, n As Long, coKQ As Boolean
    Dim tX() As Double, tY() As Double, tA() As Double, vX As Variant, vY As Variant, vA As Variant
    Dim kh As Shape, r4 As Long, rK As Long
    If mDangChay And Not buoc Then Exit Sub
    On Error GoTo Thoat
    Set ws = ThisWorkbook.Worksheets("TinhCot_NL"): Set wsT = ThisWorkbook.Worksheets("TT_NL")
    vTh = Nm("TT_Theta_Q").Value2: vU = Nm("TT_x_Q").Value2: vEb = Nm("TT_eb_Q").Value2: vEs = Nm("TT_es_Q").Value2
    vFS = Nm("KQ_FS_Q").Value2: hX = Nm("TD_Cx_Q").Value2: hY = Nm("TD_Cy_Q").Value2
    nhan = ws.Range("D8").Text & " | " & ws.Range("D9").Text & " | " & ws.Range("D10").Text & " | " & ws.Range("D11").Text
    ' thanh thep: cung vung ten ma cong thuc TT_NL dung (B_X_Q, B_Y_Q, B_A_Q)
    vX = Nm("B_X_Q").Value2: vY = Nm("B_Y_Q").Value2: vA = Nm("B_A_Q").Value2
    nB = UBound(vA, 1)
    ReDim v(1 To nB, 1 To 4)
    ' khung: tu hang duoi tieu de muc IV den het hang "Ket luan" (dat lai moi lan, vi hang co the gian cao khi chu xuong dong)
    r4 = 0: rK = 0
    For i = 1 To 300
        If r4 = 0 Then
            If Left$(CStr(ws.Cells(i, 2).Value2), 4) = "IV. " Then r4 = i
        ElseIf InStr(1, CStr(ws.Cells(i, 2).Value2), "Kết luận") = 1 Then
            rK = i: Exit For
        End If
    Next i
    Set kh = ws.Shapes("TTGH_NL_KHUNG")
    If r4 > 0 And rK > r4 Then DatKhung ws, kh, r4 + 1, rK
    k = CStr(vTh) & "|" & CStr(vU) & "|" & CStr(vEb) & "|" & CStr(vEs) & "|" & CStr(vFS) & "|" & nhan & "|" & CStr(hX) & "|" & CStr(hY) & _
        "|" & CStr(kh.Top) & "|" & CStr(kh.Height)
    For i = 1 To nB
        v(i, 1) = vX(i, 1): v(i, 2) = vY(i, 1): v(i, 4) = vA(i, 1)
        If LaSo(vA(i, 1)) Then
            If vA(i, 1) > 0 Then k = k & "|" & CStr(vX(i, 1)) & "," & CStr(vY(i, 1)) & "," & CStr(vA(i, 1))
        End If
    Next i
    If Not buoc And k = khoa Then
        Set sh = Nothing
        On Error Resume Next
        Set sh = ws.Shapes("TTGH_NL")
        On Error GoTo Thoat
        If Not sh Is Nothing Then Exit Sub
    End If
    khoa = k
    ReDim tX(1 To UBound(v, 1)): ReDim tY(1 To UBound(v, 1)): ReDim tA(1 To UBound(v, 1))
    For i = 1 To UBound(v, 1)
        If LaSo(v(i, 1)) And LaSo(v(i, 2)) And LaSo(v(i, 4)) Then
            If v(i, 4) > 0 Then n = n + 1: tX(n) = v(i, 1): tY(n) = v(i, 2): tA(n) = v(i, 4)
        End If
    Next i
    coKQ = LaSo(vTh) And LaSo(vU) And LaSo(vEb) And LaSo(vEs) And LaSo(vFS) And LaSo(hX) And LaSo(hY)
    If coKQ Then coKQ = (vU > 0 And hX > 0 And hY > 0)
    If coKQ Then
        VeHinhTTGH ws, "TTGH_NL", "TTGH_NL_KHUNG", "Trạng thái giới hạn của tổ hợp đang xét (mục I)", True, _
                   vTh * Pi180() / 180, vU, vEb, vEs, vFS, nhan, hX, hY, tX, tY, tA, n
    Else
        VeHinhTTGH ws, "TTGH_NL", "TTGH_NL_KHUNG", "Trạng thái giới hạn của tổ hợp đang xét (mục I)", False, _
                   0, 0, 0, 0, 0, "", 0, 0, Empty, Empty, Empty, 0
    End If
Thoat:
End Sub

' Ve trong khung (hinh chu nhat an) tenKhung, gom thanh nhom tenNhom.
' vTh: goc truc trung hoa (rad, sin theo X, cos theo Y), vU: chieu cao vung nen x (mm), vEb, vEs: bien dang,
' hX, hY: canh tiet dien (mm), tX, tY, tA: toa do (mm) va dien tich thanh thep (1..nT0).
Private Sub VeHinhTTGH(ws As Worksheet, ByVal tenNhom As String, ByVal tenKhung As String, ByVal tieuDe As String, _
                       ByVal coKQ As Boolean, ByVal vTh As Double, ByVal vU As Double, ByVal vEb As Double, ByVal vEs As Double, _
                       ByVal vFS As Double, ByVal nhan As String, ByVal hX As Double, ByVal hY As Double, _
                       ByVal tX As Variant, ByVal tY As Variant, ByVal tA As Variant, ByVal nT0 As Long)
    Dim kh As Shape, sh As Shape, ten() As Variant, nT As Long, fnt As String
    Dim x0 As Double, y0 As Double, w As Double, h As Double, dx As Double, dy As Double, dw As Double, dh As Double
    Dim sc As Double, cx0 As Double, cy0 As Double, a As Double, b As Double
    Dim qS As Double, qC As Double, sM As Double, c0 As Double, i As Long, j As Long
    Dim px(1 To 4) As Double, py(1 To 4) As Double, qx(1 To 8) As Double, qy(1 To 8) As Double, nq As Long
    Dim fi As Double, fj As Double, t As Double, ix(1 To 2) As Double, iy(1 To 2) As Double, ni As Long
    Dim ff As FreeformBuilder, tr As Double, dd As Double, txt As String, k As Long

    On Error Resume Next
    ws.Shapes(tenNhom).Delete
    Set kh = ws.Shapes(tenKhung)
    On Error GoTo Thoat
    If kh Is Nothing Then Exit Sub
    x0 = kh.Left: y0 = kh.Top: w = kh.Width: h = kh.Height
    fnt = ws.Range("B9").Font.Name
    ReDim ten(0 To 199)

    Set sh = ChuHinh(ws, x0, y0, w, 12, tieuDe, 8, True, fnt)
    ten(nT) = sh.Name: nT = nT + 1
    If Not coKQ Then
        Set sh = ChuHinh(ws, x0, y0 + 16, w, 12, "Chưa có tổ hợp tính được FS.", 7, False, fnt)
        ten(nT) = sh.Name: nT = nT + 1
        GoTo Nhom
    End If

    qS = Sin(vTh): qC = Cos(vTh): sM = hX / 2 * Abs(qS) + hY / 2 * Abs(qC): c0 = sM - vU
    a = hX / 2: b = hY / 2
    dx = x0 + 4: dy = y0 + 18: dw = w * 0.5 - 8: dh = h - 22
    sc = dw / hX
    If dh / hY < sc Then sc = dh / hY
    cx0 = dx + dw / 2: cy0 = dy + dh / 2

    ' vung be tong nen: phan tiet dien co x*sin + y*cos >= S - x
    px(1) = -a: py(1) = -b: px(2) = a: py(2) = -b: px(3) = a: py(3) = b: px(4) = -a: py(4) = b
    For i = 1 To 4
        j = i Mod 4 + 1
        fi = px(i) * qS + py(i) * qC - c0: fj = px(j) * qS + py(j) * qC - c0
        If fi >= 0 Then nq = nq + 1: qx(nq) = px(i): qy(nq) = py(i)
        If (fi >= 0) <> (fj >= 0) Then
            t = fi / (fi - fj)
            nq = nq + 1: qx(nq) = px(i) + t * (px(j) - px(i)): qy(nq) = py(i) + t * (py(j) - py(i))
            If ni < 2 Then ni = ni + 1: ix(ni) = qx(nq): iy(ni) = qy(nq)
        End If
    Next i
    If nq >= 3 Then
        Set ff = ws.Shapes.BuildFreeform(msoEditingAuto, cx0 + qx(1) * sc, cy0 - qy(1) * sc)
        For i = 2 To nq
            ff.AddNodes msoSegmentLine, msoEditingAuto, cx0 + qx(i) * sc, cy0 - qy(i) * sc
        Next i
        ff.AddNodes msoSegmentLine, msoEditingAuto, cx0 + qx(1) * sc, cy0 - qy(1) * sc
        Set sh = ff.ConvertToShape
        sh.Fill.ForeColor.RGB = RGB(248, 203, 173): sh.Line.Visible = msoFalse
        ten(nT) = sh.Name: nT = nT + 1
    End If
    ' tiet dien
    Set sh = ws.Shapes.AddShape(msoShapeRectangle, cx0 - a * sc, cy0 - b * sc, hX * sc, hY * sc)
    sh.Fill.Visible = msoFalse: sh.Line.ForeColor.RGB = RGB(64, 64, 64): sh.Line.Weight = 1
    ten(nT) = sh.Name: nT = nT + 1
    ' truc trung hoa
    If ni = 2 Then
        Set sh = ws.Shapes.AddLine(cx0 + ix(1) * sc, cy0 - iy(1) * sc, cx0 + ix(2) * sc, cy0 - iy(2) * sc)
        sh.Line.ForeColor.RGB = RGB(192, 0, 0): sh.Line.DashStyle = msoLineDash: sh.Line.Weight = 1.25
        ten(nT) = sh.Name: nT = nT + 1
    End If
    ' thep: nen (do) / keo (xanh) theo bien dang tai thanh
    For i = 1 To nT0
        If tA(i) > 0 And nT < 199 Then
            tr = 1 - (sM - (tX(i) * qS + tY(i) * qC)) / vU
            dd = Sqr(4 * tA(i) / Pi180()) * sc
            If dd < 3.5 Then dd = 3.5
            Set sh = ws.Shapes.AddShape(msoShapeOval, cx0 + tX(i) * sc - dd / 2, cy0 - tY(i) * sc - dd / 2, dd, dd)
            sh.Line.Visible = msoFalse
            If tr > 0 Then sh.Fill.ForeColor.RGB = RGB(192, 0, 0) Else sh.Fill.ForeColor.RGB = RGB(31, 78, 160)
            ten(nT) = sh.Name: nT = nT + 1
        End If
    Next i
    ' so lieu
    txt = "Tổ hợp: " & nhan & vbLf & _
        "θ = " & Format(vTh * 180 / Pi180(), "0.0") & "° (trục trung hòa)" & vbLf & _
        "x = " & Format(vU, "0") & " mm" & IIf(vU >= 2 * sM, " ≥ h: nén toàn bộ", "") & vbLf & _
        "εb,max = " & Format(vEb, "0.00000") & vbLf & _
        IIf(vEs > 0, "εs,max = " & Format(vEs, "0.00000") & " (kéo)", "Không có thanh thép chịu kéo") & vbLf & _
        "FS = " & Format(vFS, "0.000") & vbLf & vbLf & _
        "■ Bê tông vùng nén" & vbLf & "● Thép chịu nén" & vbLf & "● Thép chịu kéo" & vbLf & "– – Trục trung hòa"
    Set sh = ChuHinh(ws, dx + dw + 6, dy, x0 + w - (dx + dw + 6), dh, txt, 7, False, fnt)
    With sh.TextFrame2.TextRange
        k = InStr(txt, "■"): If k > 0 Then .Characters(k, 1).Font.Fill.ForeColor.RGB = RGB(248, 203, 173)
        k = InStr(txt, "● Thép chịu nén"): If k > 0 Then .Characters(k, 1).Font.Fill.ForeColor.RGB = RGB(192, 0, 0)
        k = InStr(txt, "● Thép chịu kéo"): If k > 0 Then .Characters(k, 1).Font.Fill.ForeColor.RGB = RGB(31, 78, 160)
        k = InStr(txt, "– –"): If k > 0 Then .Characters(k, 3).Font.Fill.ForeColor.RGB = RGB(192, 0, 0)
    End With
    ten(nT) = sh.Name: nT = nT + 1
Nhom:
    ReDim Preserve ten(0 To nT - 1)
    Set sh = ws.Shapes.Range(ten).Group
    sh.Name = tenNhom: sh.Placement = xlMove
Thoat:
End Sub

' Dat khung phu hang rTren..rDuoi. Excel ve hang theo luoi diem anh nen vi tri thuc cua hang co the lech voi Rows().Top
' (cang xuong duoi cang lech): dat theo Top roi chinh lai den khi TopLeftCell / BottomRightCell dung hang.
Private Sub DatKhung(ws As Worksheet, kh As Shape, ByVal rTren As Long, ByVal rDuoi As Long)
    Dim it As Long, rr As Long, y As Double
    kh.Top = ws.Rows(rTren).Top + 2
    For it = 1 To 8
        rr = kh.TopLeftCell.Row
        If rr = rTren Then Exit For
        y = kh.Top - (ws.Rows(rr).Top - ws.Rows(rTren).Top)
        If rr < rTren Then y = y + 1
        If y < 0 Then y = 0
        kh.Top = y
    Next it
    kh.Height = ws.Rows(rDuoi + 1).Top - ws.Rows(rTren).Top - 4
    For it = 1 To 8
        rr = kh.BottomRightCell.Row
        If rr = rDuoi Then Exit For
        y = kh.Height - (ws.Rows(rr).Top - ws.Rows(rDuoi).Top)
        If rr < rDuoi Then y = y + 1
        If y < 20 Then y = 20
        kh.Height = y
    Next it
End Sub

Private Function Pi180() As Double
    Pi180 = 4 * Atn(1)
End Function

Private Function ChuHinh(ws As Worksheet, ByVal x As Double, ByVal y As Double, ByVal w As Double, ByVal h As Double, _
                         ByVal s As String, ByVal cs As Single, ByVal dam As Boolean, ByVal fnt As String) As Shape
    Dim sh As Shape
    Set sh = ws.Shapes.AddTextbox(msoTextOrientationHorizontal, x, y, w, h)
    sh.Fill.Visible = msoFalse: sh.Line.Visible = msoFalse
    With sh.TextFrame2
        .MarginLeft = 1: .MarginRight = 1: .MarginTop = 0: .MarginBottom = 0
        .WordWrap = msoTrue: .AutoSize = msoAutoSizeNone
        .TextRange.Text = s
        .TextRange.Font.Size = cs: .TextRange.Font.Bold = IIf(dam, msoTrue, msoFalse): .TextRange.Font.Name = fnt
        .TextRange.Font.Fill.ForeColor.RGB = RGB(38, 38, 38)
    End With
    Set ChuHinh = sh
End Function
