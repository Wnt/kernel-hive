#!/bin/sh
# ultra45-retronet.sh: runs INSIDE the ultra45 guest (Solaris 10 6/06), as root, once, while its checkpoint is being made.
# Fixed address, printing, Gaim, Mozilla's bookmark, the start page, the firewall. @PW@ is the station's messenger password:
# put it in with sed on the way to the guest and never keep the result. docs/lab/retronet/STATION-ultra45.md
# This /bin/sh is the old Bourne shell: a bare ^ is a pipe, read has no -r, grep no -E, and dollar-parenthesis does not exist.
# shellcheck disable=SC2162,SC2196,SC2086

# ---- address, names, no default route ----
rm -f /etc/dhcp.hme0 /etc/defaultrouter
echo ultra45 >/etc/hostname.hme0
echo ultra45 >/etc/nodename
touch /etc/notrouter
printf '127.0.0.1\tlocalhost\n10.99.0.206\tultra45 loghost\n10.99.0.50\thpm477\n' >/etc/inet/hosts
printf '::1\tlocalhost\n127.0.0.1\tlocalhost\n10.99.0.206\tultra45 loghost\n10.99.0.50\thpm477\n' >/etc/inet/ipnodes
grep '^10.99.0.0' /etc/inet/netmasks || {
  chmod u+w /etc/inet/netmasks
  echo '10.99.0.0 255.255.255.0' >>/etc/inet/netmasks
}
echo 'nameserver 10.99.0.2' >/etc/resolv.conf
sed -e 's/^hosts:.*/hosts:      files dns/' -e 's/^ipnodes:.*/ipnodes:    files dns/' /etc/nsswitch.conf >/tmp/ns && cat /tmp/ns >/etc/nsswitch.conf
egrep '^(hosts|ipnodes)' /etc/nsswitch.conf

# ---- printer hpm477, with the filters LP needs ----
[ -s /etc/lp/filter.table ] || (
  cd /etc/lp/fd || exit 1
  for f in *.fd; do echo "$f"; done | sed 's/\.fd$//' | while read f; do lpfilter -f "$f" -F "$f.fd"; done
)
svcadm enable -s svc:/application/print/server:default
svcs print/server
/usr/sbin/lpadmin -p hpm477 -v /dev/null -m netstandard -o dest=10.99.0.50:9100 -o protocol=tcp -o banner=never -o timeout=600 -T PS -I postscript -D "HP Color LaserJet Pro MFP M477fdw (hpm477)"
/usr/sbin/accept hpm477
/usr/bin/enable hpm477
/usr/sbin/lpadmin -d hpm477
lpstat -t

# ---- Gaim, bookmark, start page, firewall (nothing in but ping) ----
pkill mozilla-bin
pkill gaim
sleep 3
mkdir -p /.gaim
chmod 700 /.gaim
umask 077
cat >/.gaim/accounts.xml <<'X'
<?xml version='1.0' encoding='UTF-8' ?>

<account version='1.0'>
	<account>
		<protocol>prpl-oscar</protocol>
		<name>34500</name>
		<password>@PW@</password>
		<alias>ultra45</alias>
		<settings>
			<setting name='server' type='string'>10.99.0.2</setting>
			<setting name='port' type='int'>5190</setting>
		</settings>
		<settings ui='gtk-gaim'>
			<setting name='auto-login' type='bool'>1</setting>
		</settings>
	</account>
