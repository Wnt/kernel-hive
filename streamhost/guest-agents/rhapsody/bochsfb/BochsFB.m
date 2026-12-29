/*
 * BochsFB: Rhapsody DR2 (Intel) display driver for QEMU's standard VGA
 * (-vga std, PCI 1234:1111), so that the machine can show the screen of a 1998
 * workstation with a 21-inch monitor: 1600x1200 in 24-bit colour.
 *
 * The card is a linear framebuffer in PCI base address 0 plus the Bochs VBE
 * registers (index at 0x1ce, data at 0x1cf). IOFrameBufferDisplay does the rest:
 * the window server draws into the mapped memory, and the cursor is software.
 * Built inside the guest with its own cc and kl_ld, see mk.sh.
 */
#import <driverkit/IOFrameBufferDisplay.h>
#import <driverkit/i386/IOPCIDeviceDescription.h>
#import <driverkit/i386/IOPCIDirectDevice.h>
#import <driverkit/i386/ioPorts.h>
#import <driverkit/generalFuncs.h>
#import <objc/Object.h>

#define VBE_INDEX 0x1ce
#define VBE_DATA 0x1cf
enum { VBE_ID, VBE_XRES, VBE_YRES, VBE_BPP, VBE_ENABLE, VBE_BANK, VBE_VWIDTH, VBE_VHEIGHT, VBE_XOFF, VBE_YOFF };
#define VBE_ON 0x41 /* enabled, linear framebuffer */

/* The kernel server record that kl_ld names; its header does not compile on DR2. */
int BochsFB_instance[1024];

#define RGB32(w, h) {w, h, w, (w) * 4, 60, 0, IO_24BitsPerPixel, IO_RGBColorSpace, "--------RRRRRRRRGGGGGGGGBBBBBBBB", 0, 0}
#define RGB16(w, h) {w, h, w, (w) * 2, 60, 0, IO_15BitsPerPixel, IO_RGBColorSpace, "-RRRRRGGGGGBBBBB", 0, 0}

static const IODisplayInfo modes[] = {
    RGB32(1600, 1200), RGB32(1280, 1024), RGB32(1152, 864), RGB32(1024, 768), RGB32(800, 600),
    RGB16(1600, 1200), RGB16(1280, 1024), RGB16(1152, 864), RGB16(1024, 768), RGB16(800, 600),
};
#define NMODES (sizeof modes / sizeof modes[0])

@interface BochsFB : IOFrameBufferDisplay
@end

static void vbe(int reg, int value)
{
    outw(VBE_INDEX, reg);
    outw(VBE_DATA, value);
}

@implementation BochsFB

+ (BOOL)probe:deviceDescription
{
    IOPCIConfigSpace cfg;
    IORange range[3], *old;
    BochsFB *driver;
    int i;

    if ([self getPCIConfigSpace:&cfg withDeviceDescription:deviceDescription] != IO_R_SUCCESS)
        return NO;
    if (cfg.VendorID != 0x1234 || cfg.DeviceID != 0x1111)
        return NO;
    if ([deviceDescription numMemoryRanges] != 3) {
        IOLog("BochsFB: want 3 memory ranges, have %d\n", [deviceDescription numMemoryRanges]);
        return NO;
    }
    old = [deviceDescription memoryRangeList];
    for (i = 0; i < 3; i++)
        range[i] = old[i];
    range[0].start = cfg.BaseAddress[0] & ~0xf;
    if ([deviceDescription setMemoryRangeList:range num:3]) {
        IOLog("BochsFB: memory at 0x%x is taken\n", range[0].start);
        return NO;
    }
    driver = [[self alloc] initFromDeviceDescription:deviceDescription];
    if (driver == nil)
        return NO;
    [driver setDeviceKind:"Linear Framebuffer"];
    [driver registerDevice];
    return YES;
}

- initFromDeviceDescription:deviceDescription
{
    IODisplayInfo *info;
    IORange *range;
    int mode;

    if ([super initFromDeviceDescription:deviceDescription] == nil)
        return [super free];
    mode = [self selectMode:modes count:NMODES];
    if (mode < 0)
        mode = 0;
    info = [self displayInfo];
    *info = modes[mode];
    info->flags = 0;
    range = [deviceDescription memoryRangeList];
    /* Only the visible part: the kernel has little address space to spare. */
    info->frameBuffer = (void *)[self mapFrameBufferAtPhysicalAddress:range[0].start
                                                               length:(info->rowBytes * info->height + 4095) & ~4095];
    if (info->frameBuffer == 0) {
        IOLog("BochsFB: no room for the framebuffer in the kernel's address space\n");
        return [super free];
    }
    IOLog("BochsFB: %dx%d, %d bytes a line, memory at 0x%x\n", info->width, info->height, info->rowBytes, range[0].start);
    return self;
}

- (void)enterLinearMode
{
    IODisplayInfo *info = [self displayInfo];

    vbe(VBE_ENABLE, 0);
    vbe(VBE_XRES, info->width);
    vbe(VBE_YRES, info->height);
    vbe(VBE_BPP, info->bitsPerPixel == IO_24BitsPerPixel ? 32 : 15);
    vbe(VBE_VWIDTH, info->totalWidth);
    vbe(VBE_XOFF, 0);
    vbe(VBE_YOFF, 0);
    vbe(VBE_ENABLE, VBE_ON);
    /* The attribute controller blanks the picture until its video bit is set. */
    inb(0x3da);
    outb(0x3c0, 0x20);
}

- (void)revertToVGAMode
{
    vbe(VBE_ENABLE, 0);
    [super revertToVGAMode];
}

- setBrightness:(int)level token:(int)t
{
    return self;
}

@end

/* Apple's driver makefiles generate this class. The kernel compares the number with its own. */
@interface BochsFBVersion : Object
+ (int)driverKitVersionForBochsFB;
@end

@implementation BochsFBVersion
+ (int)driverKitVersionForBochsFB
{
    return 500;
}
@end
