; khmouse.asm -- Windows 3.1x mouse driver with an absolute pointer, for QEMU.
;
; It takes the place of MOUSE.DRV. The PC's own PS/2 mouse gives the interrupt
; (IRQ 12); where the pointer is and which buttons are down comes from the
; VMware mouse that every QEMU PC with vmport=on has at I/O port 5658h.
;
; Why a driver and not a program: a program that moves the pointer with
; SetCursorPos only runs when the program in front lets it. Paintbrush, and any
; program that follows the button in a loop of its own, does not. A driver
; reports from the interrupt, so the pointer moves whatever Windows is doing.
;
; Build: see build.sh (Open Watcom 1.9).

        .386
        name    MOUSE

VMPORT          equ 5658h
VMMAGIC         equ 564D5868h
VMCMD_DATA      equ 39
VMCMD_STATUS    equ 40
VMCMD_COMMAND   equ 41
VMM_ENABLE      equ 45414552h
VMM_DISABLE     equ 000000F5h
VMM_ABSOLUTE    equ 53424152h
VMM_VERSION     equ 3442554Ah

SF_MOVEMENT     equ 0001h
SF_B1_DOWN      equ 0002h
SF_B1_UP        equ 0004h
SF_B2_DOWN      equ 0008h
SF_B2_UP        equ 0010h
SF_ABSOLUTE     equ 8000h

BTN_LEFT        equ 20h
BTN_RIGHT       equ 10h

IRQ12_VECTOR    equ 74h

_DATA   segment word public use16 'DATA'
eventProc       dd 0            ; USER's mouse event procedure
oldVector       dd 0            ; interrupt 74h before us
lastX           dw 0FFFFh
lastY           dw 0FFFFh
buttons         db 0            ; the buttons as Windows last heard of them
enabled         db 0
busy            db 0            ; inside eventProc
again           db 0            ; an interrupt came meanwhile
_DATA   ends

DGROUP  group   _DATA

_TEXT   segment word public use16 'CODE'
        assume  cs:_TEXT, ds:DGROUP

; vmware command in CX, argument in EBX -> EAX, EBX, ECX, EDX
vmcall  proc near
        mov     eax, VMMAGIC
        mov     dx, VMPORT
        in      eax, dx
        ret
vmcall  endp

; The library's start and end have nothing to do.
LibMain proc far
        mov     ax, 1
        retf
LibMain endp

WEP     proc far
        mov     ax, 1
        retf    2
WEP     endp

; WORD Inquire(LPMOUSEINFO): the 14 bytes USER asks for before Enable.
Inquire proc far
        push    bp
        mov     bp, sp
        push    di
        les     di, [bp+6]
        cld
        mov     ax, 1           ; msExist
        stosb
        xor     ax, ax          ; msRelative = 0: absolute
        stosb
        mov     ax, 2           ; msNumButtons
        stosw
        mov     ax, 100         ; msRate, interrupts a second
        stosw
        xor     ax, ax
        stosw                   ; msXThreshold
        stosw                   ; msYThreshold
        stosw                   ; msXRes
        stosw                   ; msYRes
        mov     ax, 14
        pop     di
        pop     bp
        retf    4
Inquire endp

MouseGetIntVect proc far
        mov     ax, IRQ12_VECTOR
        retf
MouseGetIntVect endp

; int 15h, ax/bh given; tried three times, as a mouse may ask for a resend.
ps2call proc near
        mov     cx, 3
ps2try: push    ax
        push    bx
        push    cx
        int     15h
        pop     cx
        pop     bx
        pop     ax
        jnc     ps2ok
        loop    ps2try
        stc
ps2ok:  ret
ps2call endp

; The BIOS wants a handler before it turns the mouse on. It is never called:
; interrupt 74h is ours.
ps2stub proc far
        retf
ps2stub endp

; void Enable(LPFN eventProc)
Enable  proc far
        push    bp
        mov     bp, sp
        push    ds
        pushad
        push    es
        mov     ax, DGROUP
        mov     ds, ax
        cli
        mov     eax, [bp+6]
        mov     eventProc, eax
        sti
        cmp     enabled, 0
        jne     en_done

        mov     ebx, VMM_ENABLE
        mov     cx, VMCMD_COMMAND
        call    vmcall
        mov     cx, VMCMD_STATUS
        xor     ebx, ebx
        call    vmcall
        or      ax, ax          ; no VMware mouse: leave the machine alone
        jz      en_done
        mov     ebx, 1
        mov     cx, VMCMD_DATA
        call    vmcall
        cmp     eax, VMM_VERSION
        jne     en_done
        mov     ebx, VMM_ABSOLUTE
        mov     cx, VMCMD_COMMAND
        call    vmcall

        mov     ax, 0C205h      ; packets of three bytes
        mov     bh, 3
        call    ps2call
        mov     ax, 0C201h      ; reset
        call    ps2call
        push    cs
        pop     es
        mov     bx, offset ps2stub
        mov     ax, 0C207h
        call    ps2call

        mov     ax, 3500h + IRQ12_VECTOR
        int     21h
        mov     word ptr oldVector, bx
        mov     word ptr oldVector+2, es
        push    ds
        push    cs
        pop     ds
        mov     dx, offset MouseInt
        mov     ax, 2500h + IRQ12_VECTOR
        int     21h
        pop     ds
        mov     enabled, 1

        mov     ax, 0C200h      ; on
        mov     bh, 1
        call    ps2call
        cli
        in      al, 0A1h
        and     al, 0EFh
        out     0A1h, al
        sti
