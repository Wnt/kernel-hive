# applemenu.pl: HiveCut, HivePaint and HiveWrite in the Apple menu of every program, as a group of
# their own after the system's programs. Run as root in the guest; a second run changes nothing.
# The menu is a property list of AppKit's; the first one is kept beside it as .orig.
$f = "/System/Library/Frameworks/AppKit.framework/Versions/C/Resources/English.lproj/NSAppleMenu-i386.plist";
open(F, $f) || die "$f: $!\n";
@l = <F>;
close(F);
$t = join("", @l);
if ($t =~ /HiveCut/) { print "the menu has them\n"; exit 0; }
$sep = "\t\t{\n\t\t\tNSItemType = NSSeparator;\n\t\t},\n";
$new = "";
foreach $n ("HiveCut", "HivePaint", "HiveWrite") {
  $new .= "\t\t{\n\t\t\tNSItemType = NSFileSystemObject;\n\t\t\tNSItemPath = /Local/Applications/$n.app;\n\t\t},\n";
}
$i = index($t, $sep);
$i >= 0 || die "no separator in $f\n";
substr($t, $i, 0) = $sep . $new;
-f "$f.orig" || rename($f, "$f.orig") || die "$f.orig: $!\n";
unlink($f);
open(F, ">$f") || die "$f: $!\n";
print F $t;
close(F) || die "$f: $!\n";
chmod(0444, $f);
print "added\n";
