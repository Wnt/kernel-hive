' NetBIOS over TCP/IP off on the card: no name broadcasts, no browser elections, no ports 137 to 139.
' (Windows' TCP/IP filter is no use here: it also stops what the server sends to its own address, and the directory with it.)
Dim c
For Each c In GetObject("winmgmts:{impersonationLevel=impersonate}!\\.\root\cimv2").ExecQuery("SELECT * FROM Win32_NetworkAdapterConfiguration WHERE IPEnabled=TRUE")
  WScript.Echo c.Description & ": NetBIOS off -> " & c.SetTcpipNetbios(2)
Next
