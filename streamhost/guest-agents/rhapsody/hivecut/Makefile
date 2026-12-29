# Builds HiveCut.app inside Rhapsody DR2:  make && make install
CC = cc
CFLAGS = -O2 -Wall
OBJS = main.o timeline.o views.o player.o edit.o movie.o cinepak.o
LIBS = -framework AppKit -framework Foundation -framework SoundKit
# The Workspace refuses to start a program without this segment ("not a valid program").
ICON = -sectcreate __ICON __header HiveCut.iconheader -sectcreate __ICON app HiveCut.tiff \
	-segprot __ICON r r
APP = HiveCut.app
DEST = /Local/Applications

all: $(APP)

$(APP): HiveCut Info-nextstep.plist Demo.hivecut HiveCut.tiff
	rm -rf $(APP)
	mkdir $(APP) $(APP)/Resources
	cp HiveCut $(APP)/HiveCut
	strip $(APP)/HiveCut
	cp Info-nextstep.plist Demo.hivecut HiveCut.tiff $(APP)/Resources

HiveCut: $(OBJS) HiveCut.iconheader HiveCut.tiff
	$(CC) -o HiveCut $(OBJS) $(LIBS) $(ICON)

main.o timeline.o views.o player.o: app.h edit.h movie.h
edit.o movie.o: edit.h movie.h cinepak.h
cinepak.o: cinepak.h

install: $(APP)
	rm -rf $(DEST)/$(APP)
	cp -r $(APP) $(DEST)
	chmod -R a+rX $(DEST)/$(APP)

clean:
	rm -rf $(APP) HiveCut $(OBJS)
