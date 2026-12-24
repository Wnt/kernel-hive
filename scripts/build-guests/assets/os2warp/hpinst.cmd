/* hpinst.cmd - hpm477 on the OS/2 Warp desktop: PSPRINT driver, port, printer.
 *
 * Run it in C:\TCPIP\HP next to HPPORT.EXE (hpport.c) and, from PSPRINT 30.907,
 * PSPRINT.DRV, PSPRINT.EA, PSPRINT.HLP and PRINTER1.PAK.  See
 * docs/guests/os2warp.md, "Printing to hpm477".
 */
call RxFuncAdd 'SysLoadFuncs','REXXUTIL','SysLoadFuncs'; call SysLoadFuncs
z='00'x; port='\PIPE\HPM477'; model='PSPRINT.HP Color LaserJet 4600 PS'
d='C:\OS2\DLL\PSPRINT'; '@md' d '2>nul'
'@eautil PSPRINT.DRV PSPRINT.EA /j /p'
'@copy PSPRINT.DRV' d; '@copy PSPRINT.HLP' d; '@copy PRINTER1.PAK' d
call SysIni 'USER','PM_DEVICE_DRIVERS','PSPRINT',d'\PSPRINT.DRV'z
call ini 'PM_SPOOLER_DD',model,'PSPRINT.DRV;;;'z
call ini 'PM_SPOOLER_PORT',port,';'z
call ini 'PM_'port,'DESCRIPTION','HP Color LaserJet M477;'z
call ini 'PM_'port,'INITIALIZATION',';'z
call ini 'PM_'port,'TERMINATION',';'z
call ini 'PM_'port,'TIMEOUT','45;'z
'@detach C:\TCPIP\HP\HPPORT.EXE'
o='QUEUENAME=HPM477;QUEUEDRIVER=PMPRINT;PRINTDRIVER='model';PORTNAME='port';APPDEFAULT=YES;'
say 'object' SysCreateObject('WPPrinter','HP Color LaserJet M477','<WP_DESKTOP>',o'OBJECTID=<HPM477>;ICONPOS=20,25;','U')
/* start the port server on a cold boot, too */
f='C:\STARTUP.CMD'; n=0
do while lines(f)>0; n=n+1; l.n=linein(f); end
call lineout f
have=0; do i=1 to n; if pos('HPPORT.EXE',l.i)>0 then have=1; end
if n>0 & have=0 then do
  '@copy' f 'STARTUP.OLD'; '@del' f
  do i=1 to n
    call lineout f,l.i
    if pos('WARPD.EXE',l.i)>0 & pos('start',l.i)>0 then call lineout f,"'detach C:\TCPIP\HP\HPPORT.EXE'"
  end
  call lineout f
end
'@find "HPPORT.EXE"' f
exit
ini: say arg(2) SysIni('SYSTEM',arg(1),arg(2),arg(3)); return
