/* insession <pid> <command> [args]: run a command inside the login session of
 * process <pid> (Workspace), as that session's user. The serial shell is a child
 * of init, and the window server's services are registered in the session's own
 * Mach bootstrap port, so `open` and every application need that port. */
#include <mach/mach.h>
#include <mach/mach_error.h>
#include <stdio.h>
#include <stdlib.h>
#include <pwd.h>
#include <unistd.h>

int main(int argc, char **argv)
{
    mach_port_t task, boot;
    kern_return_t r;
    struct passwd *p = getpwnam("guest");

    if (argc < 3 || !p)
        return 2;
    r = task_by_unix_pid(mach_task_self(), atoi(argv[1]), &task);
    if (r == KERN_SUCCESS)
        r = task_get_bootstrap_port(task, &boot);
    if (r == KERN_SUCCESS)
        r = task_set_bootstrap_port(mach_task_self(), boot);
    if (r != KERN_SUCCESS) {
        fprintf(stderr, "insession: %s\n", mach_error_string(r));
        return 1;
    }
    setgid(p->pw_gid);
    setuid(p->pw_uid);
    chdir(p->pw_dir);
    setenv("HOME", p->pw_dir, 1);
    setenv("USER", "guest", 1);
    execvp(argv[2], argv + 2);
    perror(argv[2]);
    return 1;
}
