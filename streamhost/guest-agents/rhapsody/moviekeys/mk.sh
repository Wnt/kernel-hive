#!/bin/sh
# mk.sh: run as root inside Rhapsody, in the folder with MovieKeys.m and addlib.pl. Builds the
# library and has QuickTimePlayer load it. Apple's own program stays beside it as QuickTimePlayer.apple.
set -e
LIB=/usr/local/lib/MovieKeys.dylib
APP=/System/Demos/QuickTimePlayer.app/QuickTimePlayer
mkdir -p /usr/local/lib
cc -O -Wall $CFLAGS -c MovieKeys.m
libtool -dynamic -undefined suppress -install_name $LIB -o $LIB MovieKeys.o \
	-framework AppKit -framework Foundation -framework System
[ -f $APP.apple ] || cp -p $APP $APP.apple
perl addlib.pl $APP.apple $LIB > $APP.new
chmod 555 $APP.new
mv $APP.new $APP
