#!/bin/sh
# Run as root in the guest after people.sh. What the visitor's Server Admin may do is held in local groups, one for each service:
# operator administers AFP, SMB and iChat, and watches iCal, Open Directory and Web. The people may use the services.
# The limits of Workgroup Manager are set by hand there: Olivia Reed, Privileges, Limited, the four people.
D=/LDAPv3/127.0.0.1
guid() { dscl $D -read "/Users/$1" GeneratedUID | cut -d' ' -f2; }
add() { # group, person
  dscl . -read "/Groups/$1" GroupMembership 2>/dev/null | grep -qw "$2" && return
  dscl . -append "/Groups/$1" GroupMembership "$2"
  dscl . -append "/Groups/$1" GroupMembers "$(guid "$2")"
}
i=260
for g in admin_afp admin_smb admin_jabber monitor_calendar monitor_dirserv monitor_web; do
  dscl . -read /Groups/com.apple.$g PrimaryGroupID >/dev/null 2>&1 || {
    dscl . -create /Groups/com.apple.$g
    dscl . -create /Groups/com.apple.$g PrimaryGroupID $i
    dscl . -create /Groups/com.apple.$g Password '*'
    dscl . -create /Groups/com.apple.$g GeneratedUID "$(uuidgen)"
  }
  add com.apple.$g operator
  i=$((i + 1))
done
for g in afp smb calendar chat; do
  for u in emma james priya tom operator; do add com.apple.access_$g $u; done
done
dscacheutil -flushcache
serveradmin settings info | grep 'ControlLists.*RecordName\|ControlLists.*GroupMembership' | cut -d: -f2-4,6-
