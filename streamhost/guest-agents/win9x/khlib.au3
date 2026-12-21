; khlib.au3 - screen enumeration + interaction helpers for Win9x guests (AutoIt v3.2.12.1,
; the last release that runs on Windows 95/98/Me). Included by the agent (khui.au3) and
; put in front of every `w9x-ui.py script`, so a script can call any function here.
;
; Handles are plain integers inside this file and print as 0x%08X. Every function that
; lists things returns TEXT: one item per line, TAB separated, so the host reads it
; without a parser. Rectangles are SCREEN pixels "x,y,w,h" - the numbers a click needs.
;
; Window spec (WIN): "0x00000B4C" | "" (the active window) | a title substring | an
; AutoIt advanced spec "[CLASS:XLMAIN]". A visible match wins over a hidden one.
; Control spec (CTRL): ClassNN "Button2" | "#1" (control ID) | "0x..." (handle) | text.

Global $g_kh_comerr = ""

Func _KhInit()
	Opt("WinTitleMatchMode", 2)     ; substring
	Opt("MouseCoordMode", 1)        ; screen coordinates
	Opt("CaretCoordMode", 1)
	Opt("TrayAutoPause", 0)         ; a click on the tray icon must not pause the agent
	Opt("SendKeyDelay", 10)
	Opt("WinWaitDelay", 50)
	ObjEvent("AutoIt.Error", "_KhComErr")   ; a COM error is a value, not a fatal dialog
EndFunc   ;==>_KhInit

Func _KhComErr($e)
	$g_kh_comerr = "COM " & Hex($e.number, 8) & " " & StringStripWS($e.windescription, 3) & " " & $e.description
	SetError(1)
EndFunc   ;==>_KhComErr

; ---- small things -----------------------------------------------------------------

; a window handle of either kind (AutoIt HWnd or integer) as an integer
Func _HI($h)
	If IsHWnd($h) Then Return Dec(StringTrimLeft(String($h), 2))
	Return Int($h)
EndFunc   ;==>_HI

Func _Hx($h)
	Return "0x" & Hex(_HI($h), 8)
EndFunc   ;==>_Hx

; Out(text) - what a `script` returns to the host (stdout of the child interpreter).
Func Out($s)
	ConsoleWrite(_Str($s) & @CRLF)
EndFunc   ;==>Out

; any value as text: arrays one row per line, columns TAB separated
Func _Str($v)
	Local $o = "", $i, $j
	If IsArray($v) Then
		If UBound($v, 0) = 1 Then
			For $i = 0 To UBound($v) - 1
				$o &= _Str($v[$i]) & @LF
			Next
		ElseIf UBound($v, 0) = 2 Then
			For $i = 0 To UBound($v) - 1
				For $j = 0 To UBound($v, 2) - 1
					If $j Then $o &= @TAB
					$o &= String($v[$i][$j])
				Next
				$o &= @LF
			Next
		Else
			$o = "<array " & UBound($v, 0) & "D>"
		EndIf
		Return $o
	EndIf
	If IsObj($v) Then Return "<object>"
	If IsHWnd($v) Then Return _Hx($v)
	Return String($v)
EndFunc   ;==>_Str

Func _OneLine($s, $max)
	$s = StringReplace(StringReplace(StringReplace($s, @CRLF, "\n"), @LF, "\n"), @TAB, "\t")
	$s = StringReplace($s, @CR, "\n")
	If StringLen($s) > $max Then $s = StringLeft($s, $max) & "..."
	Return $s
EndFunc   ;==>_OneLine

Func _HInt($s)
	If StringLeft($s, 2) = "0x" Then Return Dec(StringTrimLeft($s, 2))
	Return Int($s)
EndFunc   ;==>_HInt

; ---- raw user32 ---------------------------------------------------------------------

Func _GetWindow($h, $cmd)   ; 5 = GW_CHILD, 2 = GW_HWNDNEXT, 4 = GW_OWNER
	Local $r = DllCall("user32.dll", "int", "GetWindow", "int", $h, "int", $cmd)
	If @error Then Return 0
	Return $r[0]
EndFunc   ;==>_GetWindow

