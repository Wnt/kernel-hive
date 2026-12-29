@echo off
rem khinst.cmd: the exec agent of proliant380, from the disc that enable-exec.sh makes.
copy /y %~dp0WARPCOM1.EXE %SystemRoot%\WARPCOM1.EXE >nul
attrib -r %SystemRoot%\WARPCOM1.EXE
regedit /s %~dp0KHEXEC.REG
start %SystemRoot%\WARPCOM1.EXE
