#!/bin/sh
# Run once as root in the guest: the people and groups of Riverside Print Studio in Open Directory.
# Reads lines from stdin: first the directory administrator's password, then "shortname password" for each person.
D=/LDAPv3/127.0.0.1
read -r AP
ds() { printf '%s\n' "$AP" | dscl -u sysadmin -p $D "$@"; }
while read -r u p; do
  case $u in
    emma) n="Emma Carter" i=1031 j="Designer" ;;
    james) n="James Holt" i=1032 j="Office manager" ;;
    priya) n="Priya Nair" i=1033 j="Designer" ;;
    tom) n="Tom Becker" i=1034 j="Press operator" ;;
    operator) n="Olivia Reed" i=1040 j="Server operator" ;;
    *) continue ;;
  esac
  dscl $D -read /Users/"$u" UniqueID >/dev/null 2>&1 && continue
  ds -create /Users/"$u"
  ds -create /Users/"$u" UniqueID "$i"
  ds -create /Users/"$u" PrimaryGroupID 20
  ds -create /Users/"$u" RealName "$n"
  ds -create /Users/"$u" FirstName "${n% *}"
  ds -create /Users/"$u" LastName "${n#* }"
  ds -create /Users/"$u" JobTitle "$j"
  ds -create /Users/"$u" NFSHomeDirectory 99
  ds -create /Users/"$u" UserShell /usr/bin/false
  ds -create /Users/"$u" GeneratedUID "$(uuidgen)"
  ds -passwd /Users/"$u" "$p"
done
g() { # short name, id, full name, members...
  s=$1 i=$2 n=$3
  shift 3
  dscl $D -read /Groups/"$s" PrimaryGroupID >/dev/null 2>&1 || {
    ds -create /Groups/"$s"
    ds -create /Groups/"$s" PrimaryGroupID "$i"
    ds -create /Groups/"$s" RealName "$n"
    ds -create /Groups/"$s" GeneratedUID "$(uuidgen)"
  }
  for m; do
    ds -append /Groups/"$s" GroupMembership "$m"
    ds -append /Groups/"$s" GroupMembers "$(dscl $D -read /Users/"$m" GeneratedUID | cut -d' ' -f2)"
  done
}
g design 1026 "Design" emma priya
g office 1027 "Office" james operator
g pressroom 1028 "Pressroom" tom james
g workgroup 1025 "Workgroup" emma james priya tom operator
dscl $D -list /Users UniqueID
dscl $D -list /Groups GroupMembership