Func _Class($h)
	Local $r = DllCall("user32.dll", "int", "GetClassNameA", "int", $h, "str", "", "int", 256)
	If @error Then Return ""
	Return $r[2]
EndFunc   ;==>_Class

Func _U32($fn, $h)   ; one-handle predicates: IsWindowVisible, IsWindowEnabled, GetDlgCtrlID, GetParent, IsWindow ...
	Local $r = DllCall("user32.dll", "int", $fn, "int", $h)
	If @error Then Return 0
	Return $r[0]
EndFunc   ;==>_U32

Func _Rect($h)   ; screen "x,y,w,h"
	Local $s = DllStructCreate("int;int;int;int")
	DllCall("user32.dll", "int", "GetWindowRect", "int", $h, "ptr", DllStructGetPtr($s))
	Local $l = DllStructGetData($s, 1), $t = DllStructGetData($s, 2)
	Return $l & "," & $t & "," & (DllStructGetData($s, 3) - $l) & "," & (DllStructGetData($s, 4) - $t)
EndFunc   ;==>_Rect

; WM_GETTEXT with a timeout, so a hung window costs 300 ms and not the agent
Func _Text($h, $max = 512)
	Local $res = DllStructCreate("int")
	Local $r = DllCall("user32.dll", "int", "SendMessageTimeoutA", "int", $h, "int", 0x0D, "int", $max, "str", "", _
			"int", 2, "int", 300, "ptr", DllStructGetPtr($res))
	If @error Then Return ""
	If $r[0] = 0 Then Return ""
	Return $r[4]
EndFunc   ;==>_Text

Func _Msg($h, $msg, $w = 0, $l = 0)   ; SendMessage with integer params, 1 s timeout
	Local $res = DllStructCreate("int")
	Local $r = DllCall("user32.dll", "int", "SendMessageTimeoutA", "int", $h, "int", $msg, "int", $w, "int", $l, _
			"int", 2, "int", 1000, "ptr", DllStructGetPtr($res))
	If @error Then Return SetError(1, 0, 0)
	If $r[0] = 0 Then Return SetError(2, 0, 0)
	Return DllStructGetData($res, 1)
EndFunc   ;==>_Msg

Func _MsgStr($h, $msg, $w)   ; SendMessage whose lParam is an out-string (LB_GETTEXT, CB_GETLBTEXT)
	Local $res = DllStructCreate("int")
	Local $r = DllCall("user32.dll", "int", "SendMessageTimeoutA", "int", $h, "int", $msg, "int", $w, "str", "", _
			"int", 2, "int", 1000, "ptr", DllStructGetPtr($res))
	If @error Then Return ""
	Return $r[4]
EndFunc   ;==>_MsgStr

Func _Flags($h)   ; v visible, e enabled
	Local $f = ""
	If _U32("IsWindowVisible", $h) Then $f &= "v"
	If _U32("IsWindowEnabled", $h) Then $f &= "e"
	If $f = "" Then $f = "-"
	Return $f
EndFunc   ;==>_Flags

; ---- resolving specs ----------------------------------------------------------------

; every top-level window, front to back, as integer handles: $a[0] = count
Func _Top()
	Local $a[256], $n = 0, $r = DllCall("user32.dll", "int", "GetDesktopWindow")
	Local $h = _GetWindow($r[0], 5)
	While $h <> 0
		$n += 1
		If $n >= UBound($a) Then ReDim $a[$n * 2]
		$a[$n] = $h
		$h = _GetWindow($h, 2)
	WEnd
	$a[0] = $n
	Return $a
EndFunc   ;==>_Top

