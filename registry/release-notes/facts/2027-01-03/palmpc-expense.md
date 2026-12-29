# palmpc and palmos: facts for release notes

**What changed for visitors:** the Expense button on the PalmPilot's PC works. It opens Excel and makes a claim form of the expenses
written on the PalmPilot; before, it stopped with "Compile error in hidden module". Five expenses of a trip to New York are there from the
start, and a new one written on the PalmPilot joins them after a press on the cradle's button. Excel opens in 2 seconds, not 20.
The PC prints on the museum's HP printer: the claim form, and the memos of PalmPilot Desktop.

**Under the hood:** PalmPilot Desktop 2.0 did not support Excel 97, as its own README says. The PC now has 3Com's upgrade to 2.1 of October
1997, found on the CD of a 1998 book about the PalmPilot. Its disk runs on DMA. One byte of the upgrade's own
program is changed: on a fast machine it said that the report "cannot be started" after the report had been made.
