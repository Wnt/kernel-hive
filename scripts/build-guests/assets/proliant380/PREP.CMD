@echo off
rem Last touches before the checkpoint: no build files with the password left behind, dates of the story, no dialler icon
rd /s /q C:\KHIVE
cd /d C:\Shares\Public
for %%f in (*.*) do copy /b %%f+,, >nul
del "%ALLUSERSPROFILE%\Desktop\Connect to the Internet.lnk" "%USERPROFILE%\Desktop\Connect to the Internet.lnk" 2>nul
dir C:\Shares\Public > COM1
dir "%ALLUSERSPROFILE%\Desktop" "%USERPROFILE%\Desktop" > COM1
echo PREP-END > COM1