; window spec -> integer handle, 0 when nothing matches. Never WinList()/WinGetTitle():
; on Win9x those SendMessage(WM_GETTEXT) and block for as long as the window's thread
; does not pump messages - a full-screen game in its start-up loop froze the agent.
Func _W($s)
	Local $h, $i, $a, $cls = "", $hidden = 0
	If StringLeft($s, 2) = "0x" Then
		$h = Dec(StringTrimLeft($s, 2))
		If _U32("IsWindow", $h) Then Return $h
		Return 0
	EndIf
	If $s = "" Or $s = "active" Then Return _U32x("GetForegroundWindow")
	If StringLeft($s, 7) = "[CLASS:" And StringRight($s, 1) = "]" And Not StringInStr($s, ";") Then
		$cls = StringMid($s, 8, StringLen($s) - 8)
	ElseIf StringLeft($s, 1) = "[" Then
		$h = WinGetHandle($s)   ; any other advanced spec: AutoIt's own matcher
		If @error Then Return 0
		Return _HI($h)
	EndIf
	$a = _Top()
	For $i = 1 To $a[0]
		If $cls <> "" Then
			If _Class($a[$i]) <> $cls Then ContinueLoop
		Else
			If Not StringInStr(_Text($a[$i], 256), $s) Then ContinueLoop
		EndIf
		If _U32("IsWindowVisible", $a[$i]) Then Return $a[$i]
		If $hidden = 0 Then $hidden = $a[$i]
	Next
	Return $hidden
EndFunc   ;==>_W

Func _U32x($fn)   ; no-argument user32 calls: GetForegroundWindow, GetDesktopWindow
	Local $r = DllCall("user32.dll", "int", $fn)
	If @error Then Return 0
	Return $r[0]
EndFunc   ;==>_U32x

Func _Pid($h)
	Local $p = DllStructCreate("dword")
	DllCall("user32.dll", "int", "GetWindowThreadProcessId", "int", $h, "ptr", DllStructGetPtr($p))
	Return DllStructGetData($p, 1)
EndFunc   ;==>_Pid

; control spec -> what AutoIt's Control* functions take
Func _C($s)
	If StringLeft($s, 2) = "0x" Then Return HWnd(Dec(StringTrimLeft($s, 2)))
	If StringLeft($s, 1) = "#" Then Return Int(StringTrimLeft($s, 1))
	Return $s
EndFunc   ;==>_C

; ---- enumeration ----------------------------------------------------------------------

; top-level windows, front to back:  hwnd class flags x,y,w,h exe title
; flags: v visible, e enabled, a active, m minimized, M maximized
Func _Wins($all = 0)
	Local $a = _Top(), $o = "", $i, $h, $f, $pl = ProcessList(), $pid, $exe, $j, $fg = _U32x("GetForegroundWindow")
	For $i = 1 To $a[0]
		$h = $a[$i]
		If Not $all And Not _U32("IsWindowVisible", $h) Then ContinueLoop
		$f = ""
		If _U32("IsWindowVisible", $h) Then $f &= "v"
		If _U32("IsWindowEnabled", $h) Then $f &= "e"
		If $h = $fg Then $f &= "a"
		If _U32("IsIconic", $h) Then $f &= "m"
		If _U32("IsZoomed", $h) Then $f &= "M"
		If $f = "" Then $f = "-"
		$pid = _Pid($h)
		$exe = "?"
		For $j = 1 To $pl[0][0]
			If $pl[$j][1] = $pid Then
				$exe = $pl[$j][0]
				ExitLoop
			EndIf
		Next
		$o &= _Hx($h) & @TAB & _Class($h) & @TAB & $f & @TAB & _Rect($h) & @TAB & $exe & @TAB & _OneLine(_Text($h, 256), 100) & @LF
	Next
	Return $o
EndFunc   ;==>_Wins

; the child windows of WIN, depth first:  <indent>hwnd ClassNN #id flags x,y,w,h text
; ClassNN is numbered the way AutoIt numbers it, so a line's name works in click/csend.
Global $g_kh_cls[1], $g_kh_cnt[1], $g_kh_n = 0

Func _Tree($win, $maxdepth = 99)
	Local $h = _W($win)
	If $h = 0 Then Return "ERR no window " & $win & @LF
	$g_kh_n = 0
	ReDim $g_kh_cls[64]
	ReDim $g_kh_cnt[64]
	Local $o = _Hx($h) & @TAB & _Class($h) & @TAB & _Flags($h) & @TAB & _Rect($h) & @TAB & _OneLine(_Text($h), 100) & @LF
	_TreeWalk($h, 1, $maxdepth, $o)
	Return $o
EndFunc   ;==>_Tree