en_done:
        pop     es
        popad
        pop     ds
        pop     bp
        retf    4
Enable  endp

; void Disable(void): Windows is going away, or a full-screen DOS program comes.
Disable proc far
        push    ds
        pushad
        push    es
        mov     ax, DGROUP
        mov     ds, ax
        cmp     enabled, 0
        je      di_done
        mov     enabled, 0
        mov     ax, 0C200h
        mov     bh, 0
        call    ps2call
        cli
        in      al, 0A1h
        or      al, 10h
        out     0A1h, al
        sti
        push    ds
        lds     dx, oldVector
        mov     ax, 2500h + IRQ12_VECTOR
        int     21h
        pop     ds
        mov     ebx, VMM_DISABLE
        mov     cx, VMCMD_COMMAND
        call    vmcall
di_done:
        pop     es
        popad
        pop     ds
        retf
Disable endp

; Interrupt 74h. The PS/2 byte only says that there is something to read.
MouseInt proc far
        pushad
        push    ds
        push    es
        cld
        mov     ax, DGROUP
        mov     ds, ax
        in      al, 64h
        and     al, 21h
        cmp     al, 21h
        jne     mi_eoi
        in      al, 60h
mi_eoi: mov     al, 20h
        out     0A0h, al
        out     20h, al
        mov     again, 1
        cmp     busy, 0
        jne     mi_out
        mov     busy, 1
mi_more:
        mov     again, 0
        call    drain
        cli
        cmp     again, 0
        jne     mi_more
        mov     busy, 0
mi_out: pop     es
        pop     ds
        popad
        iret
MouseInt endp

; Report what the VMware mouse holds, in order. Of movements that waited together
; only the last is told: Windows keeps no more than that, and telling each one
; would leave the program in front no time to follow a fast hand.
drain   proc near
dr_next:
        cli
        call    waiting
        jb      dr_done
dr_read:
        mov     ebx, 4
        mov     cx, VMCMD_DATA
        call    vmcall          ; EAX buttons, EBX x, ECX y, EDX wheel
        cmp     al, buttons
        jne     dr_take         ; a button: told where it happened
        push    ax
        push    bx
        push    cx
        call    waiting
        pop     cx
        pop     bx
        pop     ax
        jae     dr_read
dr_take:
        xor     si, si          ; what changed
        cmp     bx, lastX
        jne     dr_moved
        cmp     cx, lastY
        je      dr_still
dr_moved:
        mov     lastX, bx
        mov     lastY, cx
        or      si, SF_MOVEMENT or SF_ABSOLUTE
dr_still:
        mov     ah, buttons
        mov     buttons, al
        xor     ah, al          ; the buttons that changed
        test    ah, BTN_LEFT
        jz      dr_right
        test    al, BTN_LEFT
        jz      dr_lup
        or      si, SF_B1_DOWN
        jmp     dr_right
dr_lup: or      si, SF_B1_UP
dr_right:
        test    ah, BTN_RIGHT
        jz      dr_tell
        test    al, BTN_RIGHT
        jz      dr_rup
        or      si, SF_B2_DOWN
        jmp     dr_tell
dr_rup: or      si, SF_B2_UP
dr_tell:
        or      si, si
        jz      dr_next
        test    si, SF_MOVEMENT ; a button alone: a movement of nothing
        jnz     dr_call
        xor     bx, bx
        xor     cx, cx
dr_call:
        mov     ax, si
        mov     dx, 2           ; two buttons
        xor     si, si          ; no extra information
        xor     di, di
        sti
        push    ds
        call    eventProc
        pop     ds
        jmp     dr_next
dr_done:
        ret
drain   endp

; Carry clear when a whole packet waits.
waiting proc near
        mov     cx, VMCMD_STATUS
        xor     ebx, ebx
        call    vmcall
        cmp     ax, 0FFFFh
        jne     wa_len
        xor     ax, ax
wa_len: cmp     ax, 4
        ret
waiting endp

_TEXT   ends

        public  LibMain, WEP, Inquire, Enable, Disable, MouseGetIntVect
        end     LibMain
