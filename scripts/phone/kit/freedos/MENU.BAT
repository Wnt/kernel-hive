@echo off
:TOP
cls
echo.
echo    ============================================================
echo      F R E E D O S   1 . 3   --   R E T R O   P C
echo    ============================================================
echo.
echo      [1]  Doom (shareware)         - FastDoom engine
echo      [2]  Freedoom  (100%% free)    - FastDoom engine
echo      [3]  Duke Nukem 3D  (shareware ep.1)
echo      [4]  Quake  (shareware ep.1)
echo      [5]  Commander Keen 1  (shareware)
echo      [6]  Cosmos Cosmic Adventure  (shareware ep.1)
echo      [7]  Jill of the Jungle  (shareware ep.1)
echo.
echo      [W]  Write - Microsoft Word 5.5
echo      [P]  Paint - Deluxe Paint II
echo      [A]  Arachne - DOS graphical web browser
echo      [F]  Fax - send a letter to another machine
echo      [C]  Command prompt        [R]  Reboot
echo    ============================================================
echo.
choice /C:1234567AFCRWP /N Pick a game (1-7) or a letter?
if errorlevel 13 goto PAINT
if errorlevel 12 goto WRITE
if errorlevel 11 goto REBOOT
if errorlevel 10 goto PROMPT
if errorlevel 9 goto FAX
if errorlevel 8 goto WEB
if errorlevel 7 goto JILL
if errorlevel 6 goto COSMO
if errorlevel 5 goto KEEN
if errorlevel 4 goto QUAKE
if errorlevel 3 goto DUKE
if errorlevel 2 goto FREEDOOM
if errorlevel 1 goto DOOM
goto TOP
:DOOM
cd \GAMES\DOOM
FDOOM13H.EXE -iwad DOOM1.WAD
cd \
goto TOP
:FREEDOOM
cd \GAMES\DOOM
FDOOM13H.EXE -iwad FREEDM1.WAD
cd \
goto TOP
:DUKE
cd \GAMES\DUKE3D
DUKE3D.EXE
cd \
goto TOP
:QUAKE
cd \GAMES\QUAKE
QUAKE.EXE
cd \
goto TOP
:KEEN
cd \GAMES\KEEN
KEEN1.EXE
cd \
goto TOP
:COSMO
cd \GAMES\COSMO
COSMO1.EXE
cd \
goto TOP
:JILL
cd \GAMES\JILL
JILL1.EXE
cd \
goto TOP
:WRITE
cd \WORD
WORD.EXE
cd \
goto TOP
:PAINT
cd \DPAINT2
DP.EXE F
cd \
goto TOP
:WEB
cd \ARACHNE
if exist ARACHNE.BAT goto RUNWEB
echo Arachne is not unpacked yet. Run INSTALL.BAT in \GAMES\ARACHNE first.
pause
cd \
goto TOP
:RUNWEB
call ARACHNE.BAT file:home.htm
cd \
goto TOP
:FAX
\BGFAX\FAX.BAT
:PROMPT
cls
echo Type MENU to return to the menu.
cd \
goto END
:REBOOT
fdapm warmboot
:END
