@echo off
rem RUN name : runs name.CMD of this disc and sends its report to COM1 (net.exe refuses COM1 as its output)
call %~d0\%1.CMD > %TEMP%\run.txt 2>&1
type %TEMP%\run.txt > COM1
del %TEMP%\run.txt
