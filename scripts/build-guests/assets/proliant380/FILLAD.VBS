' Fills aldermoor.local with a fictional company. All names are invented.
Option Explicit
Dim root, base, con, ous, d, i, n, parts, u, o, grp, fso
Set root = GetObject("LDAP://RootDSE")
base = root.Get("defaultNamingContext")
Set ous = CreateObject("Scripting.Dictionary")

Function MkOU(parentDN, name, descr)
  Dim p, x
  Set p = GetObject("LDAP://" & parentDN)
  On Error Resume Next
  Set x = p.Create("organizationalUnit", "OU=" & name)
  x.Put "description", descr
  x.SetInfo
  If Err.Number <> 0 Then WScript.Echo "OU " & name & ": " & Hex(Err.Number)
  On Error GoTo 0
  MkOU = "OU=" & name & "," & parentDN
End Function

Function MkGroup(ouDN, name, kind, descr)
  Dim p, x
  Set p = GetObject("LDAP://" & ouDN)
  On Error Resume Next
  Set x = p.Create("group", "CN=" & name)
  x.Put "sAMAccountName", name
  x.Put "groupType", kind
  x.Put "description", descr
  x.SetInfo
  If Err.Number <> 0 Then WScript.Echo "Group " & name & ": " & Hex(Err.Number)
  On Error GoTo 0
  MkGroup = "CN=" & name & "," & ouDN
End Function

Sub AddTo(groupDN, memberDN)
  Dim g
  On Error Resume Next
  Set g = GetObject("LDAP://" & groupDN)
  g.Add "LDAP://" & memberDN
  If Err.Number <> 0 Then WScript.Echo "Add " & memberDN & ": " & Hex(Err.Number)
  On Error GoTo 0
End Sub

Function MkUser(ouDN, first, last, title, dept, office, phone, mgrDN, descr)
  Dim p, x, sam, cn
  cn = first & " " & last
  sam = LCase(Left(first, 1) & Replace(last, "'", ""))
  Set p = GetObject("LDAP://" & ouDN)
  On Error Resume Next
  Set x = p.Create("user", "CN=" & cn)
  x.Put "sAMAccountName", sam
  x.Put "userPrincipalName", sam & "@aldermoor.local"
  x.Put "givenName", first
  x.Put "sn", last
  x.Put "displayName", cn
  x.Put "title", title
  x.Put "department", dept
  x.Put "company", "Aldermoor Instruments"
  x.Put "physicalDeliveryOfficeName", office
  x.Put "telephoneNumber", phone
  x.Put "mail", sam & "@aldermoor.example"
  If descr = "" Then descr = title
  x.Put "description", descr
  If mgrDN <> "" Then x.Put "manager", mgrDN
  x.SetInfo
  If Err.Number <> 0 Then WScript.Echo "User " & sam & ": " & Hex(Err.Number) & " " & Err.Description
  Err.Clear
  x.Put "userAccountControl", 512
  x.SetInfo
  If Err.Number <> 0 Then WScript.Echo "Enable " & sam & ": " & Hex(Err.Number)
  On Error GoTo 0
  MkUser = "CN=" & cn & "," & ouDN
End Function

Sub MkComputer(ouDN, name, descr, os, ver)
  Dim p, x
  Set p = GetObject("LDAP://" & ouDN)
  On Error Resume Next
  Set x = p.Create("computer", "CN=" & name)
  x.Put "sAMAccountName", name & "$"
  x.Put "userAccountControl", 4096
  x.Put "description", descr
  x.SetInfo
  x.Put "operatingSystem", os
  x.Put "operatingSystemVersion", ver
  x.SetInfo
  If Err.Number <> 0 Then WScript.Echo "Computer " & name & ": " & Hex(Err.Number)
  On Error GoTo 0
End Sub

Const GLOBAL_SEC = -2147483646
Const LOCAL_SEC = -2147483644
Const GLOBAL_DIST = 2

Dim top, ouPeople, ouGroups, ouComp, ouServ, ouWks, ouLap, ouSvc, ouLeft
top = MkOU(base, "Aldermoor", "Aldermoor Instruments - all sites")
ouPeople = MkOU(top, "People", "User accounts by department")
ouGroups = MkOU(top, "Groups", "Security groups and distribution lists")
ouComp = MkOU(top, "Computers", "Computer accounts")
ouServ = MkOU(ouComp, "Servers", "Member servers")
ouWks = MkOU(ouComp, "Workstations", "Desktop computers")
ouLap = MkOU(ouComp, "Laptops", "Portable computers - sales and field service")
ouSvc = MkOU(top, "Service Accounts", "Accounts used by services. Do not log on with these.")
ouLeft = MkOU(top, "Leavers", "Disabled accounts, kept for 90 days")

' All Staff is domain local: a mixed-mode domain does not allow global groups inside a global group
Dim depts, deptOU, deptGrp, line, dep
Set deptOU = CreateObject("Scripting.Dictionary")
Set deptGrp = CreateObject("Scripting.Dictionary")
Set d = CreateObject("Scripting.Dictionary")
For Each line In Split("Management|Directors and assistants;Engineering|Instrument design, firmware and drawing office;Production|Assembly, calibration and stores;Sales|Home and export sales;Finance|Accounts, payroll and purchasing;IT|Systems and help desk;Personnel|Personnel and training;Field Service|Installation and repair on customer sites;Visitors|Museum visitors: create your own account here", ";")
  parts = Split(line, "|")
  deptOU(parts(0)) = MkOU(ouPeople, parts(0), parts(1))
  If parts(0) <> "Visitors" Then deptGrp(parts(0)) = MkGroup(ouGroups, parts(0) & " Staff", GLOBAL_SEC, "Everyone in " & parts(0))
