@echo off
rem The museum's printer hpm477 (10.99.0.50, raw 9100) as the default queue; the driver is in the system's own driver.cab
set Q=HP Color LaserJet M477 (hpm477)
echo PRINTER-START
net stop spooler
net start spooler
rundll32 printui.dll,PrintUIEntry /if /b "%Q%" /f %windir%\inf\ntprint.inf /r "IP_10.99.0.50" /m "HP Color LaserJet PS" /z /u /q
rundll32 printui.dll,PrintUIEntry /y /n "%Q%"
%~d0\bin\reg query "HKCU\Software\Microsoft\Windows NT\CurrentVersion\Windows" /v Device
echo PRINTER-END