Func _TreeWalk($h, $depth, $maxdepth, ByRef $o)
	Local $c = _GetWindow($h, 5), $cls, $i, $nn, $pad
	While $c <> 0
		$cls = _Class($c)
		$nn = 0
		For $i = 0 To $g_kh_n - 1
			If $g_kh_cls[$i] = $cls Then
				$g_kh_cnt[$i] += 1
				$nn = $g_kh_cnt[$i]
				ExitLoop
			EndIf
		Next
		If $nn = 0 Then
			If $g_kh_n >= UBound($g_kh_cls) Then
				ReDim $g_kh_cls[$g_kh_n * 2]
				ReDim $g_kh_cnt[$g_kh_n * 2]
			EndIf
			$g_kh_cls[$g_kh_n] = $cls
			$g_kh_cnt[$g_kh_n] = 1
			$g_kh_n += 1
			$nn = 1
		EndIf
		If $depth <= $maxdepth Then
			$pad = ""
			For $i = 1 To $depth
				$pad &= "  "
			Next
			$o &= $pad & _Hx($c) & @TAB & $cls & $nn & @TAB & "#" & _U32("GetDlgCtrlID", $c) & @TAB & _Flags($c) & @TAB & _Rect($c) & @TAB & _OneLine(_Text($c, 200), 80) & @LF
		EndIf
		_TreeWalk($c, $depth + 1, $maxdepth, $o)
		$c = _GetWindow($c, 2)
	WEnd
EndFunc   ;==>_TreeWalk

; the menu bar of WIN and everything under it:  <indent>id flags text
; flags: g grayed, c checked, > has a submenu.  Use the text path with `menusel`.
Func _Menu($win)
	Local $h = _W($win)
	If $h = 0 Then Return "ERR no window " & $win & @LF
	Local $m = _U32("GetMenu", $h)
	If $m = 0 Then Return "ERR window has no menu bar (Office draws command bars: use `bars`)" & @LF
	Local $o = ""
	_MenuWalk($m, 0, $o)
	Return $o
EndFunc   ;==>_Menu

Func _MenuWalk($m, $depth, ByRef $o)
	Local $n = _U32("GetMenuItemCount", $m), $i, $r, $id, $st, $sub, $f, $pad = "", $j
	For $j = 1 To $depth
		$pad &= "  "
	Next
	For $i = 0 To $n - 1
		$r = DllCall("user32.dll", "int", "GetMenuStringA", "int", $m, "int", $i, "str", "", "int", 256, "int", 0x400)
		$st = DllCall("user32.dll", "int", "GetMenuState", "int", $m, "int", $i, "int", 0x400)
		$sub = DllCall("user32.dll", "int", "GetSubMenu", "int", $m, "int", $i)
		$id = DllCall("user32.dll", "int", "GetMenuItemID", "int", $m, "int", $i)
		$f = ""
		If BitAND($st[0], 3) Then $f &= "g"
		If BitAND($st[0], 8) Then $f &= "c"
		If $sub[0] <> 0 Then $f &= ">"
		If $f = "" Then $f = "-"
		If BitAND($st[0], 0x800) And $r[3] = "" Then
			$o &= $pad & "-----" & @LF
		Else
			$o &= $pad & $id[0] & @TAB & $f & @TAB & _OneLine($r[3], 80) & @LF
		EndIf
		If $sub[0] <> 0 Then _MenuWalk($sub[0], $depth + 1, $o)
	Next
EndFunc   ;==>_MenuWalk

; what is under a screen point, innermost first
Func _At($x, $y)
	Local $r = DllCall("user32.dll", "int", "WindowFromPoint", "int", $x, "int", $y)
	If @error Then Return "ERR WindowFromPoint" & @LF
	Local $h = $r[0], $o = ""
	While $h <> 0
		$o &= _Hx($h) & @TAB & _Class($h) & @TAB & "#" & _U32("GetDlgCtrlID", $h) & @TAB & _Flags($h) & @TAB & _Rect($h) & @TAB & _OneLine(_Text($h, 200), 80) & @LF
		$h = _U32("GetParent", $h)
	WEnd
	Return $o
