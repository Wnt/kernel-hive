; netnew.inc - the client's old network calls (int 0x40 function 53) on
; today's socket calls (functions 74/75).  Same registers as before.
NBUF_SIZE = 16384
nb_head  dd 0
nb_tail  dd 0
nb_dead  dd 0            ; 1: the server closed the connection
nb_retry dd 0            ; idle ticks (0.2 s) until the next sign-on
nb_keep  dd 0            ; idle ticks since the last word from the server
nb_addr  dw 2            ; AF_INET4
nb_port  dw 0
nb_ip    dd 0
         dd 0,0

; bytes that can be read --> eax
net_avail:
    push ebx ecx edx esi edi
    cmp [socket], 0
    jle .count
    cmp [nb_dead], 0
    jnz .count
    mov eax, [nb_head]
    test eax, eax
    jz .read
    mov ecx, [nb_tail]
    sub ecx, eax
    lea esi, [nbuf+eax]
    mov edi, nbuf
    mov [nb_head], 0
    mov [nb_tail], ecx
    cld
    rep movsb
  .read:
    mov esi, NBUF_SIZE
    sub esi, [nb_tail]
    jz .count
    mov edx, [nb_tail]
    add edx, nbuf
    mov ecx, [socket]
    mov edi, 0x40        ; MSG_DONTWAIT
    mov eax, 75
    mov ebx, 7
    int 0x40
    cmp eax, 0
    jg .got
    je .dead             ; 0: closed by the server
    cmp ebx, 6           ; EWOULDBLOCK
    je .count
  .dead:
    mov [nb_dead], 1
    jmp .count
  .got:
    add [nb_tail], eax
    mov [nb_keep], 0
  .count:
    mov eax, [nb_tail]
    sub eax, [nb_head]
    pop edi esi edx ecx ebx
    ret

; next byte --> bl, eax = bytes left
net_getc:
    push ecx
    mov ecx, [nb_head]
    xor eax, eax
    mov bl, 0
    cmp ecx, [nb_tail]
    jae @f
    mov bl, [nbuf+ecx]
    inc [nb_head]
    mov eax, [nb_tail]
    sub eax, [nb_head]
  @@:
    pop ecx
    ret

; esi = address (network order), edx = port --> eax socket or -1
net_open:
    push ebx ecx edx esi edi
    mov [nb_ip], esi
    xchg dl, dh
    mov [nb_port], dx
    mov [nb_head], 0
    mov [nb_tail], 0
    mov [nb_dead], 0
    mov [nb_keep], 0
    mov eax, 75
    mov ebx, 0
    mov ecx, 2           ; AF_INET4
    mov edx, 1           ; SOCK_STREAM
    xor esi, esi
    int 0x40
    cmp eax, -1
    je .end
    push eax
    mov ecx, eax
    mov eax, 75
    mov ebx, 4
    mov edx, nb_addr
    mov esi, 16
    int 0x40
    cmp eax, -1
    pop eax
    jne .end
    mov ecx, eax
    call net_close
    mov eax, -1
  .end:
    pop edi esi edx ecx ebx
    ret

; --> eax 4 connected, 11 closed
net_state:
    mov eax, 11
    cmp [socket], 0
    jle @f
    cmp [nb_dead], 0
    jnz @f
    mov eax, 4
  @@:
    ret

; edx bytes of sbuff --> eax 0 ok
net_send:
    push ebx ecx edx esi edi
    mov ecx, [socket]
    mov esi, edx
    mov edx, sbuff
    xor edi, edi
    mov eax, 75
    mov ebx, 6
    int 0x40
    inc eax              ; -1: failed
    jz .bad
    xor eax, eax
    jmp @f
  .bad:
    mov [nb_dead], 1
    inc eax
  @@:
    pop edi esi edx ecx ebx
    ret

; ecx = socket
net_close:
    push ebx
    cmp ecx, 0
    jle @f
    mov eax, 75
    mov ebx, 1
    int 0x40
  @@:
    mov [socket], 0
    pop ebx
    ret

