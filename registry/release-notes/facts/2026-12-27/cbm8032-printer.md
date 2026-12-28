# cbm8032: a CBM 4022 printer — facts for release notes

**What changed:** the Commodore CBM 8032 has a printer, Commodore's own CBM 4022 of the same
year, 1980. BASIC, WordPro 4 and VisiCalc all print on it.

**What a visitor can do:** write a letter in WordPro, press F2, `o` and Enter, and take the
page from the printer. In BASIC: `open4,4,7`, `print#4,"Hello, Office"`, `close4`. In VisiCalc:
go to A1, type `/pp`, then the lower right corner such as `b3`, and Enter.

**How it works:** the machine runs in VICE, which has no 4022. The museum's copy of VICE passes on
every byte with its secondary address, because on this bus the address says what a byte means:
text, a number format, a letter of one's own, the line spacing. The pages are drawn by the rules
of the printer's 1980 manual with the letters from its own firmware.

**Found on the way:** a printer asked for at the start of VICE's PET never got onto the PET's bus;
fixed in the museum's copy.

**Not claimed:** the printer's own error messages are not printed.
