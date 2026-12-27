' Dumps errors and warnings (and the boot events) of every event log, oldest first
On Error Resume Next
Dim w, l, e, n
Set w = GetObject("winmgmts:{impersonationLevel=impersonate,(Security)}")
For Each l In w.InstancesOf("Win32_NTEventlogFile")
  WScript.Echo "LOG " & l.LogfileName & " " & l.NumberOfRecords
Next
Set l = w.ExecQuery("select * from Win32_NTLogEvent")
For Each e In l
  If e.Logfile <> "Security" Then
  If e.Type <> "information" Or e.EventCode = 6005 Or e.EventCode = 6006 Or e.EventCode = 6008 Or e.EventCode = 1001 Or e.EventCode = 1074 Or e.EventCode = 6009 Then
    WScript.Echo e.Logfile & "|" & Left(e.TimeGenerated, 14) & "|" & e.Type & "|" & e.SourceName & "|" & e.EventCode & "|" & Left(Replace(Replace(e.Message & "", vbCr, " "), vbLf, " "), 260)
  End If
  End If
Next
WScript.Echo "END " & Now