EndFunc   ;==>_At

; active window, focused control, cursor, display mode
Func _Focus()
	Local $h = _U32x("GetForegroundWindow"), $p = MouseGetPos()
	Local $o = "active" & @TAB & _Hx($h) & @TAB & _Class($h) & @TAB & _Rect($h) & @TAB & _OneLine(_Text($h, 256), 100) & @LF
	$o &= "focus" & @TAB & ControlGetFocus("") & @LF
	$o &= "mouse" & @TAB & $p[0] & "," & $p[1] & @LF
	$o &= "screen" & @TAB & @DesktopWidth & "x" & @DesktopHeight & "x" & @DesktopDepth & @LF
	Return $o
EndFunc   ;==>_Focus

; the items of a ListBox, ComboBox or SysListView32
Func _Items($win, $ctl)
	Local $h = _W($win)
	If $h = 0 Then Return "ERR no window " & $win & @LF
	Local $c = _HI(ControlGetHandle(HWnd($h), "", _C($ctl)))
	If $c = 0 Then Return "ERR no control " & $ctl & @LF
	Local $cls = _Class($c), $o = "", $n, $i, $j, $cols
	If StringInStr($cls, "ListView") Then
		$n = ControlListView(HWnd($h), "", HWnd($c), "GetItemCount")
		$cols = ControlListView(HWnd($h), "", HWnd($c), "GetSubItemCount")
		For $i = 0 To $n - 1
			For $j = 0 To $cols
				If $j Then $o &= @TAB
				$o &= ControlListView(HWnd($h), "", HWnd($c), "GetText", $i, $j)
			Next
			$o &= @LF
		Next
	ElseIf StringInStr($cls, "Combo") Then
		$n = _Msg($c, 0x146)   ; CB_GETCOUNT
		For $i = 0 To $n - 1
			$o &= _MsgStr($c, 0x148, $i) & @LF   ; CB_GETLBTEXT
		Next
	ElseIf StringInStr($cls, "List") Then
		$n = _Msg($c, 0x18B)   ; LB_GETCOUNT
		For $i = 0 To $n - 1
			$o &= _MsgStr($c, 0x189, $i) & @LF   ; LB_GETTEXT
		Next
	Else
		Return "ERR " & $cls & " is not a list, combo or list view" & @LF
	EndIf
	Return $o
EndFunc   ;==>_Items

; ---- desktop icons: names and positions --------------------------------------------------

; _Icons() -> one "x,y<TAB>name" line per desktop icon. The desktop is a list view in
; Explorer's process, and LVM_GETITEMPOSITION fills a POINT that must be readable THERE:
; on Win9x a file mapping lives in the shared arena, at the same address in every process.
Func _Icons()
	Local $c = _HI(ControlGetHandle("[CLASS:Progman]", "", "SysListView321"))
	If $c = 0 Then Return "ERR no desktop list view" & @LF
	Local $m = DllCall("kernel32.dll", "int", "CreateFileMappingA", "int", -1, "int", 0, "int", 4, "int", 0, "int", 4096, "int", 0)
	Local $v = DllCall("kernel32.dll", "ptr", "MapViewOfFile", "int", $m[0], "int", 2, "int", 0, "int", 0, "int", 0)
	If $v[0] = 0 Then Return "ERR no shared memory" & @LF
	Local $pt = DllStructCreate("int;int", $v[0]), $o = "", $i
	Local $n = ControlListView("[CLASS:Progman]", "", HWnd($c), "GetItemCount")
	For $i = 0 To $n - 1
		_Msg($c, 0x1010, $i, $v[0])   ; LVM_GETITEMPOSITION
		$o &= DllStructGetData($pt, 1) & "," & DllStructGetData($pt, 2) & @TAB & ControlListView("[CLASS:Progman]", "", HWnd($c), "GetText", $i, 0) & @LF
	Next
	$pt = 0
	DllCall("kernel32.dll", "int", "UnmapViewOfFile", "ptr", $v[0])
	DllCall("kernel32.dll", "int", "CloseHandle", "int", $m[0])
	Return $o
EndFunc   ;==>_Icons

