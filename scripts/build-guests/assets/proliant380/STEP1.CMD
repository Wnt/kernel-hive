@echo off
rem Runs once after Setup: static address, local copy of the scripts, promotion to domain controller
md C:\KHIVE
xcopy /e /y E:\*.* C:\KHIVE\ >nul
netsh interface ip set address "Local Area Connection" static 10.0.2.15 255.255.255.0 10.0.2.2 1
netsh interface ip set dns "Local Area Connection" static 10.0.2.15
regedit /s C:\KHIVE\STEP1.REG
dcpromo /answer:C:\KHIVE\DCPROMO.TXT
