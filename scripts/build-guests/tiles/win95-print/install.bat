@echo off
rem install.bat — win95 print client for hpm477, from the payload CD (D:), over the exec
rem channel (apply.sh): it only puts files and the port's registry key in place. The
rem spooler work is the next exec, D:\W9XPRN script D:\STEPS.TXT under START /W — run
rem from a batch file, START /W did not wait for it. COMMAND.COM does not redirect a batch
rem file's own output (the exec channel's >C:\WNEXEC.OUT stays empty), so the result goes to
rem C:\W9XPRN.LOG, which w9xprn appends to and apply.sh types.
if exist C:\W9XPRN.LOG del C:\W9XPRN.LOG
rem 1. HP Standard Port Monitor for Windows 95/98, TCP/IP part (the files its InstallShield
rem    setup copies; the guest's own MSVCRT.DLL is kept), and the port's registry key.
copy /y D:\HPSPM\*.* C:\WINDOWS\SYSTEM > NUL
regedit /s D:\HPM477.REG
rem 2. PostScript driver files (MSPRINT.INF [PSCRIPT] + [HP1200C1.SPD]), taken from the
rem    Win95 CD cabinets by payload.sh.
copy /y D:\PS\*.* C:\WINDOWS\SYSTEM > NUL
if not exist C:\WINDOWS\SYSTEM\COLOR\NUL md C:\WINDOWS\SYSTEM\COLOR
copy /y D:\COLOR\*.* C:\WINDOWS\SYSTEM\COLOR > NUL
for %%f in (PSCRIPT.DRV HP1200C1.SPD PSMON.DLL) do if not exist C:\WINDOWS\SYSTEM\%%f echo ERR 0 missing %%f>> C:\W9XPRN.LOG
echo OK files>> C:\W9XPRN.LOG
