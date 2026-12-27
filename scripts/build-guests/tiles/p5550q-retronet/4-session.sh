#!/bin/sh
# p5550q, in the guest as root: Gaim's account, Firefox's pages and the programs CDE opens at login.
# @P@ is RETRONET_ICQ_P5550Q_PASS; fill it in on the way to the guest, never here.
PATH=/usr/bin:/usr/sbin:/usr/dt/bin:/usr/bin/X11
export PATH
T=$(printf '\t')
sed "s/^>*//; s/~/$T/g" >/.gaimrc <<'X'
# .gaimrc v4
users {
~user {
~~ident { 55000 } { @P@ }
~~user_info {
~~}
~~user_opts { 5 } { 1 }
~~proto_opts { 10.99.0.2 } { 5190 } {  } {  } {  } {  } {  }
~~iconfile {  }
~~alias {  }
~}
}
options {
~misc_options { 8 }
~logging_options { 0 }
~blist_options { 634 }
~convo_options { 1283 }
~im_options { 8203 }
~chat_options { 134 }
~font_options { 0 }
~sound_options { 64 }
~away_options { 2 } { 0 }
~report_idle { 0 }
~web_browser { 5 }
~web_command { firefox "%s" }
~blist_pos { 1066 } { 60 } { 196 } { 340 } { 0 } { 0 }
~conv_size { 360 } { 120 } { 40 }
}
X
chmod 600 /.gaimrc
D=$(ls -d /.mozilla/firefox/*.default)
grep -v startup.homepage\" "$D/user.js" >/tmp/u
cat >>/tmp/u <<'X'
user_pref("browser.startup.homepage", "http://search.retronet/|file:///usr/share/man/info/EN_US/a_doc_lib/cmds/aixcmds1/aixcmds1.htm");
user_pref("network.proxy.type", 0);
user_pref("network.dns.disableIPv6", true);
user_pref("browser.search.suggest.enabled", false);
user_pref("security.warn_entering_secure", false);
user_pref("security.warn_leaving_secure", false);
user_pref("security.warn_submit_insecure", false);
user_pref("security.warn_viewing_mixed", false);
user_pref("print.print_command", "lpr");
user_pref("print.postscript.print_command", "lpr");
user_pref("print.printer_PostScript/default.print_command", "lpr");
user_pref("print.printer_PostScript/default.print_paper_name", "A4");
user_pref("print.printer_PostScript/default.print_paper_size_type", 1);
user_pref("print.printer_PostScript/default.print_paper_size_unit", 1);
user_pref("print.printer_PostScript/default.print_paper_width", "210.00");
user_pref("print.printer_PostScript/default.print_paper_height", "297.00");
user_pref("plugins.hide_infobar_for_missing_plugin", true);
X
cp /tmp/u "$D/user.js"
rm /tmp/u
cat >"$D/bookmarks.html" <<'X'
<!DOCTYPE NETSCAPE-Bookmark-file-1>
<META HTTP-EQUIV="Content-Type" CONTENT="text/html; charset=UTF-8">
<TITLE>Bookmarks</TITLE>
<H1>Bookmarks</H1>

<DL><p>
    <DT><H3 PERSONAL_TOOLBAR_FOLDER="true" ID="rdf:#$FvPhC3">Bookmarks Toolbar Folder</H3>
    <DL><p>
        <DT><A HREF="http://search.retronet/" ID="rdf:#$rn0001">Search the web</A>
        <DT><A HREF="http://www.ibm.com/" ID="rdf:#$rn0003">IBM in 1998</A>
        <DT><A HREF="file:///usr/share/man/info/EN_US/a_doc_lib/cmds/aixcmds1/aixcmds1.htm" ID="rdf:#$rn0004">AIX commands</A>
    </DL><p>
</DL><p>
X
sed 's/screenX="[0-9]*" screenY="[0-9]*" width="[0-9]*" height="[0-9]*"/screenX="440" screenY="50" width="610" height="540"/' "$D/localstore.rdf" >/tmp/l
cp /tmp/l "$D/localstore.rdf"
rm /tmp/l
cat >/.dt/sessions/sessionetc <<'X'
#!/bin/sh
PATH=/usr/bin:/usr/dt/bin:/usr/bin/X11:/usr/sbin:/opt/freeware/bin:$PATH; export PATH
LPDEST=hpm477; export LPDEST
xset s off; xset m 1 1
dtterm -geometry 82x18+15+610 -title "System activity (vmstat)" -e /usr/bin/vmstat -It 5 &
dtterm -geometry 80x29+432+444 -title "Terminal" &
wsm &
sleep 25
firefox &
sleep 15
gaim &
X
chmod 755 /.dt/sessions/sessionetc
