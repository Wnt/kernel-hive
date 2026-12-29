; KHIDLE.COM -- halt the CPU whenever Windows 3.11 says that it is idle.
;
; Windows' idle loop calls INT 2Fh AX=1689h, and a DOS program that waits for a key
; calls INT 28h. POWER.EXE and DOSIDLE.EXE on this disk guess from how often they are
; called, and on KVM they guessed wrong in most cold boots: 80 % of a host core on an
; idle desktop. Load this before WIN.
;
; Build (OpenWatcom 1.9):  wasm khidle.asm && wlink format dos com file khidle.o name KHIDLE.COM
        .model tiny
        .code
        .386
        org 100h
start:  jmp     init
old28   dd      0
old2f   dd      0
new28:  sti
        hlt
        jmp     dword ptr cs:old28
new2f:  cmp     ax, 1689h
        jne     chain
        sti
        hlt
chain:  jmp     dword ptr cs:old2f

init:   mov     ax, 3528h
        int     21h
        mov     word ptr old28, bx
        mov     word ptr old28+2, es
        mov     ax, 352fh
        int     21h
        mov     word ptr old2f, bx
        mov     word ptr old2f+2, es
        mov     dx, offset new28
        mov     ax, 2528h
        int     21h
        mov     dx, offset new2f
        mov     ax, 252fh
        int     21h
        mov     es, word ptr ds:[2ch]   ; the environment is of no more use
        mov     ah, 49h
        int     21h
        mov     dx, offset init
        int     27h
        end     start
