-- The museum's fax machines in the Address Book, from the file that phonebook.py wrote for
-- efax-gtk: a name, ASCII 3 and a number on each line. Doing it twice changes nothing.
-- Apple's own card goes: it has a number, so the fax window lists it, and nobody answers there.
on run argv
	set the text item delimiters to ASCII character 3
	set rows to paragraphs of (read POSIX file (item 1 of argv))
	tell application "Address Book"
		delete (every person whose organization is "Apple Computer Inc.")
		repeat with one in rows
			set r to contents of one
			if (count of text items of r) is 2 then
				set who to text item 1 of r
				if not (exists person who) then
					set p to make new person with properties {first name:who, note:"Kernel Hive museum"}
					make new phone at end of phones of p with properties {label:"work fax", value:text item 2 of r}
				end if
			end if
		end repeat
		save addressbook
		quit
	end tell
end run
