@echo off
rem Fax for the museum telephone line, with BGFAX 1.70
set BGFAX=C:\BGFAX
cd \BGFAX
:TOP
cls
echo.
echo    ============================================================
echo      F A X         this machine is 408 555 0106
echo    ============================================================
echo.
echo      Send a letter to:
echo.
echo      [A]  HP Printer          [J]  Slackware
echo      [B]  Debian 2.2          [K]  SuSE Linux 6.4
echo      [C]  FreeBSD             [L]  Ubuntu
echo      [D]  Magic Cap           [M]  Windows 2000
echo      [E]  NetBSD              [N]  Windows 3.11
echo      [F]  OpenBSD             [O]  Windows 95
echo      [G]  OS/2 Warp           [P]  Windows 98
echo      [H]  PC-BSD              [Q]  Windows NT 4.0
echo      [I]  Red Hat 6.2         [R]  Windows XP
echo.
echo      [1]  Wait for a fax            [2]  Read received faxes
echo      [0]  Back to the menu
echo    ============================================================
echo.
choice /C:ABCDEFGHIJKLMNOPQR120 /N Pick a letter or a number:
if errorlevel 21 goto BACK
if errorlevel 20 goto READ
if errorlevel 19 goto WAIT
if errorlevel 18 goto R
if errorlevel 17 goto Q
if errorlevel 16 goto P
if errorlevel 15 goto O
if errorlevel 14 goto N
if errorlevel 13 goto M
if errorlevel 12 goto L
if errorlevel 11 goto K
if errorlevel 10 goto J
if errorlevel 9 goto I
if errorlevel 8 goto H
if errorlevel 7 goto G
if errorlevel 6 goto F
if errorlevel 5 goto E
if errorlevel 4 goto D
if errorlevel 3 goto C
if errorlevel 2 goto B
if errorlevel 1 goto A
goto TOP
:A
set TEL=555-0150
set WHO=HP Printer
goto WRITE
:B
set TEL=555-0122
set WHO=Debian 2.2
goto WRITE
:C
set TEL=555-0141
set WHO=FreeBSD
goto WRITE
:D
set TEL=555-0197
set WHO=Magic Cap
goto WRITE
:E
set TEL=555-0114
set WHO=NetBSD
goto WRITE
:F
set TEL=555-0130
set WHO=OpenBSD
goto WRITE
:G
set TEL=555-0140
set WHO=OS/2 Warp
goto WRITE
:H
set TEL=555-0108
set WHO=PC-BSD
goto WRITE
:I
set TEL=555-0162
set WHO=Red Hat 6.2
goto WRITE
:J
set TEL=555-0115
set WHO=Slackware
goto WRITE
:K
set TEL=555-0164
set WHO=SuSE Linux 6.4
goto WRITE
:L
set TEL=555-0112
set WHO=Ubuntu
goto WRITE
:M
set TEL=555-0120
set WHO=Windows 2000
goto WRITE
:N
set TEL=555-0131
set WHO=Windows 3.11
goto WRITE
:O
set TEL=555-0195
set WHO=Windows 95
goto WRITE
:P
set TEL=555-0198
set WHO=Windows 98
goto WRITE
:Q
set TEL=555-0196
set WHO=Windows NT 4.0
goto WRITE
:R
set TEL=555-0101
set WHO=Windows XP
goto WRITE
:WRITE
cls
echo.
echo   Type your letter to %WHO%, and press Enter after each line.
echo   When it is ready, press F6 and then Enter.
echo.
if exist LETTER.TXT del LETTER.TXT
if exist LETTER.FAX del LETTER.FAX
copy con LETTER.TXT
if not exist LETTER.TXT goto TOP
copy /B TOP.TXT+LETTER.TXT PAGE.TXT >nul
MAKEFAX PAGE.TXT LETTER.FAX /80 /HR
BGFAX /SEND LETTER.FAX %TEL% /C1
if errorlevel 5 goto SENT
echo.
echo   The fax did not get through. The other machine may be in use: try again.
pause
goto TOP
:SENT
echo.
echo   The fax to %WHO% arrived.
pause
goto TOP
:WAIT
cls
BGFAX /HOST /C1
if errorlevel 5 goto TOP
if errorlevel 4 goto READ
goto TOP
:READ
if exist LETTER.FAX del LETTER.FAX
cls
echo.
echo   Received faxes: Enter opens one, Alt-S makes it smaller, the arrow keys
echo   move it, and Esc closes it.
echo.
pause
VIEW /VGA
goto TOP
:BACK
cd \
\MENU.BAT
