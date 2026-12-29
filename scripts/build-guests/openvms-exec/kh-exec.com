$! KH_EXEC.COM: runs one command for labctl exec (exec_kind ssh_vms). P1 = command, P2 = marker.
$! Its output goes to a file first: a subshell of PIPE would end the SSH channel with its own end.
$ SET NOON
$ F = "SYS$MANAGER:KH_EXEC_" + F$GETJPI("","PID")
$ OPEN/WRITE KH 'F'.TMP
$ WRITE/SYMBOL KH "$ SET NOON"
$ C = "$ " + P1
$ WRITE/SYMBOL KH C
$ WRITE KH "$ EXIT $STATUS"
$ CLOSE KH
$ @'F'.TMP/OUTPUT='F'.LOG
$ S = $STATUS
$ TYPE 'F'.LOG
$ WRITE SYS$OUTPUT ""
$ WRITE SYS$OUTPUT P2,S
$ DELETE/NOLOG 'F'.*;*
$ EXIT 1
