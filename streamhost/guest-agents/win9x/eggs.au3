; eggs.au3 - performs an Office 97 easter egg's own ritual, in the guest, at a pace a
; visitor can follow. Started by the station menu, which types FLIGHT or PINBALL into
; Start > Run (shortcuts in C:\WINDOWS made by `win95-kit.sh eggs-install`):
;
;   AUTOIT3.EXE EGGS.AU3 excel    Excel 97: the flight simulator
;   AUTOIT3.EXE EGGS.AU3 word     Word 97: pinball
;   AUTOIT3.EXE EGGS.AU3 install  (re)create the two shortcuts
;
; Nothing here is a patch or a shim: every step is the keystroke or click the egg has
; always asked for. The toolbar button and the About box are found by name, so the
; script does not care where the window sits. A copy of the app that is already
; running is closed first; the eggs only arm on a document made by real keystrokes.

#NoTrayIcon
#include "KHLIB.AU3"

Global Const $EGG_OFFICE = "C:\PROGRA~1\MICROS~1\OFFICE"
Global Const $EGG_SELF = '"' & @AutoItExe & '" "' & @ScriptFullPath & '"'

_KhInit()
Opt("SendKeyDelay", 70)
Opt("MouseClickDelay", 60)

If $CmdLine[0] < 1 Then Exit 2
Switch StringLower($CmdLine[1])
	Case "excel"
		Exit _EggExcel()
	Case "word"
		Exit _EggWord()
	Case "install"
		Exit _EggInstall()
EndSwitch
Exit 2

; Start > Run resolves a bare name through shortcuts in the Windows directory.
Func _EggInstall()
	Local $ok = FileCreateShortcut(@AutoItExe, @WindowsDir & "\FLIGHT.LNK", @ScriptDir, '"' & @ScriptFullPath & '" excel', _
			"Excel 97 flight simulator", $EGG_OFFICE & "\EXCEL.EXE")
	$ok += FileCreateShortcut(@AutoItExe, @WindowsDir & "\PINBALL.LNK", @ScriptDir, '"' & @ScriptFullPath & '" word', _
			"Word 97 pinball", $EGG_OFFICE & "\WINWORD.EXE")
	If $ok = 2 Then Return 0
	Return 1
EndFunc   ;==>_EggInstall

; The Office Assistant's balloon (the first-run welcome, a tip of the day) takes the
; keyboard and arrives seconds after the window, later on a busy host. Called before
; every step that types.
Func _EggClear($win)
	For $i = 1 To 5
		If Not WinExists("[CLASS:MSOBALLOON]") Then ExitLoop
		WinActivate("[CLASS:MSOBALLOON]")
		Send("{ESC}")
		Sleep(400)
	Next
	If Not WinActive($win) Then
		WinActivate($win)
		WinWaitActive($win, "", 5)
	EndIf
EndFunc   ;==>_EggClear

; a fresh copy of the app: its window in front, and no balloon for two seconds
Func _EggStart($exe, $win)
	If ProcessExists($exe) Then
		ProcessClose($exe)
		ProcessWaitClose($exe, 10)
		Sleep(1000)
	EndIf
	Run($EGG_OFFICE & "\" & $exe)
	If Not WinWait($win, "", 60) Then Return 0
	Local $quiet = 0
	For $i = 1 To 60
		Sleep(500)
		If WinExists("[CLASS:MSOBALLOON]") Or Not WinActive($win) Then
			_EggClear($win)
			$quiet = 0
		Else
			$quiet += 1
			If $quiet >= 4 Then Return 1
		EndIf
	Next
	Return 0
EndFunc   ;==>_EggStart

Func _EggCtrlShiftClick($x, $y)
	MouseMove($x, $y, 12)
	Sleep(400)
	Send("{CTRLDOWN}{SHIFTDOWN}")
	Sleep(150)
	MouseClick("left", $x, $y, 1, 0)
	Sleep(150)
	Send("{SHIFTUP}{CTRLUP}")
EndFunc   ;==>_EggCtrlShiftClick

; F5, X97:L97, Enter, Tab, then Ctrl+Shift+click the Chart Wizard button.
Func _EggExcel()
	Local Const $win = "[CLASS:XLMAIN]"
	If Not _EggStart("EXCEL.EXE", $win) Then Return 1
	For $try = 1 To 4
		_EggClear($win)
		Send("{F5}")
		If WinWait("Go To", "", 4) Then ExitLoop
	Next
	If Not WinExists("Go To") Then Return 1
	Sleep(400)
	Send("X97:L97")
	Sleep(600)
	Send("{ENTER}")
	Sleep(900)
	Send("{TAB}")
	Sleep(900)
	Local $p = StringSplit(_BarPoint("Excel", "Chart Wizard"), ",")
	If $p[0] <> 2 Then Return 1
	_EggClear($win)
	_EggCtrlShiftClick(Number($p[1]), Number($p[2]))
	Return 0
EndFunc   ;==>_EggExcel

; New document, "Blue", select it, Format > Font: Bold and colour Blue, a space after
; it, Help > About, then Ctrl+Shift+click the Word icon in the About box.
Func _EggWord()
	Local Const $win = "[CLASS:OpusApp]"
	If Not _EggStart("WINWORD.EXE", $win) Then Return 1
	_EggClear($win)
	Send("^n")
	Sleep(1200)
	Send("Blue")
	Sleep(500)
	Send("+{HOME}")
	Sleep(500)
	_EggClear($win)
	Send("!of")
	If Not WinWait("Font", "", 10) Then Return 1
	Sleep(500)
	Send("!yBold")
	Sleep(400)
	Send("!cbb")
	Sleep(600)
	Send("{ENTER}")
	Sleep(400)
	Send("{ENTER}")
	Sleep(1000)
	Send("{END} ")
	Sleep(600)
	_EggClear($win)
	Send("!ha")
	If Not WinWait("About Microsoft Word", "", 10) Then Return 1
	Sleep(700)
	Local $r = WinGetPos("About Microsoft Word")
	If Not IsArray($r) Then Return 1
	_EggCtrlShiftClick($r[0] + 36, $r[1] + 62)
	Return 0
EndFunc   ;==>_EggWord