Next
deptGrp("Visitors") = MkGroup(ouGroups, "Museum Visitors", GLOBAL_SEC, "Accounts made by visitors")

' People come from PEOPLE.TXT: first|last|title|department|office|phone|manager sam|description
Dim f, dn, mgr, sam
Set fso = CreateObject("Scripting.FileSystemObject")
Set f = fso.OpenTextFile("C:\KHIVE\PEOPLE.TXT", 1)
n = 0
Do Until f.AtEndOfStream
  line = f.ReadLine
  If line <> "" Then
    parts = Split(line, "|")
    mgr = ""
    If d.Exists(parts(6)) Then mgr = d(parts(6))
    dn = MkUser(deptOU(parts(3)), parts(0), parts(1), parts(2), parts(3), parts(4), parts(5), mgr, parts(7))
    sam = LCase(Left(parts(0), 1) & Replace(parts(1), "'", ""))
    d(sam) = dn
    AddTo deptGrp(parts(3)), dn
    n = n + 1
  End If
Loop
f.Close
WScript.Echo n & " users"

Dim gAll, gProj1, gProj2, gBackup, gHelp, gVpn, gDist, gPrn
gAll = MkGroup(ouGroups, "All Staff", LOCAL_SEC, "Contains the department groups")
For Each dep In deptGrp.Keys
  If dep <> "Visitors" Then AddTo gAll, deptGrp(dep)
Next
gProj1 = MkGroup(ouGroups, "Project Kestrel", GLOBAL_SEC, "AM-40 digital altimeter, first units spring 2001")
gProj2 = MkGroup(ouGroups, "Project Heron", GLOBAL_SEC, "Tide gauge with GSM modem")
gHelp = MkGroup(ouGroups, "Help Desk", GLOBAL_SEC, "May reset passwords in the People OU")
gVpn = MkGroup(ouGroups, "Dial-in Users", GLOBAL_SEC, "Allowed to connect by modem")
gPrn = MkGroup(ouGroups, "Drawing Office Plotter", LOCAL_SEC, "Print permission on the A0 plotter")
gDist = MkGroup(ouGroups, "Fire Wardens", GLOBAL_DIST, "Distribution list, updated by Personnel")
Dim m
For Each m In Split("rtilney,okarppa,jmarchbank,spriddy,hlindqvist,dokoro", ",") : If d.Exists(m) Then AddTo gProj1, d(m)
Next
For Each m In Split("mfairclough,tvesterby,aquill,gsandoval,jmarchbank", ",") : If d.Exists(m) Then AddTo gProj2, d(m)
Next
For Each m In Split("lhathersage,kwinnard,bodell", ",") : If d.Exists(m) Then AddTo gHelp, d(m)
Next
For Each m In Split("cpemberley,npasco,ywhitcombe,egrimsdale,rduxbury,lhathersage", ",") : If d.Exists(m) Then AddTo gVpn, d(m)
Next
For Each m In Split("spriddy,ithorley,mfairclough", ",") : If d.Exists(m) Then AddTo gPrn, d(m)
Next
For Each m In Split("pgarside,vstannard,wbeckwith,jrudkin", ",") : If d.Exists(m) Then AddTo gDist, d(m)
Next

Dim w2p, w2s, nt4
w2p = "Windows 2000 Professional" : w2s = "Windows 2000 Server" : nt4 = "Windows NT Workstation"
MkComputer ouServ, "ALDFILE01", "File and print, ProLiant 1850R, room 014", w2s, "5.0 (2195)"
MkComputer ouServ, "ALDMAIL01", "Mail, ProLiant DL380, room 014", w2s, "5.0 (2195)"
MkComputer ouServ, "ALDACC01", "Accounts database, room 014", "Windows NT Server", "4.0"
MkComputer ouServ, "ALDWEB01", "Intranet", w2s, "5.0 (2195)"
For i = 1 To 24
  If i Mod 5 = 0 Then
    MkComputer ouWks, "ALDWS" & Right("00" & i, 3), "To be upgraded", nt4, "4.0"
  Else
    MkComputer ouWks, "ALDWS" & Right("00" & i, 3), "Deskpro EN", w2p, "5.0 (2195)"
  End If
Next
For i = 1 To 8
  MkComputer ouLap, "ALDLT" & Right("00" & i, 3), "Armada E500", w2p, "5.0 (2195)"
Next

For Each line In Split("svc-backup|Nightly tape backup;svc-virus|Virus pattern updates;svc-sql|Accounts database;svc-plot|Plot spooler", ";")
  parts = Split(line, "|")
  Set o = GetObject("LDAP://" & ouSvc)
  On Error Resume Next
  Set u = o.Create("user", "CN=" & parts(0))
  u.Put "sAMAccountName", parts(0)
  u.Put "description", parts(1)
  u.SetInfo
  On Error GoTo 0
Next
For Each line In Split("Desmond|Yelland;Ingrid|Farrow", ";")
  parts = Split(line, "|")
  Set o = GetObject("LDAP://" & ouLeft)
  On Error Resume Next
  Set u = o.Create("user", "CN=" & parts(0) & " " & parts(1))
  u.Put "sAMAccountName", LCase(Left(parts(0), 1) & parts(1))
  u.Put "givenName", parts(0) : u.Put "sn", parts(1) : u.Put "displayName", parts(0) & " " & parts(1)
  u.Put "description", "Left the company"
  u.SetInfo
  On Error GoTo 0
Next
WScript.Echo "directory filled"
