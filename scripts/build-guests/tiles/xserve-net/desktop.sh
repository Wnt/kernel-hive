#!/bin/sh
# Run as the signed-in account, not as root: Safari's home page, the applet at login.
# The server's own page stays a bookmark: Safari's Bookmarks Bar gets it by hand.
defaults write com.apple.Safari HomePage http://search.retronet/
defaults read loginwindow 2>/dev/null | grep -q "Sign In.app" ||
  defaults write loginwindow AutoLaunchedApplicationDictionary -array-add '{Hide=0;Path="/Library/Application Support/Kernel Hive/Sign In.app";}'
echo "desktop done"
