on idle
	try
		tell application "System Events" to set r to (exists process "iChat")
		if r then
			tell application "iChat" to set s to (status is offline)
			if s then
				do shell script "/usr/bin/curl -s -m 2 http://10.99.0.2/ >/dev/null"
				tell application "iChat" to log in
				return 20
			end if
		end if
	end try
	return 15
end idle
