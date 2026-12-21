; khui.au3 - the in-guest UI agent for Win9x stations. Runs under AutoIt v3.2.12.1
; (C:\Program Files\AutoIt3\AutoIt3.exe C:\KHUI\KHUI.AU3), listens on TCP :7789 and
; answers one request per connection. Host client: scripts/dev/w9x-ui.py.
;
; Wire:   request  = "<hlen> <blen>\n" + hlen bytes "verb<TAB>arg<TAB>arg" + blen bytes body
;         reply    = bytes, then the agent closes the socket ("ERR ..." on failure)
; The body is only used by `script` (AutoIt source) and `put` (file bytes, written as
; they arrive, so a file of any size passes through without living in a string).
;
; Only the host may call: a peer whose address is not in $KH_ALLOW is dropped before
; a byte is read. On retronet the guest shares L2 with other guests; an agent that
; evaluates AutoIt for anyone who dials it would hand them the station.

#NoTrayIcon
#include "KHLIB.AU3"

Global Const $KH_VERSION = "khui 1"
Global Const $KH_PORT = 7789
; labhost on vmbr-rn, the retronet gateway / a slirp host, classic slirp, loopback
Global Const $KH_ALLOW = "|10.99.0.1|10.99.0.2|10.0.2.2|127.0.0.1|"
Global Const $KH_DIR = "C:\KHUI"
Global $g_seq = 0, $g_quit = 0

_KhInit()
DirCreate($KH_DIR & "\TMP")
TCPStartup()
Global $g_listen = TCPListen("0.0.0.0", $KH_PORT, 8)
If $g_listen = -1 Then Exit 1   ; another agent already owns the port

While Not $g_quit
	Local $c = TCPAccept($g_listen)
	If $c = -1 Then
		Sleep(25)
		ContinueLoop
	EndIf
	If StringInStr($KH_ALLOW, "|" & _Peer($c) & "|") Then _Serve($c)
	TCPCloseSocket($c)
WEnd
TCPShutdown()
Exit 0

Func _Peer($sock)
	Local $sa = DllStructCreate("short;ushort;byte[4];byte[8]"), $len = DllStructCreate("int")
	DllStructSetData($len, 1, 16)
	Local $r = DllCall("wsock32.dll", "int", "getpeername", "int", $sock, "ptr", DllStructGetPtr($sa), "ptr", DllStructGetPtr($len))
	If @error Then Return "?"
	If $r[0] <> 0 Then Return "?"
	Return DllStructGetData($sa, 3, 1) & "." & DllStructGetData($sa, 3, 2) & "." & DllStructGetData($sa, 3, 3) & "." & DllStructGetData($sa, 3, 4)
EndFunc   ;==>_Peer

; read exactly $n bytes as a string; "" + @error on timeout or a closed peer
Func _RecvN($c, $n, $secs = 20)
	Local $s = "", $d, $t = TimerInit()
	While StringLen($s) < $n
		$d = TCPRecv($c, $n - StringLen($s))
		If @error Then Return SetError(1, 0, $s)
		If $d = "" Then
			If TimerDiff($t) > $secs * 1000 Then Return SetError(2, 0, $s)
			Sleep(5)
		Else
			$s &= $d
			$t = TimerInit()
		EndIf
	WEnd
	Return $s
EndFunc   ;==>_RecvN

Func _RecvLine($c)
	Local $s = "", $d, $t = TimerInit()
	While 1
		$d = TCPRecv($c, 1)
		If @error Then Return SetError(1, 0, "")
		If $d = "" Then
			If TimerDiff($t) > 10000 Then Return SetError(2, 0, "")
			Sleep(5)
			ContinueLoop
		EndIf
		If $d = @LF Then Return $s
		$s &= $d
		If StringLen($s) > 32 Then Return SetError(3, 0, "")
	WEnd
EndFunc   ;==>_RecvLine

