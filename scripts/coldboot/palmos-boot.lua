-- palmos-boot.lua — drives a cold PalmPilot to the station's scene, for its golden savestate.
--
-- The station does not run this: it restores sta/palmpro/golden.sta. To make that file again,
-- on a clone (docs/guests/palmos.md, "The savestate"):
--   MAME_NATIVE_BAKE=1, MAME_NATIVE_ARGS="-bios 2.0epro -plugins -autoboot_script <this file>",
--   wait for "Applications Launcher reached" in mame.log, then PAUSE, SAVEST golden, RESUME.
--
-- The frame numbers count the machine's own frames, and a cold start from ROM into zeroed RAM
-- takes the same path every time, so they hold at any speed.
--
-- WHAT IT DOES. Palm OS 2.0 boots to Welcome, then to the digitizer
-- calibration flow, which cannot be skipped and which needs three accurate
-- pen taps. It then lands in Preferences; one tap on the silkscreen
-- Applications button opens the Applications Launcher, which is the exhibit.
--
-- WHY THESE PEN COORDINATES. The values are RAW pen-field units (the driver's
-- PORT_MINMAX(0,0xa0)), and each one is exactly what
-- mame-ctlsock-abs-fields.patch computes for the surface pixel the target is
-- drawn at: raw = round(px * 0xa0 / (surface - 1)), i.e. x*160/159 and
-- y*160/219 on the published 160x220. Calibrating with the patch's OWN map
-- makes the pointer self-consistent by construction: whatever affine map Palm
-- OS derives from these three taps is the exact inverse of the map every
-- later MOVEA goes through. Targets are at surface (10,10), (149,149) and
-- (79,60) -- read off the framebuffer, not guessed -- and the silkscreen
-- Applications button at (14,175), in the unlit Graffiti strip below the LCD.

local n = 0
local m = manager.machine
local px = m.ioport.ports[":PENX"].fields["Pen X"]
local py = m.ioport.ports[":PENY"].fields["Pen Y"]
local pb = m.ioport.ports[":PENB"].fields["Pen Button"]

local ram = m.devices[":maincpu"].spaces["program"]

-- Palm OS keeps its auto-off time, in seconds, in the word at $156 (SysSetAutoOffTime). Zero is
-- never. Its Preferences offer only 1, 2 or 3 minutes, and a museum machine should not go dark
-- while somebody reads the page beside it.
local function stay_on() ram:write_u16(0x156, 0) end

local function pen(x, y) px:set_value(x); py:set_value(y) end
local function down()    pb:set_value(1) end
local function up()      pb:set_value(0) end

-- {frame, action}. A tap is pen-position, then ~0.5 s of held pen: Palm OS
-- samples the digitizer through the 68328's SPI ADC and needs several samples
-- before it accepts a touch, so a one-or-two-frame poke is silently dropped.
local SEQ = {
  { 420, function() pen(10, 7)    end}, { 440, down}, { 470, up},   -- target 1 (10,10)
  { 620, function() pen(150, 109) end}, { 640, down}, { 670, up},   -- target 2 (149,149)
  { 820, function() pen(79, 44)   end}, { 840, down}, { 870, up},   -- target 3 (79,60)
  {1100, function() pen(14, 128)  end}, {1120, down}, {1150, up},   -- silkscreen Applications (14,175)
  {1250, function() pen(80, 110)  end},                             -- park the pen mid-surface, button up
  {1390, stay_on},
  {1400, function() print("palmos-boot: Applications Launcher reached at frame " .. n) end},
}

-- The notifier token MUST stay referenced: an anonymous one is garbage
-- collected and the callback then silently never fires again.
KH_PALMOS_BOOT = emu.add_machine_frame_notifier(function()
  n = n + 1
  for _, e in ipairs(SEQ) do
    if e[1] == n then e[2]() end
  end
end)

print("palmos-boot: scene script armed")
