/* kh-serial: init keeps a root /bin/sh on COM1 for labctl exec (serial_sh).
 * /etc/ttys: ttyda "/usr/local/bin/kh-serial" unknown on secure
 * The line must be the shell's controlling terminal, or Control-C cannot end a
 * command that hangs. Only root on labhost can open the other end. */
#include <sys/types.h>
#include <sys/ioctl.h>
#include <fcntl.h>
#include <signal.h>
#include <termios.h>
#include <unistd.h>

int main(int argc, char **argv)
{
    static char *env[] = {"PATH=/usr/local/bin:/usr/bin:/bin:/usr/sbin:/sbin", "HOME=/", 0};
    static char *sh[] = {"sh", 0};
    struct termios t;
    int fd, i;

    setsid();
    /* A command left over from the last shell must not go on reading the line. */
    revoke("/dev/ttyda");
    fd = open("/dev/ttyda", O_RDWR);
    if (fd < 0) {
        sleep(5);
        return 1;
    }
    ioctl(fd, TIOCSCTTY, 0);
    tcsetpgrp(fd, getpid());
    tcgetattr(fd, &t);
    t.c_iflag = ICRNL | IGNBRK;
    t.c_oflag = OPOST | ONLCR;
    t.c_lflag = ICANON | ISIG;
    t.c_cflag |= CREAD | CLOCAL | CS8;
    t.c_cc[VINTR] = 3;
    tcsetattr(fd, TCSANOW, &t);
    for (i = 0; i < 3; i++)
        dup2(fd, i);
    if (fd > 2)
        close(fd);
    /* The shell survives the Control-C that ends its command. */
    execve("/bin/sh", sh, env);
    return 1;
}
