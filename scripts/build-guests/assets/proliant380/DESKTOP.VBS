' Desktop shortcuts for the visitor
Dim sh, desk, startup, s, it, p
Set sh = CreateObject("WScript.Shell")
desk = sh.SpecialFolders("Desktop")
startup = sh.SpecialFolders("Startup")
For Each it In Split("Active Directory Users and Computers|dsa.msc;Active Directory Sites and Services|dssite.msc;DNS|dnsmgmt.msc;Event Viewer|eventvwr.msc;Performance|perfmon.msc;Computer Management|compmgmt.msc", ";")
  p = Split(it, "|")
  Set s = sh.CreateShortcut(desk & "\" & p(0) & ".lnk")
  s.TargetPath = "%SystemRoot%\system32\" & p(1)
  s.WindowStyle = 1
  s.Save
Next
Set s = sh.CreateShortcut(desk & "\Company Files.lnk")
s.TargetPath = "C:\Shares\Public"
s.Save
Set s = sh.CreateShortcut(startup & "\Active Directory Users and Computers.lnk")
s.TargetPath = "%SystemRoot%\system32\dsa.msc"
s.WindowStyle = 1
s.Save
WScript.Echo "desktop done"