; main loop, no event: sign on, notice a dead line, keep the line alive
net_idle:
    pushad
    cmp [socket], 0
    jle .off
    cmp [nb_dead], 0
    jnz .lost
    inc [nb_keep]
    cmp [login], 2
    jnz .end
    cmp [nb_keep], 75    ; every 15 s ask for our own user information:
    je .ask              ; this system does not tell a program that the
    cmp [nb_keep], 125   ; other end is gone (after a restore, say), but
    jb .end              ; an answer that does not come in 10 s does
    jmp .lost
  .ask:
    mov [ssnac.wFid], 1
    mov [ssnac.wSid], 0Eh
    mov [ssnac.dRi], 0Eh
    mov eax, ssnac
    mov ebx, buff
    mov ecx, [socket]
    xor edx, edx
    call sendsnac
    jmp .end
  .lost:
    mov ecx, [socket]
    call net_close
    call net_alloff
    mov [nb_retry], 25
    write_debug 'Connection lost'
    jmp .end
  .off:
    cmp [nb_retry], 0
    jz .dial
    dec [nb_retry]
    jmp .end
  .dial:
    call net_signon
  .end:
    popad
    ret

; everybody offline, contact list empty: the server sends it again
net_alloff:
    pushad
    mov [login], 0
    mov [hrf], 0
    mov [uin_ind], 0
    mov [name_ind], 0
    cld
    mov edi, stats
    mov ecx, UINS
    or eax, -1
    rep stosd
    popad
    ret

net_signon:
    pushad
    call net_alloff
    mov [nb_retry], 50
    lea eax, [vtable + vartable.icqip]
    call ip_parser
    call htonl
    mov ebx, ICQ_PORT
    call srv_connect
    popad
    ret

; the message is on its way: empty the field, keep the text on the screen (eax = text, still needed by writemsg)
box_after:
    push eax
    push ecx
    push esi
    push edi
    cld
    mov esi, eax
    mov edi, sentbuff
    mov ecx, 511
  .copy:
    lodsb
    stosb
    test al, al
    jz .done
    loop .copy
    mov byte [edi], 0
  .done:
    mov edi, inputbuff
    mov ecx, 128
    xor eax, eax
    rep stosd
    mov dword [inputbox+42], 0
    mov dword [inputbox+46], 0
    mov dword [inputbox+50], 0
    or word [inputbox+40], ed_focus
    draw_edit_box inputbox
    pop edi
    pop esi
    pop ecx
    pop eax
    mov eax, sentbuff
    ret

buff_zero:
    push edi ecx eax
    cld
    mov edi, buff
    mov ecx, 256
    xor eax, eax
    rep stosd
    pop eax ecx edi
    ret

net_rest:
    cmp [nb_dead], 0
    jz @f
    mov [nb_head], 0
    mov [nb_tail], 0
    mov [hrf], 0
  @@:
    ret

; a second start: bring the window of the running client to the front and end.
; Two clients with one number would throw each other off the server for ever.
only_one:
    pusha
    mov eax, 9
    mov ebx, nbuf        ; this process
    mov ecx, -1
    int 0x40
    mov ebp, eax         ; the highest slot
    xor edx, edx
  .slot:
    inc edx
    cmp edx, ebp
    ja .alone
    mov eax, 9
    mov ebx, nbuf+1024
    mov ecx, edx
    int 0x40
    cmp word [nbuf+1024+50], 9   ; 9: a free slot
    je .slot
    mov eax, dword [nbuf+1024+30]
    cmp eax, dword [nbuf+30] ; only an older one counts, so two starts at once leave one
    jae .slot
    mov esi, nbuf+10
    mov edi, nbuf+1024+10
    mov ecx, 11
    cld
    repe cmpsb
    jne .slot
    mov eax, 18
    mov ebx, 22
    mov ecx, 2           ; out of the taskbar, by slot
    int 0x40
    mov eax, 18
    mov ebx, 3
    mov ecx, edx         ; and on top
    int 0x40
    or eax, -1
    int 0x40
  .alone:
    mov edi, nbuf        ; the rest of the program believes in empty buffers
    mov ecx, 512
    xor eax, eax
    cld
    rep stosd
    popa
    ret