; send a string or a binary, all of it, in pieces a non-blocking socket will take
Func _SendAll($c, $data)
	Local $bin = IsBinary($data), $len, $off = 1, $n, $piece, $t = TimerInit()
	If $bin Then
		$len = BinaryLen($data)
	Else
		$len = StringLen($data)
	EndIf
	While $off <= $len
		If $bin Then
			$piece = BinaryMid($data, $off, 4096)
		Else
			$piece = StringMid($data, $off, 4096)
		EndIf
		$n = TCPSend($c, $piece)
		If $n > 0 Then
			$off += $n
			$t = TimerInit()
		Else
			If TimerDiff($t) > 20000 Then Return 0
			Sleep(10)
		EndIf
	WEnd
	Return 1
EndFunc   ;==>_SendAll

Func _Serve($c)
	Local $line = _RecvLine($c)
	If @error Then Return
	Local $p = StringSplit($line, " ")
	If $p[0] <> 2 Then Return
	Local $hlen = Int($p[1]), $blen = Int($p[2])
	Local $head = _RecvN($c, $hlen)
	If @error Then Return
	Local $a = StringSplit($head, @TAB)
	Local $verb = $a[1], $reply
	If $verb = "put" Then
		$reply = _Put($c, _A($a, 2), $blen)
	Else
		Local $body = ""
		If $blen > 0 Then
			$body = _RecvN($c, $blen)
			If @error Then Return
		EndIf
		$g_kh_comerr = ""
		$reply = _Do($verb, $a, $body)
		If $g_kh_comerr <> "" Then $reply = "ERR " & $g_kh_comerr & @LF & $reply
	EndIf
	_SendAll($c, $reply)
EndFunc   ;==>_Serve

Func _A(ByRef $a, $i, $def = "")
	If $i <= $a[0] Then Return $a[$i]
	Return $def
EndFunc   ;==>_A

Func _Ok($ok, $what = "")
	If $ok Then Return "OK" & @LF
	Return "ERR " & $what & @LF
EndFunc   ;==>_Ok