; _IconsSet($list) puts icons where a saved _Icons() listing had them (matched by name;
; names it does not find are reported). Auto Arrange must be off or Explorer moves them back.
Func _IconsSet($list)
	Local $c = _HI(ControlGetHandle("[CLASS:Progman]", "", "SysListView321"))
	If $c = 0 Then Return "ERR no desktop list view" & @LF
	Local $n = ControlListView("[CLASS:Progman]", "", HWnd($c), "GetItemCount"), $o = "", $i, $j, $hit
	Local $rows = StringSplit(StringStripCR($list), @LF)
	For $j = 1 To $rows[0]
		Local $f = StringSplit($rows[$j], @TAB)
		If $f[0] < 2 Then ContinueLoop
		Local $xy = StringSplit($f[1], ",")
		If $xy[0] < 2 Then ContinueLoop
		$hit = 0
		For $i = 0 To $n - 1
			If ControlListView("[CLASS:Progman]", "", HWnd($c), "GetText", $i, 0) = $f[2] Then
				_Msg($c, 0x100F, $i, BitOR(BitAND($xy[1], 0xFFFF), BitShift(BitAND($xy[2], 0xFFFF), -16)))   ; LVM_SETITEMPOSITION
				$hit = 1
				ExitLoop
			EndIf
		Next
		If Not $hit Then $o &= "missing" & @TAB & $f[2] & @LF
	Next
	Return $o & "OK" & @LF
EndFunc   ;==>_IconsSet

; ---- Microsoft Office: command bars are windowless, the object model names them -------

; _Office("Excel") -> the running Application object (0 when it is not running).
; Office 97 registers itself as the active object only once it has LOST the focus
; once, so a just-started app is nudged by activating the taskbar and coming back.
Func _Office($app)
	Local $o = ObjGet("", $app & ".Application")
	If IsObj($o) Then Return $o
	Local $h = WinGetHandle("")
	WinActivate("[CLASS:Shell_TrayWnd]")
	Sleep(150)
	WinActivate($h)
	Sleep(150)
	$o = ObjGet("", $app & ".Application")
	If IsObj($o) Then Return $o
	Return 0
EndFunc   ;==>_Office

; visible command bars and their controls:
;   BAR  name  x,y,w,h
;     id  type  flags  x,y,w,h  caption      (flags: e enabled)
Func _Bars($app, $all = 0)
	Local $x = _Office($app), $o = "", $bar, $c
	If Not IsObj($x) Then Return "ERR " & $app & " is not running (or not yet registered: give another window the focus once)" & @LF
	For $bar In $x.CommandBars
		If $bar.Visible Or $all Then
			$o &= "BAR" & @TAB & $bar.Name & @TAB & $bar.Left & "," & $bar.Top & "," & $bar.Width & "," & $bar.Height
			If Not $bar.Visible Then $o &= @TAB & "hidden"
			$o &= @LF
			If $bar.Visible Then
				For $c In $bar.Controls
					If $c.Visible Then
						$o &= "  " & $c.Id & @TAB & $c.Type & @TAB
						If $c.Enabled Then
							$o &= "e"
						Else
							$o &= "-"
						EndIf
						$o &= @TAB & $c.Left & "," & $c.Top & "," & $c.Width & "," & $c.Height & @TAB & _OneLine($c.Caption, 60) & @LF
					EndIf
				Next
			EndIf
		EndIf
	Next
	Return $o
EndFunc   ;==>_Bars

; centre of a command bar control, "x,y" - found by caption (without the &) or by Id
Func _BarPoint($app, $what)
	Local $x = _Office($app), $bar, $c, $cap
	If Not IsObj($x) Then Return SetError(1, 0, "")
	For $bar In $x.CommandBars
		If $bar.Visible Then
			For $c In $bar.Controls
				If $c.Visible Then
					$cap = StringReplace($c.Caption, "&", "")
					If String($c.Id) = String($what) Or $cap = $what Then
						Return Int($c.Left + $c.Width / 2) & "," & Int($c.Top + $c.Height / 2)
					EndIf
				EndIf
			Next
		EndIf
	Next
	Return SetError(2, 0, "")
EndFunc   ;==>_BarPoint
