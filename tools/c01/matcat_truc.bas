Attribute VB_Name = "C01_MatCat"
Option Explicit
' Truc bieu do mat cat cot: co dinh hai truc tu -L den L (L o TT/TT_NL!AU18, cung ti le X/Y)
' de chuoi "Moc X" (TT/TT_NL!AU19:AV20, x = -Cx/2 va Cx/2, y = -L) nam dung tren truc X:
' truc X hien them vach va so tai mep tiet dien (vd Cx = 300 -> -150, 150).
' Goi tu Worksheet_Calculate / Worksheet_Activate cua TinhCot, TinhCot_NL, Report.

Public Sub CanTrucMatCat(ByVal ws As Worksheet)
    Dim co As ChartObject, f As String
    On Error GoTo Thoat
    For Each co In ws.ChartObjects
        If co.Chart.SeriesCollection.Count >= 1 Then
            f = co.Chart.SeriesCollection(1).Formula
            If InStr(f, "TT_NL!$AU$2:") > 0 Then
                DatTruc co.Chart, ThisWorkbook.Worksheets("TT_NL")
            ElseIf InStr(f, "TT!$AU$2:") > 0 Then
                DatTruc co.Chart, ThisWorkbook.Worksheets("TT")
            End If
        End If
    Next co
Thoat:
End Sub

Private Sub DatTruc(ByVal ch As Chart, ByVal tt As Worksheet)
    Dim L As Double, a As Double, u As Double
    On Error GoTo Thoat
    L = CDbl(tt.Range("AU18").Value): a = Abs(CDbl(tt.Range("AU20").Value))
    If L <= 0 Then Exit Sub
    ' vach chia X: L/2; neu so Cx/2 sat vach L/2 (de chu) thi chia L
    u = L / 2
    If Abs(a - u) > 0 And Abs(a - u) < 0.2 * L Then u = L
    With ch.Axes(xlCategory)
        If .MinimumScaleIsAuto Or .MaximumScaleIsAuto Or .MinimumScale <> -L Or .MaximumScale <> L Or .MajorUnit <> u Then
            .MaximumScale = L: .MinimumScale = -L: .MajorUnit = u
        End If
    End With
    With ch.Axes(xlValue)
        If .MinimumScaleIsAuto Or .MaximumScaleIsAuto Or .MinimumScale <> -L Or .MaximumScale <> L Then
            .MaximumScale = L: .MinimumScale = -L: .MajorUnit = L / 2
        End If
    End With
Thoat:
End Sub
