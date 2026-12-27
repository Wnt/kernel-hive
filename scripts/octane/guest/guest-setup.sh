#!/bin/sh
# guest-setup.sh : turn the public IRIX 6.5.30 disk (with OCTANE Demos 1.3
# installed) into the Octane station's desktop. Runs once as root in the guest
# (serial console). The launchers come after it, in guest-setup-2.sh.

echo octane >/etc/sys_id
cat >/etc/hosts <<'X'
127.0.0.1	localhost
192.0.2.30	octane
X
echo demos >/etc/autologin

# Services nobody at the museum's screen can use.
for i in sendmail timed routed nfsd nfs tfxd esp webface_apache sgi_apache origami_tablet pmcd \
  autofs lockd rtmond sdpd ts snetd sesdaemon savecore mediad lp autoconfig_ipaddress; do chkconfig -f $i off; done

# What the station never opens: compilers, their libraries and manuals, CDE, OpenOffice.
rm -rf /opt/MIPSpro /usr/WorkShop /usr/ProDev /usr/OpenOffice /usr/dt /usr/share/Insight /usr/share/catman \
  /usr/lib32/cmplrs /usr/lib32/debug /usr/lib/debug /usr/lib64/debug /usr/lib64/InventorDebug \
  /usr/share/src /usr/Motif-1.2 /usr/include/ifl /usr/java /usr/share/doc /usr/demos/WorkShopMPF /usr/demos/SpeedShop /usr/relnotes \
  /usr/diags /usr/share/man /var/sgi_apache
find /usr/lib32 /usr/lib64 /usr/lib -name '*.a' -local -exec rm -f {} \;
rm -rf /usr/lib64/mips4/r8000 /usr/lib32/mips4/r8000

# The screen never blanks.
sed 's/xset s 600 1200/xset s off/' /var/X11/xdm/Xlogin >/tmp/Xl && cp /tmp/Xl /var/X11/xdm/Xlogin
rm -f /tmp/Xl
cd /usr/demos || exit 1
cat >.sgisession <<'X'
#!/bin/sh
/usr/bin/X11/xset s off
/usr/bin/X11/xset -dpms 2>/dev/null
X
chmod 755 .sgisession
cat >.Sgiresources <<'X'
4DWm*curNewBackground:	1
4DWm*Desk 1.backgroundDescription:	-solid #3f5f7f
*multiClickTime:	900
X
mkdir -p .desktop-octane/0.0 Desktop
cat >.desktop-octane/0.0/4Dwmsession <<'X'
application "ToolChest_Toolchest-Desk 1" {
   launchTime       "login"
   screen           "0"
}
X
chown -R demos.demos /usr/demos/Desktop /usr/demos/.desktop-octane /usr/demos/.sgisession /usr/demos/.Sgiresources
chown demos.demos /usr/demos
rm -f /var/tmp/inst*
sync
sync
df -k /
echo SETUP-DONE
