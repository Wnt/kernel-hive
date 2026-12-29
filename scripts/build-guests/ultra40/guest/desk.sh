#!/bin/ksh
# desk.sh: the desktop of the museum's ultra40, run once in the guest as root
P=/cdrom/cdrom0
[ -f $P/index.html ] || P=/mnt
mkdir -p /usr/share/ultra40 /Desktop /.dt/sessions /.gnome2
cp $P/index.html /usr/share/ultra40/index.html
cat >/.gnome2/session-manual <<'X'
[Default]
num_clients=1
0,id=u40auto
0,Priority=60
0,RestartCommand=/usr/share/ultra40/autostart
X
printf '%s' /usr/dt/config/Xsession.jds >/.dt/sessions/lastsession
printf 'mode: off\ntimeout: 24:00:00\nlock: False\ndpmsEnabled: False\n' >/.xscreensaver

# ---- the icons on the desktop: file|name|command|picture ----
while IFS='|' read -r f n c i; do
  printf '[Desktop Entry]\nVersion=1.0\nEncoding=UTF-8\nType=Application\nTerminal=0\nName=%s\nExec=%s\nIcon=%s\nStartupNotify=true\n' "$n" "$c" "$i" >"/Desktop/$f.desktop"
done <<'X'
1mozilla|Mozilla|/usr/sfw/bin/mozilla file:///usr/share/ultra40/index.html|/usr/share/pixmaps/mozilla-icon.png
2java2d|Java 2D Demo|/usr/java/bin/java -jar /usr/jdk/instances/jdk1.5.0/demo/jfc/Java2D/Java2Demo.jar|/usr/share/pixmaps/blueprint-sun_java.png
3swingset2|SwingSet2|/usr/java/bin/java -jar /usr/jdk/instances/jdk1.5.0/demo/jfc/SwingSet2/SwingSet2.jar|/usr/share/pixmaps/blueprint-sun_java.png
4jedit|jEdit|/usr/demo/jds/bin/jedit|jEdit.png
5gimp|GIMP|/usr/sfw/bin/gimp-remote-2.0|wilber-icon.png
6calendar|Calendar|/usr/demo/jds/bin/glow|glow-app-icon.png
7terminal|Terminal|gnome-terminal|/usr/share/pixmaps/gnome-terminal.png
star|StarOffice 7|staroffice private:factory/swriter %U|star
X
ls /Desktop

cat >/usr/share/ultra40/autostart <<'X'
#!/bin/sh
/usr/openwin/bin/xset m 1 1 s off -dpms
sleep 8
/usr/sfw/bin/mozilla file:///usr/share/ultra40/index.html &
sleep 5
gnome-terminal --hide-menubar --geometry=80x11-8-48 -t "System activity (prstat)" -e "/usr/bin/prstat -n 8 -s cpu 5" &
/usr/bin/gaim &
X
chmod 755 /usr/share/ultra40/autostart
