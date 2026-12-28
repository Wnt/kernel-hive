-- Signs iChat 4 in to the museum's network after a restore. Only the AIM service: the server's own Jabber account asks for a password.
on idle
	try
		tell application "System Events" to set r to (exists process "iChat")
		if r then
			tell application "iChat"
				set a to first service whose service type is AIM
				set s to (status of a is disconnected)
			end tell
			if s then
				do shell script "/usr/bin/curl -s -m 2 http://10.99.0.2/ >/dev/null"
				tell application "iChat" to log in a
				return 20
			end if
		end if
	end try
	return 15
end idle
