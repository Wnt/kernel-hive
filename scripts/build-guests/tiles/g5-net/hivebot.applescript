-- The museum's bot in the Address Book: iChat 3 shows a buddy by the name on its card.
tell application "Address Book"
	if not (exists person "HiveBot") then
		set p to make new person with properties {first name:"HiveBot"}
		make new AIM handle at end of AIM Handles of p with properties {label:"work", value:"10000"}
		save addressbook
	end if
	quit
end tell
