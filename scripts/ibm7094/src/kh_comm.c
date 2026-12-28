/* s709's telephone lines, which this machine has none of. */
#include "sysdef.h"
int commopen (char *s, int dev) { (void)s; (void)dev; return -1; }
int commgo (int ch, uint32 cmd) { (void)ch; (void)cmd; return 0; }
int commread (int ch) { (void)ch; return 0; }
int commwrite (int ch) { (void)ch; return 0; }
int commdone (int ch) { (void)ch; return 0; }
void commstart (void *vdev) { (void)vdev; }
