import sys
r=sys.argv[1]
p=r+'/hw/isa/pc87560.c'; s=open(p).read()
a='static const VMStateDescription vmstate_pc87560_superio = {\n'; assert s.count(a)==1
s=s.replace(a,'''/*
 * The interrupt controller.  Snapshots taken before this subsection existed
 * do not have it, and then nothing may survive from the machine that ran
 * before the load: an in-service bit or a high input left over from it blocks
 * the IRQ for good, because the restored guest never sends the missing EOI.
 */
static int pc87560_superio_pre_load(void *opaque)
{
    PC87560SuperioState *s = opaque;

    s->pic.imr = 0;
    s->pic.isr = 0;
    s->pic.poll_mode = false;
    s->pic.read_isr = false;
    s->pic.init_phase = 0;
    s->pic.priority_base = 7;
    /* the inputs drive their lines again in their own post_load */
    s->pic.irr = s->pic.line;
    return 0;
}

static int pc87560_superio_post_load(void *opaque, int version_id)
{
    PC87560SuperioState *s = opaque;

    if (s->pic.priority_base < 0 || s->pic.priority_base > 7 ||
        s->pic.init_phase < 0 || s->pic.init_phase > 3) {
        return -EINVAL;
    }
    /* the output is driven again whatever it was before the load */
    s->pic.irq_level = -1;
    pc87560_update_elcr(s);
    return 0;
}

static bool pc87560_pic_needed(void *opaque)
{
    return true;
}

static const VMStateDescription vmstate_pc87560_pic = {
    .name = "pc87560-superio/pic",
    .version_id = 1,
    .minimum_version_id = 1,
    .needed = pc87560_pic_needed,
    .fields = (const VMStateField[]) {
        VMSTATE_UINT8(pic.imr, PC87560SuperioState),
        VMSTATE_UINT8(pic.irr, PC87560SuperioState),
        VMSTATE_UINT8(pic.isr, PC87560SuperioState),
        VMSTATE_UINT8(pic.line, PC87560SuperioState),
        VMSTATE_BOOL(pic.poll_mode, PC87560SuperioState),
        VMSTATE_BOOL(pic.read_isr, PC87560SuperioState),
        VMSTATE_INT32(pic.init_phase, PC87560SuperioState),
        VMSTATE_INT32(pic.priority_base, PC87560SuperioState),
        VMSTATE_END_OF_LIST()
    }
};

'''+a)
i=s.index(a); j=s.index('    .fields',i)
s=s[:j]+'    .pre_load           = pc87560_superio_pre_load,\n    .post_load          = pc87560_superio_post_load,\n    .subsections        = (const VMStateDescription * const []) {\n        &vmstate_pc87560_pic,\n        NULL\n    },\n'+s[j:]
open(p,'w').write(s)
p=r+'/hw/usb/hcd-ohci.c'; s=open(p).read()
a='''    if (!ohci->timed_resume) {
        return 0;
    }
    if (ohci->resume_pending &'''; assert s.count(a)==1
s=s.replace(a,'''    if (!ohci->timed_resume) {
        /* the line may still be as the machine before the load left it */
        ohci_intr_update(ohci);
        return 0;
    }
    if (ohci->resume_pending &''')
open(p,'w').write(s)