</account>
X
umask 022
for B in /.mozilla/default/*.slt/bookmarks.html; do
  grep search.retronet "$B" >/dev/null || { nawk '{print} /PERSONAL_TOOLBAR_FOLDER/{f=1} f&&/<DL><p>/{print "        <DT><A HREF=\"http://search.retronet/\" ID=\"rdf:#$museum1\">Museum Web</A>"; f=0}' "$B" >/tmp/b && cat /tmp/b >"$B"; }
  grep retronet "$B"
done
I=/usr/share/ultra45/index.html
nawk '
/^<p>Everything else is in/{print "<h2>On the network</h2>"; print "<p><a href=\"http://search.retronet/\"><b>Museum Web</b></a>: search and read web pages of the time, kept by the museum.<br>"; print "<b>Instant Messenger</b>, top right: double-click HiveBot and say hello.<br>"; print "<b>Print</b>, in any program: the page comes out of the museum'"'"'s HP printer.</p>"}
/^running on an emulated Sun/{print "but the hardware inside is that of an earlier Sun Ultra 5/10, so it is slower than an Ultra 45 was.</p>"; next}
/^There is no Internet connection/{next}
{print}' $I >/tmp/i && sed 's/margin:16px 0 6px 0/margin:11px 0 5px 0/' /tmp/i >$I
cat >/usr/share/ultra45/autostart <<'X'
#!/bin/sh
/usr/openwin/bin/xset m 1 1 s off -dpms
sleep 8
/usr/sfw/bin/mozilla file:///usr/share/ultra45/index.html &
sleep 5
gnome-terminal --hide-menubar --geometry=80x11-8-48 -t "System activity (prstat)" -e "/usr/bin/prstat -n 8 -s cpu 5" &
/usr/bin/gaim &
X
sed 's/^#hme/hme/' /etc/ipf/pfil.ap >/tmp/p && cat /tmp/p >/etc/ipf/pfil.ap
cat >/etc/ipf/ipf.conf <<'X'
pass in quick on lo0 all
pass out quick on lo0 all
pass out quick on hme0 proto tcp all keep state
pass out quick on hme0 proto udp all keep state
pass out quick on hme0 proto icmp all keep state
pass in quick on hme0 proto icmp all icmp-type echo
pass in quick on hme0 proto tcp from 10.99.0.0/24 to any flags A/A
block in on hme0 all
X
svcadm enable network/ipfilter
svcadm disable network/shell:default network/shell:kshell
svcadm disable network/rpc-100235_1/rpc_ticotsord network/rpc-100083_1/rpc_tcp network/rpc-100068_2-5/rpc_udp
grep hme /etc/ipf/pfil.ap
tail -8 $I
svcs -a | egrep 'ipf|pfil'

# ---- Gaim: reconnects by itself, window at the top right ----
pkill gaim
sleep 3
cat >/.gaim/prefs.xml <<'X'
<?xml version='1.0' encoding='UTF-8' ?>

<pref version='1' name='/'>
 <pref name='core'>
  <pref name='away'>
   <pref name='away_when_idle' type='bool' value='0'/>
  </pref>
 </pref>
 <pref name='gaim'>
  <pref name='gtk'>
   <pref name='blist'>
    <pref name='x' type='int' value='985'/>
    <pref name='y' type='int' value='20'/>
    <pref name='width' type='int' value='270'/>
    <pref name='height' type='int' value='420'/>
    <pref name='show_offline_buddies' type='bool' value='1'/>
   </pref>
   <pref name='browsers'>
    <pref name='browser' type='string' value='custom'/>
    <pref name='command' type='string' value='/usr/sfw/bin/mozilla %s'/>
   </pref>
   <pref name='idle'>
    <pref name='reporting_method' type='string' value='none'/>
   </pref>
   <pref name='sound'>
    <pref name='method' type='string' value='none'/>
   </pref>
   <pref name='plugins'>
    <pref name='loaded' type='stringlist'>
     <item value='/usr/lib/gaim/autorecon.so'/>
    </pref>
   </pref>
  </pref>
 </pref>
 <pref name='plugins'>
  <pref name='core'>
   <pref name='autorecon'>
    <pref name='hide_connected_error' type='bool' value='1'/>
    <pref name='hide_connecting_error' type='bool' value='1'/>
    <pref name='restore_state' type='bool' value='1'/>
   </pref>
  </pref>
 </pref>
</pref>
X
chmod 600 /.gaim/prefs.xml

# ---- StarOffice prints through lp ----
for F in /usr/staroffice7/share/psprint/psprint.conf /.staroffice7/user/psprint/psprint.conf; do
  [ -f $F ] && grep -l '^\[Generic Printer\]' $F && {
    nawk '/^\[/{g=($0=="[Generic Printer]")} g&&/^Command=/{$0="Command=/usr/bin/lp -d hpm477"} {print}' $F >/tmp/c && cat /tmp/c >$F
    grep '^Command' $F
  }
done

# ---- the Spreadsheet applet, and menu entries that lead nowhere on this machine ----
# the applet resizes itself to 315x120 inside a synchronized init(); a page that already gives that size makes it a no-op
P=/usr/jdk/instances/jdk1.5.0/demo/applets/SpreadSheet/example1.html
sed 's/width=320 height=120/width=315 height=120/' $P >/tmp/e && cat /tmp/e >$P
# on-screen keyboard and keyboard accessibility (no XKB), nested login, Sun's update service, smart cards, the Java IM demo
# on the Internet, performance meter (needs rstatd, which is off), screen resolution (no RandR), the printers:/// folder
A=/usr/share/applications
C=/usr/share/control-center-2.0/capplets
for f in $A/gok $A/gdmflexiserver-xnest $A/BootsLauncher $A/UpdateManager $A/SDtsmartcardadmin $A/jimregis $A/runjim $A/gperfmeter \
  $C/accessibility-keyboard $C/display-properties $C/printers; do rm -f $f.desktop; done
# the panel's Update Manager button, and Lock Screen, which does nothing for root. Both need the session's gconfd: run in the desktop
HOME=/
export HOME
gconftool-2 --type list --list-type string -s /apps/panel/profiles/default/general/object_id_list_jds '[main_menu]'
gconftool-2 --type bool -s /apps/panel/global/disable_lock_screen true
# the bookmark folder "Java Desktop System": seven links to a redirector and a registration form that no longer exist
pkill mozilla-bin
sleep 5
for B in /.mozilla/default/*.slt/bookmarks.html; do
  nawk '/<H3 .*>Java Desktop System<\/H3>/{s=1} !s{print} s&&/<\/DL><p>/{s=0}' "$B" >/tmp/b && cat /tmp/b >"$B"
done

# ---- no routing daemon: it could learn a default route ----
routeadm -d ipv4-routing -d ipv4-forwarding -d ipv6-routing -d ipv6-forwarding
routeadm -u
routeadm | head -12
ps -ef | egrep 'routed|rdisc' | grep -v grep
ipf -nf /etc/ipf/ipf.conf && echo ipf-ok
# last: it ends the session that ran this. Then a cold start, because the firewall's module is pushed when hme0 is plumbed
sync
svcadm disable network/telnet
