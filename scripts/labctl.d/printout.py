"""What a machine printed goes with its visitor: `labctl reset` empties the file that
SH_RESET_EMPTY names, as the museum's own reset does (empty_printout in serve/reset-tile.sh)."""

import os
import stat
import sys


def empty_printout(folder, env):
    """True if there was a file to empty. No link is followed, no pipe waited for."""
    name = env.get("SH_RESET_EMPTY")
    if not name:
        return False
    try:
        if os.path.basename(name) != name:
            raise OSError("not a file of the station's folder")
        fd = os.open(os.path.join(folder, name), os.O_WRONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
        try:
            if not stat.S_ISREG(os.fstat(fd).st_mode):
                raise OSError("not a plain file")
            os.ftruncate(fd, 0)
        finally:
            os.close(fd)
    except FileNotFoundError:
        return False
    except OSError as e:
        print("reset: %s was not emptied: %s" % (name, e), file=sys.stderr)
        return False
    return True