Func _Do($verb, ByRef $a, $body)
	Local $h, $r, $i, $o = ""
	Switch $verb
		Case "ping"
			Return $KH_VERSION & " autoit=" & @AutoItVersion & " os=" & @OSVersion & " screen=" & @DesktopWidth & "x" & @DesktopHeight & "x" & @DesktopDepth & @LF
		Case "wins"
			Return _Wins(_A($a, 2) = "all")
		Case "tree"
			Return _Tree(_A($a, 2), Int(_A($a, 3, "99")))
		Case "menu"
			Return _Menu(_A($a, 2))
		Case "at"
			Return _At(Int(_A($a, 2)), Int(_A($a, 3)))
		Case "focus"
			Return _Focus()
		Case "items"
			Return _Items(_A($a, 2), _A($a, 3))
		Case "icons"
			Return _Icons()
		Case "iconset"   ; arg: a guest file holding an "icons" listing
			Return _IconsSet(FileRead(_A($a, 2)))
		Case "bars"
			Return _Bars(_A($a, 2), _A($a, 3) = "all")
		Case "procs"
			Return _Str(ProcessList())
		Case "eval"
			$r = Execute(_A($a, 2))
			$i = @error
			; @error is also what the expression's own last call left behind, so it is
			; reported next to the value instead of replacing it
			If $i And String($r) = "" Then Return "ERR @error=" & $i & " (bad syntax, an unknown function, or the call failed)" & @LF
			If $i Then Return _Str($r) & @LF & "@error=" & $i & @LF
			Return _Str($r) & @LF
		Case "script"
			Return _Script($body, Int(_A($a, 2, "120")))
		Case "get"
			$h = FileOpen(_A($a, 2), 16)
			If $h = -1 Then Return "ERR cannot open " & _A($a, 2) & @LF
			$r = FileRead($h)
			FileClose($h)
			Return $r
		Case "run"
			$r = Run(_A($a, 2), _A($a, 3))
			If @error Then Return "ERR cannot run " & _A($a, 2) & @LF
			Return $r & @LF
		Case "kill"
			Return _Ok(ProcessClose(_A($a, 2)), "no such process")
		Case "send"
			Send(_A($a, 2), Int(_A($a, 3, "0")))
			Return "OK" & @LF
		Case "mmove"
			MouseMove(Int(_A($a, 2)), Int(_A($a, 3)), 0)
			Return "OK" & @LF
		Case "mclick"
			MouseClick(_A($a, 4, "left"), Int(_A($a, 2)), Int(_A($a, 3)), Int(_A($a, 5, "1")), 0)
			Return "OK" & @LF
		Case "quit"
			$g_quit = 1
			Return "OK" & @LF
		Case "restart"   ; after a `put` of new agent files: the new instance takes the port
			TCPCloseSocket($g_listen)
			Run('"' & @AutoItExe & '" "' & @ScriptFullPath & '"', @ScriptDir)
			$g_quit = 1
			Return "OK" & @LF
		Case "selfinstall"   ; started from a CD (D:\AUTOIT3.EXE D:\KHUI.AU3): move in and autostart
			DirCreate($KH_DIR)
			If Not FileCopy(@AutoItExe, $KH_DIR & "\AUTOIT3.EXE", 1) Then Return "ERR cannot copy " & @AutoItExe & @LF
			$r = StringRegExpReplace(@ScriptDir, "\\$", "")   ; a drive root comes with its backslash
			If Not FileCopy($r & "\KHUI.AU3", $KH_DIR & "\KHUI.AU3", 1) Then Return "ERR cannot copy " & $r & "\KHUI.AU3" & @LF
			If Not FileCopy($r & "\KHLIB.AU3", $KH_DIR & "\KHLIB.AU3", 1) Then Return "ERR cannot copy " & $r & "\KHLIB.AU3" & @LF
			FileSetAttrib($KH_DIR & "\*.*", "-R")   ; files copied off a CD arrive read-only
			RegWrite("HKEY_LOCAL_MACHINE\Software\Microsoft\Windows\CurrentVersion\Run", "KHUI", "REG_SZ", _
					$KH_DIR & "\AUTOIT3.EXE " & $KH_DIR & "\KHUI.AU3")
			TCPCloseSocket($g_listen)
			Run('"' & $KH_DIR & '\AUTOIT3.EXE" "' & $KH_DIR & '\KHUI.AU3"', $KH_DIR)
			$g_quit = 1
			Return "OK" & @LF
		Case "video"   ; ChangeDisplaySettings(NULL, CDS_RESET): un-wedge a VBEMP display after a DOS box
			$r = DllCall("user32.dll", "long", "ChangeDisplaySettingsA", "ptr", 0, "long", 0x40000000)
			Return "OK " & $r[0] & @LF
		Case "wait"   ; wait WIN [secs] - until a window matches; prints its handle
			$r = TimerInit()
			While 1
				$h = _W(_A($a, 2))
				If $h <> 0 Then Return _Hx($h) & @TAB & _OneLine(_Text($h, 256), 100) & @LF
				If TimerDiff($r) > Int(_A($a, 3, "10")) * 1000 Then Return "ERR no window " & _A($a, 2) & " after " & _A($a, 3, "10") & " s" & @LF
				Sleep(100)
			WEnd
	EndSwitch

	; everything below acts on a window
	$h = _W(_A($a, 2))
	If $h = 0 Then Return "ERR no window " & _A($a, 2) & @LF
	Local $w = HWnd($h)
	Switch $verb
		Case "text"
			Return WinGetText($w) & @LF
		Case "act"
			WinActivate($w)
			Return _Ok(WinWaitActive($w, "", 3), "window did not become active")
		Case "close"
			Return _Ok(WinClose($w))
		Case "state"
			$r = _A($a, 3)
			$i = @SW_RESTORE
			If $r = "min" Then $i = @SW_MINIMIZE
			If $r = "max" Then $i = @SW_MAXIMIZE
			If $r = "hide" Then $i = @SW_HIDE
			If $r = "show" Then $i = @SW_SHOW
			Return _Ok(WinSetState($w, "", $i))
		Case "move"
			If $a[0] >= 6 Then
				WinMove($w, "", Int($a[3]), Int($a[4]), Int($a[5]), Int($a[6]))
			Else
				WinMove($w, "", Int(_A($a, 3)), Int(_A($a, 4)))
			EndIf
			Return _Rect($h) & @LF
		Case "click"
			Return _Ok(ControlClick($w, "", _C(_A($a, 3)), _A($a, 4, "left"), Int(_A($a, 5, "1"))), "no control " & _A($a, 3))
		Case "csend"
			Return _Ok(ControlSend($w, "", _C(_A($a, 3)), _A($a, 4)), "no control " & _A($a, 3))
		Case "settext"
			Return _Ok(ControlSetText($w, "", _C(_A($a, 3)), _A($a, 4)), "no control " & _A($a, 3))
		Case "gettext"
			Return ControlGetText($w, "", _C(_A($a, 3))) & @LF
		Case "cmd"
			$r = ControlCommand($w, "", _C(_A($a, 3)), _A($a, 4), _A($a, 5))
			If @error Then Return "ERR ControlCommand " & _A($a, 4) & @LF
			Return $r & @LF
		Case "menusel"
			Switch $a[0]
				Case 3
					$r = WinMenuSelectItem($w, "", $a[3])
				Case 4
					$r = WinMenuSelectItem($w, "", $a[3], $a[4])
				Case 5
					$r = WinMenuSelectItem($w, "", $a[3], $a[4], $a[5])
				Case 6
					$r = WinMenuSelectItem($w, "", $a[3], $a[4], $a[5], $a[6])
				Case Else
					Return "ERR menusel WIN ITEM [SUB [SUB [SUB]]]" & @LF
			EndSwitch
			Return _Ok($r, "no such menu item")
		Case "wait"
			Return _Hx($h) & @LF
	EndSwitch
	Return "ERR unknown verb " & $verb & @LF
