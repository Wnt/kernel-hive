Set fso = CreateObject("Scripting.FileSystemObject")
Set sh = CreateObject("WScript.Shell")
Set env = sh.Environment("PROCESS")
home = "http://www.microsoft.com/misc/mstw/"
prof = env("USERPROFILE")
allu = env("ALLUSERSPROFILE")
q = Chr(34)
amp = Chr(38)
ie = "\Software\Microsoft\Internet Explorer\Main\"
sh.RegWrite "HKCU" + ie + "Start Page", home
sh.RegWrite "HKCU" + ie + "Search Page", "http://search.retronet/"
sh.RegWrite "HKLM" + ie + "Start Page", home
sh.RegWrite "HKLM" + ie + "Default_Page_URL", home
aol = "\Free AOL " + amp + " Unlimited Internet.url"
Shortcut prof + "\Desktop" + aol
Shortcut prof + "\Favorites" + aol
Shortcut prof + "\Favorites\Links" + aol
Shortcut prof + "\Start Menu" + aol
Shortcut allu + "\Desktop" + aol
Shortcut allu + "\Start Menu" + aol
op = prof + "\Application Data\Opera\Opera\"
Swap op + "operaprefs.ini", "Home URL=", 1, "Home URL=" + home
Dial 1, "Yahoo!", "http://www.yahoo.com/"
Dial 2, "Microsoft", "http://www.microsoft.com/"
Dial 3, "Netscape", "http://home.netscape.com/"
Dial 4, "AOL.COM", "http://www.aol.com/"
Dial 5, "AltaVista", "http://search.retronet/"
Readme allu + "\Desktop\RETRO-README.txt"
WScript.Echo "visitor.vbs: done"
Sub Shortcut(f)
If Not fso.FileExists(f) Then Exit Sub
t = Split(fso.OpenTextFile(f).ReadAll, vbCrLf)
Set o = fso.CreateTextFile(f, True)
o.WriteLine "[InternetShortcut]"
o.WriteLine "URL=http://free.aol.com/"
For Each l In t
If Left(l, 4) = "Icon" Then o.WriteLine l
Next
o.Close
WScript.Echo "fixed " + f
End Sub
Sub Dial(n, title, url)
Swap op + "speeddial.ini", "Title=", n, "Title=" + title
Swap op + "speeddial.ini", "Url=", n, "Url=" + url
End Sub
Sub Swap(f, key, n, v)
If Not fso.FileExists(f) Then Exit Sub
t = Split(fso.OpenTextFile(f).ReadAll, vbCrLf)
Set o = fso.CreateTextFile(f, True)
c = 0
For i = 0 To UBound(t)
If Left(t(i), Len(key)) = key Then c = c + 1
If c = n And Left(t(i), Len(key)) = key Then t(i) = v
If c = n And Left(t(i), Len(key)) = key Then WScript.Echo "fixed " + v
Next
o.Write Join(t, vbCrLf)
o.Close
End Sub
Sub Readme(f)
If Not fso.FileExists(f) Then Exit Sub
Set o = fso.CreateTextFile(f, True)
o.WriteLine "Windows 2000 Professional"
o.WriteLine "========================="
o.WriteLine ""
o.WriteLine "Browsers:  Internet Explorer and Opera, on the museum's own 1990s web."
o.WriteLine "Games:     Death Rally and Porrasturvat on the desktop. Pinball, Solitaire,"
o.WriteLine "           FreeCell and Minesweeper in Start, Programs, Accessories, Games."
o.WriteLine ""
o.WriteLine "C:\RETRO\Installers   Firefox 2 and DOSBox 0.74, to install by hand."
o.WriteLine "C:\RETRO\Games        Duke Nukem 3D, Quake and Freedoom, as zip files."
o.Close
WScript.Echo "fixed " + f
End Sub
