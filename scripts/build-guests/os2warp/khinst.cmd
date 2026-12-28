/* khinst.cmd - put the exec agent in C:\TCPIP\KH and start it.
 * Run from the CD that enable-exec.sh inserts: D:\KHINST */
'@echo off'
parse source . . me
cd = filespec('drive', me); d = 'C:\TCPIP\KH'
'md' d '2>nul'
'copy' cd'\KHEXEC.EXE' d '>nul'
'copy' cd'\KHEXEC.KEY' d '>nul'
/* a cold boot starts it, after the pointer agent */
f = 'C:\STARTUP.CMD'; n = 0; have = 0
do while lines(f) > 0
  n = n + 1; l.n = linein(f)
  if pos('KHEXEC.EXE', l.n) > 0 then have = 1
end
call lineout f
if n > 0 & have = 0 then do
  'del' f
  do i = 1 to n
    call lineout f, l.i
    if pos('WARPD.EXE', l.i) > 0 & pos('start', l.i) > 0 then call lineout f, "'detach C:\TCPIP\KH\KHEXEC.EXE'"
  end
  call lineout f
end
'detach C:\TCPIP\KH\KHEXEC.EXE >nul'
