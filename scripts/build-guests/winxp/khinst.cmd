@echo off
rem khinst.cmd -- the exec agent into Windows XP, from the CD enable-exec.sh inserts.
rem The Run key starts it at logon. XP's firewall stays on: the port opens to labhost only.
taskkill /f /im WARPNET.EXE >nul 2>&1
copy /y "%~dp0WARPNET.EXE" C:\ || goto bad
copy /y "%~dp0WARPNET.KEY" C:\ || goto bad
reg add HKLM\Software\Microsoft\Windows\CurrentVersion\Run /v warpnet /d C:\WARPNET.EXE /f || goto bad
netsh firewall add portopening TCP 7788 warpnet ENABLE CUSTOM 10.99.0.1 || goto bad
start "" /d C:\ C:\WARPNET.EXE
exit
:bad
pause
