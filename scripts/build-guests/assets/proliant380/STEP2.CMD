@echo off
rem First logon to the new domain: sample files and shares, directory contents, desktop
md C:\Shares\Public C:\Shares\Projects C:\Shares\Users
copy C:\KHIVE\DOCS\*.* C:\Shares\Public >nul
net share Public=C:\Shares\Public /remark:"Company notices and forms"
net share Projects=C:\Shares\Projects /remark:"Engineering project files"
net share Users$=C:\Shares\Users /remark:"Home directories"
rem dcpromo clears the automatic logon, so set it again
regedit /s C:\KHIVE\STEP2.REG
copy C:\KHIVE\OEMINFO.INI %SystemRoot%\system32 >nul
cscript //nologo C:\KHIVE\FILLAD.VBS > C:\KHIVE\FILLAD.LOG 2>&1
cscript //nologo C:\KHIVE\DESKTOP.VBS >> C:\KHIVE\FILLAD.LOG 2>&1
echo done >> C:\KHIVE\FILLAD.LOG
start dsa.msc
