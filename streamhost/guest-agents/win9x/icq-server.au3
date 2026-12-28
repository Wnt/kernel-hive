; ICQ 2000b Server tab on the win95 station, no coordinates and no screenshot: prints Host:Port keepalive=N.
; With $SET = 1 (a line the caller prepends) it also writes 10.99.0.2 / keep-alive and applies.
If Not IsDeclared("SET") Then Assign("SET", 0, 2)
Local $P = "Owner Preferences", $m = WinGetHandle("95000"), $t = TimerInit()
WinActivate($m)
ControlClick($m, "", "[ID:1109]")          ; the ICQ button: an owner-drawn popup, driven by keyboard
Sleep(600)
Send("{DOWN 3}{ENTER}")                    ; Add/Invite, View/Change My Details, Preferences
If Not WinWait($P, "", 8) Then
	Out("ERR no preferences window; active=" & WinGetTitle(""))
	Exit
EndIf
Local $lb = ControlGetHandle($P, "", "ListBox1")
Sleep(500)                                                            ; the first page is still being built
ControlClick($P, "", "ListBox1", "left", 1, 60, 50)                   ; Connections, the third line: selecting it by name does not turn the page
Local $tab = 0, $t0 = TimerInit()
While $tab = 0 And TimerDiff($t0) < 3000                              ; the page's own tab control, once it is up
	Sleep(100)
	$tab = ControlGetHandle($P, "Connection Type", "[CLASS:SysTabControl32]")
	If $tab = "" Then $tab = ControlGetHandle($P, "ICQ Server", "[CLASS:SysTabControl32]")
	If $tab = "" Then $tab = 0
WEnd
If $tab = 0 Then Out("WARN no Connections page; listbox sel=" & _Msg($lb, 0x0188))
_Msg($tab, 0x1330, 1, 0)                                              ; TCM_SETCURFOCUS 1 = Server, with its notifications
If Not _WaitCtl($P, "[ID:1017]", 3) Then Out("WARN Server tab not shown; tab sel=" & _Msg($tab, 0x130B))
Out(_Srv($P))
If Eval("SET") And _Srv($P) <> "10.99.0.2:5190 keepalive=1" Then
	ControlSetText($P, "", "[ID:1017]", "10.99.0.2")
	If Not ControlCommand($P, "", "[ID:1040]", "IsChecked", "") Then ControlClick($P, "", "[ID:1040]")
	Out("set to: " & _Srv($P))
	ControlClick($P, "", "[CLASS:Button; TEXT:&Apply]")
	If WinWait("Connection Settings Change", "", 5) Then ControlClick("Connection Settings Change", "", "[ID:2]")
Else
	ControlClick($P, "", "[CLASS:Button; TEXT:&Cancel]")
EndIf
WinWaitClose($P, "", 5)
Out("ms=" & Int(TimerDiff($t)) & " left_open=" & WinExists($P))

Func _Srv($w)
	Return ControlGetText($w, "", "[ID:1017]") & ":" & ControlGetText($w, "", "[ID:1036]") & " keepalive=" & ControlCommand($w, "", "[ID:1040]", "IsChecked", "")
EndFunc

Func _WaitCtl($w, $c, $secs)
	Local $t0 = TimerInit()
	While TimerDiff($t0) < $secs * 1000
		If ControlCommand($w, "", $c, "IsVisible", "") Then Return 1
		Sleep(100)
	WEnd
	Return 0
EndFunc
