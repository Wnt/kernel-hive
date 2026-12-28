' POWER.VBS 2 = restart, 1 = shut down, in order
Dim o
For Each o In GetObject("winmgmts:{impersonationLevel=impersonate,(Shutdown)}!\\.\root\cimv2").ExecQuery("SELECT * FROM Win32_OperatingSystem WHERE Primary=TRUE")
  o.Win32Shutdown CInt(WScript.Arguments(0)) + 4
Next
