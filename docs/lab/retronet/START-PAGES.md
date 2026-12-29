# Start pages

A machine's browser opens on a page of its maker, or on another page about the machine, that the
corpus has whole and that has pictures. The museum's own search page (`http://search.retronet/`) is
fine too. News, film and music sites are not start pages.

| Machine | Start page | Why this one |
|---|---|---|
| w2kalpha | `http://www.digital.com/alphaserver/` | the AlphaServer page of December 1996, 25 of 25 pictures |
| win95, win98se, win2000, nt4, winxp | `http://www.microsoft.com/misc/mstw/` | "Microsoft This Week!" of February 1999, 19 of 19 pictures; `home.microsoft.com` lacks 18, and `www.microsoft.com` sends IE on to a page the corpus lacks |
| win311 | `http://www.microsoft.com/windows/ie/win31/main.htm` | Internet Explorer for Windows 3.1, 11 of 11 pictures; its style sheet is lost, see WEB-PROXY.md |
| os2warp | `http://www.ibm.com/` | IBM's front page of May 1998; WebExplorer draws it |
| amigaos35 | `http://www.amiga.de/amigaos35/` | the page of this very system |
| beos | `http://www.be.com/products/beos_tour/` | Be's own tour of the BeOS, 21 of 21 pictures |
| hpuxvue | `http://www.hp.com/ghp/features/iridium/` | HP's feature story on the Iridium satellites, 4 of 4 pictures; HP's later pages come out as bare menus in Mosaic |
| indigo2 | `http://www.sgi.com/Products/hardware/Indigo2/products/` | the Indigo2's product page |
| octane | `http://www.sgi.com/octane/` | the Octane's product page |
| o2, onyx2, fuel | `http://www.sgi.com/` | `/o2/` and `/onyx2/` lack pictures that archive.org does not have either |

## Changing one

1. Score the page with `corpus_completeness.py`, then look at it in the machine's own browser, in a
   clone on the retronet.
2. Restore the golden in the clone and set the page through the exec channel. Do not start the browser.
   - **NT, 2000, XP**: write a `.reg` file with `cmd /c "echo ...>>file"` and import it with `regedit /s`.
     Read the file back first: `regedit /s` on a missing file opens a box that blocks the exec channel.
   - **win98se**: the exec channel cannot write a file, so `start C:\WINDOWS\SYSTEM\MSHTA.EXE http://.../x.hta`
     runs a small script that writes the value.
   - **win95**: the AutoIt agent, `eval` with `RegWrite(...)`.
   - **w2kalpha**: the exec channel is another user than the desktop. Write to
     `HKEY_USERS\<SID of Kernel Hive>\...` with a `.vbs`; the telnet console drops doubled letters, so
     split them (`"ht"+"tp"`).
   - **winxp**: as NT. Run `arp -d 10.99.0.2` before saving, or the machine wakes with a dead address
     for the gateway.
   - **amigaos35**: no exec channel. Edit the `HOME` line of `Prefs/Env-Archive/AWeb3SE/network` in the
     disk image with amitools' `xdftool`.
   - **os2warp**: `HomePage` in `C:\MPTN\ETC\EXPLORE.INI`.
   - **beos**: the address in `UserBootscript`, and Edit, Preferences in NetPositive.
   - **hpuxvue**: `/usr/bin/mosaic`, with `sed` over the serial shell. Keep commands under about 200
     characters: the guest's terminal line hangs on a longer one.
   - **Opera** on win98se and win2000 has its own page in `operaprefs.ini`.
3. Save the golden, run `qemu-img check` on it (`-r leaks` mends lost clusters), restore it in a fresh clone, open the browser and look.
4. Put the disk in place while `kh-viewers` says `free`, and keep the old one.

**ICQ in a clone.** Let only ports 53, 67, 80 and 3128 through to the gateway. The clone has the
station's ICQ number, and a second sign-in would throw the real station out. Save within a few
seconds of the restore, while ICQ still shows its list.
