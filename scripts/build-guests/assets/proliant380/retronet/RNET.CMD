@echo off
rem proliant380 on the retronet, part 1: address, the server's own DNS, printer port, Internet Explorer. Report on COM1.
set B=%~d0\bin
set LAN=Local Area Connection
echo NET-START
netsh interface ip set address "%LAN%" static 10.99.0.210 255.255.255.0 none
netsh interface ip set dns "%LAN%" static 10.99.0.210
rem No root zone, so that other names can go to the gateway. Slave: never to the root servers.
%B%\dnscmd . /ZoneDelete . /DsDel /f
%B%\dnscmd . /ResetForwarders 10.99.0.2 /Slave
regedit /s %~d0\RN.REG
regedit /s %~d0\RNUSER.REG
net stop dns
net start dns
ipconfig /registerdns
net stop netlogon
net start netlogon
%B%\dnscmd . /RecordDelete aldermoor.local @ A 10.0.2.15 /f
%B%\dnscmd . /RecordDelete aldermoor.local alddc01 A 10.0.2.15 /f
%B%\dnscmd . /RecordDelete aldermoor.local gc._msdcs A 10.0.2.15 /f
cscript //nologo %~d0\ADAPTER.VBS
rem Services that neither the directory nor the visitor needs, and that would talk to the neighbours. Off from the next start.
for %%s in (Alerter Browser LicenseService Messenger MSDTC NtmsSvc RemoteRegistry Schedule TrkSvr TrkWks wuauserv) do %B%\reg add HKLM\SYSTEM\CurrentControlSet\Services\%%s /v Start /t REG_DWORD /d 4 /f
rem No C$ and ADMIN$
%B%\reg add HKLM\SYSTEM\CurrentControlSet\Services\lanmanserver\parameters /v AutoShareServer /t REG_DWORD /d 0 /f
echo NET-END