EndFunc   ;==>_Do

; write the body to a file as it arrives
Func _Put($c, $path, $blen)
	Local $fh = FileOpen($path, 2 + 8 + 16), $got = 0, $d, $t = TimerInit()
	If $fh = -1 Then Return "ERR cannot write " & $path & @LF
	While $got < $blen
		$d = TCPRecv($c, 16384, 1)
		If @error Then ExitLoop
		If BinaryLen($d) = 0 Then
			If TimerDiff($t) > 20000 Then ExitLoop
			Sleep(5)
		Else
			FileWrite($fh, $d)
			$got += BinaryLen($d)
			$t = TimerInit()
		EndIf
	WEnd
	FileClose($fh)
	If $got <> $blen Then Return "ERR short write " & $got & "/" & $blen & @LF
	Return "OK " & $got & @LF
EndFunc   ;==>_Put

; run AutoIt source in its own interpreter and return what it wrote with Out()
Func _Script($src, $secs)
	$g_seq += 1
	Local $f = $KH_DIR & "\TMP\S" & $g_seq & ".AU3"
	Local $fh = FileOpen($f, 2)
	If $fh = -1 Then Return "ERR cannot write " & $f & @LF
	FileWrite($fh, '#NoTrayIcon' & @CRLF & '#include "' & $KH_DIR & '\KHLIB.AU3"' & @CRLF & "_KhInit()" & @CRLF & $src & @CRLF)
	FileClose($fh)
	Local $pid = Run('"' & @AutoItExe & '" /ErrorStdOut "' & $f & '"', $KH_DIR, @SW_HIDE, 2 + 4)
	If @error Then Return "ERR cannot start the interpreter" & @LF
	Local $o = "", $t = TimerInit(), $d
	While 1
		$d = StdoutRead($pid)
		If @error Then ExitLoop
		$o &= $d
		$d = StderrRead($pid)
		If Not @error Then $o &= $d
		If TimerDiff($t) > $secs * 1000 Then
			; NOT killed: a script that sits in a Win9x fault dialog takes the whole GUI
			; down with it when its process is terminated. Look at the screen, then `kill`.
			$o &= @CRLF & "ERR script still running after " & $secs & " s (pid " & $pid & ", source " & $f & "): left alone" & @CRLF
			Return $o
		EndIf
		Sleep(20)
	WEnd
	FileDelete($f)
	Return $o
EndFunc   ;==>_Script
