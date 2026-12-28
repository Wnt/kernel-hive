@echo off
rem Does the directory still work? Report on COM1.
set B=%~d0\bin
echo TEST-START
ipconfig /all
route print
ping -n 2 10.99.0.2
ping -n 2 10.99.0.50
ping -n 1 1.1.1.1
nslookup search.retronet
nslookup alddc01.aldermoor.local
nslookup -type=srv _ldap._tcp.dc._msdcs.aldermoor.local
%B%\nltest /dsgetdc:aldermoor.local /force
%B%\dnscmd . /info
%B%\dnscmd . /enumzones
%B%\dcdiag /q
%B%\netdiag /q
net use \\alddc01.aldermoor.local\Public
net use
net use \\alddc01.aldermoor.local\Public /delete
netstat -an
echo TEST-END
