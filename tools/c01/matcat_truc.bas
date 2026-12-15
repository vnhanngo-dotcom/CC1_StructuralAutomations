Attribute VB_Name = "C01_MatCat"
Option Explicit
' Truc bieu do mat cat cot: hai truc tu -L den L, chia moi nac s (so chan: 50, 100, 150, 200, 250 ...),
' L va s tinh bang cong thuc o TT / TT_NL (AU18 = L, AU17 = s) theo tiet dien.
' Chuoi "Moc X" / "Moc Y" (AU19:AV23) ghi them so tai mep tiet dien (+-Cx/2, +-Cy/2) khi khong trung nac.
' Goi tu Worksheet_Calculate / Worksheet_Activate cua TinhCot, TinhCot_NL, Report.

Public Sub CanTrucMatCat(ByVal ws As Worksheet)
    Dim co As ChartObject, f As String
    On Error GoTo Thoat
    For Each co In ws.ChartObjects
        If co.Chart.SeriesCollection.Count >= 1 Then
            f = co.Chart.SeriesCollection(1).Formula
            If InStr(f, "TT_NL!$AU$2:") > 0 Then
                DatTrucMC co.Chart, ThisWorkbook.Worksheets("TT_NL")
            ElseIf InStr(f, "TT!$AU$2:") > 0 Then
                DatTrucMC co.Chart, ThisWorkbook.Worksheets("TT")
            End If
        End If
    Next co
Thoat:
End Sub

Private Sub DatTrucMC(ByVal ch As Chart, ByVal tt As Worksheet)
    Dim L As Double, s As Double, k As Integer
    On Error GoTo Thoat
    s = CDbl(tt.Range("AU17").Value): L = CDbl(tt.Range("AU18").Value)
    If L <= 0 Or s <= 0 Then Exit Sub
    For k = 1 To 2
        With ch.Axes(IIf(k = 1, xlCategory, xlValue))
            If .MinimumScaleIsAuto Or .MaximumScaleIsAuto Or .MajorUnitIsAuto Or .MinimumScale <> -L Or .MaximumScale <> L Or .MajorUnit <> s Then
                .MaximumScale = L: .MinimumScale = -L: .MajorUnit = s
            End If
        End With
    Next k
Thoat:
End Sub
