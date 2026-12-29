' mru.vbs: takes the line that started khinst.cmd out of the list of Start > Run.
Set sh = CreateObject("WScript.Shell")
k = "HKCU\Software\Microsoft\Windows\CurrentVersion\Explorer\RunMRU\"
l = sh.RegRead(k & "MRUList")
If InStr(LCase(sh.RegRead(k & Left(l, 1))), "khinst") > 0 Then
  sh.RegDelete k & Left(l, 1)
  sh.RegWrite k & "MRUList", Mid(l, 2)
End If
WScript.Echo "Run list: [" & sh.RegRead(k & "MRUList") & "]"
