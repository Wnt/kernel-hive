#!/bin/sh
# shellcheck disable=SC2006,SC2012,SC2086,SC2188,SC2196  # Solaris 8 /bin/sh has no $( )
# The visitor's texts, the session, the Gaim icon and the bookmarks
cat > /export/home/docs/welcome.txt <<'E'
blade1000 - office and publishing workstation

This is Emacs 20, the programmer's text editor.
Click anywhere in this text and type.

Things to try
  * Paint on the tiger in The GIMP. Right-click the
    picture to open the menus: try Filters, Artistic,
    Apply Canvas. (Cubism takes many minutes.)
  * Click the globe: Netscape opens the museum's web.
    Its Print button prints on the museum's printer.
  * Double-click HiveBot in the Buddy List and say hi.
  * Click Two in the front panel: a newsletter is open
    in StarOffice 7. Click One to come back.
  * Open the small arrow above the text editor icon in
    the front panel to find more programs.
  * Type  gs tiger.ps  in the Terminal to draw the same
    tiger from its PostScript source.

Nothing you change is kept for the next visitor.
E
cat > /.dt/sessions/sessionetc <<'E'
#!/bin/sh
. /.profile
xset -dpms; xset s off; xset s noblank; xset m 1 1; xhost +localhost >/dev/null
cd /export/home/docs || exit 1
rm -f /.netscape/lock; gimp tiger.bmp &
sleep 5
emacs -geometry 62x24+712+48 -fn 9x15 -bg '#f6f0e2' -fg '#2c264e' welcome.txt &
sleep 3
dtterm -geometry 60x10+560+664 -title "Terminal" &
[ -x /opt/icq/bin/gaim ] && /opt/icq/bin/gaim-silmukka &
E
T=/etc/dt/appconfig/types/C; grep BladeGaim $T/blade.dt >/dev/null || { cat >> $T/blade.dt <<'E'
ACTION BladeGaim
{
  LABEL Gaim
  TYPE COMMAND
  WINDOW_TYPE NO_STDIO
  EXEC_STRING /bin/sh -c "pgrep -x gaim >/dev/null || exec /opt/icq/bin/gaim-silmukka"
  DESCRIPTION Gaim
}
E
cat >> $T/blade.fp <<'E'
CONTROL BladeGaim
{
  TYPE icon
  CONTAINER_NAME PersAppsSubpanel
  CONTAINER_TYPE SUBPANEL
  POSITION_HINTS last
  ICON Dtmail
  LABEL Gaim (ICQ)
  PUSH_ACTION BladeGaim
}
E
}
cd /.netscape || exit 1; grep search.retronet bookmarks.html >/dev/null || { sed 's#<DT><A HREF="http://home.netscape.com/bookmark/4_76/ptwebmail.html">WebMail</A>#<DT><A HREF="http://search.retronet/">Museum search</A>\
        <DT><A HREF="file:/export/home/web/index.html">This machine</A>#' bookmarks.html > /tmp/b && cat /tmp/b > bookmarks.html; rm /tmp/b; }; grep -c 'search.retronet\|This machine' bookmarks.html
ls /usr/dt/appconfig/icons/C/Dtmail*; sync
# Without this Gaim's list comes 24 pixels lower at every new sign-in: it saves the place of its contents, dtwm puts the frame there.
grep positionIsFrame /.Xdefaults >/dev/null 2>&1 || echo 'Dtwm*positionIsFrame: False' >> /.Xdefaults
