;----------------------------------------
; engine/msg_line.asm — Obsługa drugiej linii statusowej (MESSAGE LINE)
;----------------------------------------

msg_ptr_lo  dta $00
msg_ptr_hi  dta $00
msg_timer   dta $00
msg_len     dta $00
msg_offset  dta $00

msg_buf     .ds 36

;==============================================================
; msg_show — Rozpoczyna wyświetlanie komunikatu
; In: A = wskaźnik LO do ciągu znaków, Y = wskaźnik HI
;==============================================================
.proc msg_show
    sta msg_ptr_lo
    sty msg_ptr_hi
    jsr msg_present_next_sentence
    rts
.endp

;==============================================================
; msg_present_next_sentence — Parsuje i wyświetla jedno zdanie
;==============================================================
.proc msg_present_next_sentence
    ; 1. Kopiuj msg_ptr do ZP SRC_TMP
    lda msg_ptr_lo
    sta SRC_TMP
    lda msg_ptr_hi
    sta SRC_TMP+1

    ; 2. Wyczyszczenie tymczasowego bufora msg_buf (36 bajtów)
    ldx #35
    lda #0
@clr_buf
    sta msg_buf,x
    dex
    bpl @clr_buf

    ; 3. Pętla czytania i konwersji znaków
    ldy #0              ; offset w bajtach źródłowych
    ldx #0              ; licznik znaków w msg_buf (0..36)

@parse_loop
    cpx #36
    bcs @parse_done     ; max 36 znaków

    lda (SRC_TMP),y
    beq @parse_done     ; $00 = koniec ciągu
    cmp #$26            ; ASCII '&'
    beq @parse_done
    cmp #$06            ; screencode '&'
    beq @parse_done

    cmp #$80
    bcc @ascii

    ; Polska litera: kod ekranowy | $80, zakodowany przy budowaniu
    ; (world_builder/text_encoding.py) — wystarczy zdjąć bit 7
    and #$7F
    jmp @store_char

@ascii
    jsr convert_ascii_to_screencode

@store_char
    sta msg_buf,x
    inx
    iny
    jmp @parse_loop

@parse_done
    ; Zaktualizuj msg_ptr o liczbę przeczytanych bajtów Y
    tya
    clc
    adc msg_ptr_lo
    sta msg_ptr_lo
    bcc @no_hi_carry
    inc msg_ptr_hi
@no_hi_carry

    stx msg_len

    ; Oblicz przesunięcie centrujące P = (36 - L) / 2
    lda #36
    sec
    sbc msg_len
    lsr
    sta msg_offset

    ; Wyczyszczenie 36 znaków wiadomości w VRAM
    jsr clear_msg_line_display

    ; Kopiuj msg_buf do VRAM (od GAME_SCREEN_A2 + 42 + P)
    lda msg_len
    beq @finish_present

    ldx #0
@copy_to_vram
    lda msg_buf,x
    ldy msg_offset
    sta GAME_SCREEN_A2 + 42,y
    inc msg_offset
    inx
    cpx msg_len
    bne @copy_to_vram

@finish_present
    lda #1
    sta MSG_STATE       ; 1 = wyświetlanie zdania
    lda #250
    sta msg_timer       ; 5 sekund (250 klatek przy 50 Hz)
    rts
.endp

;==============================================================
; convert_ascii_to_screencode — Konwertuje pojedynczy znak ASCII/screencode
;==============================================================
.proc convert_ascii_to_screencode
    cmp #32
    bcc @screencode     ; < 32 -> już screencode (0..31)
    cmp #96
    bcc @ascii_upper    ; 32..95 -> odejmij 32 (32=' '->0, 65='A'->33, itd.)
    cmp #128
    bcc @done           ; 96..127 -> lowercase / pozostaw
@done
    rts
@ascii_upper
    sec
    sbc #32
    rts
@screencode
    rts
.endp

;==============================================================
; clear_msg_line_display — Czyszczenie 36 znaków linii wiadomości
;==============================================================
.proc clear_msg_line_display
    ldx #35
    lda #0
@clear
    sta GAME_SCREEN_A2 + 42,x
    dex
    bpl @clear
    rts
.endp

;==============================================================
; msg_update — Wywoływana z VBLANK co klatkę (50 Hz)
;==============================================================
.proc msg_update
    lda MSG_STATE
    beq @done           ; 0 = brak wiadomości

    dec msg_timer
    lda msg_timer
    cmp #50
    bne @chk_zero
    ; Pozostała 1 sekunda -> stan 2
    lda #2
    sta MSG_STATE
    rts

@chk_zero
    lda msg_timer
    beq @timer_zero
    rts

@timer_zero
    ; Koniec 5 sekund -> czyść i stan 0
    jsr clear_msg_line_display
    lda #0
    sta MSG_STATE

    ; Czy po separatorze '&' znajduje się kolejne zdanie?
    lda msg_ptr_lo
    sta SRC_TMP
    lda msg_ptr_hi
    sta SRC_TMP+1
    ldy #0
    lda (SRC_TMP),y
    cmp #$26            ; ASCII '&'
    beq @next_sentence
    cmp #$06            ; screencode '&'
    beq @next_sentence
    rts

@next_sentence
    inc msg_ptr_lo
    bne @no_hi
    inc msg_ptr_hi
@no_hi
    jsr msg_present_next_sentence

@done
    rts
.endp
