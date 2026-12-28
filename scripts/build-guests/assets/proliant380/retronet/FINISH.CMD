@echo off
rem Last touches before the checkpoint: no build files with the password left behind, dates of the story, no icons that lead nowhere
rd /s /q C:\KHIVE
cd /d C:\Shares\Public
for %%f in (*.*) do copy /b %%f+,, >nul
for %%d in ("%ALLUSERSPROFILE%\Desktop" "%USERPROFILE%\Desktop" "%USERPROFILE%\Favorites" "%USERPROFILE%\Start Menu" "%ALLUSERSPROFILE%\Start Menu") do (
  del "%%~d\Connect to the Internet.lnk" "%%~d\Free AOL & Unlimited Internet.url" "%%~d\ICQ Shared Files.lnk" 2>nul
)
%~d0\bin\reg delete "HKCU\Software\Microsoft\Windows\CurrentVersion\Explorer\RunMRU" /f
%~d0\bin\reg delete "HKCU\Software\Microsoft\Internet Explorer\TypedURLs" /f
dir C:\ /b
dir "%ALLUSERSPROFILE%\Desktop" "%USERPROFILE%\Desktop" /b
echo FINISH-END
