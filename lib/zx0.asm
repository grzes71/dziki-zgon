; =============================================================================
; Depacker ZX0 (v2, forward) dla 6502 — format Einara Saukasa
;
; Dane pakuje scripts/zx0.py (czysty Python, bez zależności natywnych).
; Zastępuje lib/rle.asm: lepsza kompresja (obrazek tytułowy 7 696 B → ~3,3 KB
; zamiast 5,9 KB w RLE), kosztem większego, ale wciąż małego kodu.
;
; Wejście:
;   SRC_PTR (word) – adres skompresowanych danych (Strona Zerowa)
;   DST_PTR (word) – adres bufora docelowego (Strona Zerowa)
; Wyjście:
;   SRC_PTR – za ostatnim bajtem strumienia, DST_PTR – za ostatnim zapisanym bajtem
;
; Niszczy: A, X, Y (na wyjściu Y = 0), ZX0_BITS, ZX0_LEN, ZX0_OFS, ZX0_CPY, ZX0_FLAG
; =============================================================================

.macro mZX0_Depack
        lda #<:1
        sta SRC_PTR
        lda #>:1
        sta SRC_PTR+1
        lda #<:2
        sta DST_PTR
        lda #>:2
        sta DST_PTR+1
        jsr ZX0_Depack
.endm

.proc ZX0_Depack
        lda #$80            ; pusty bufor bitów (sam znacznik)
        sta ZX0_BITS
        lda #1              ; początkowy offset = 1
        sta ZX0_OFS
        ldy #0
        sty ZX0_OFS+1

; --- Literały: gamma(długość), potem bajty ---
literals
        jsr get_gamma
        lda SRC_PTR         ; kopiuj ZX0_LEN bajtów ze strumienia
        sta ZX0_CPY
        lda SRC_PTR+1
        sta ZX0_CPY+1
        jsr copy_block
        lda ZX0_CPY
        sta SRC_PTR
        lda ZX0_CPY+1
        sta SRC_PTR+1
        jsr get_bit
        bcs new_offset

; --- Kopia z ostatniego offsetu: gamma(długość) ---
        jsr get_gamma
        jsr copy_match
        jsr get_bit
        bcc literals

; --- Kopia z nowego offsetu: gamma~(MSB), bajt LSB, gamma(długość-1) ---
new_offset
        lda #$FF            ; gamma z odwróconymi bitami danych
        jsr get_gamma_mode
        lda ZX0_LEN+1
        bne done            ; MSB = 256 → znacznik końca
        lda (SRC_PTR),y     ; LSB = (127 - (offset-1) % 128) << 1 | pierwszy bit długości
        inc SRC_PTR
        bne @s3
        inc SRC_PTR+1
@s3     lsr @               ; A = LSB >> 1, C = pierwszy bit gammy długości
        sta ZX0_CPY
        lda #0
        rol @
        sta ZX0_FLAG
        ; offset = MSB * 128 - (LSB >> 1)
        lda ZX0_LEN
        lsr @
        sta ZX0_OFS+1
        lda #0
        ror @
        sec
        sbc ZX0_CPY
        sta ZX0_OFS
        bcs @s4
        dec ZX0_OFS+1
@s4     ; długość = gamma (z pierwszą flagą z LSB) + 1
        lda #0
        sta ZX0_MODE
        jsr gamma_init
        lda ZX0_FLAG
        bne @have_len
        jsr gamma_data
@have_len
        inc ZX0_LEN
        bne @s5
        inc ZX0_LEN+1
@s5     jsr copy_match
        jsr get_bit
        bcc literals
        bcs new_offset

done    rts

; -----------------------------------------------------------------------------
; get_gamma — przeplatana gamma Eliasa → ZX0_LEN (16 bit)
; get_gamma_mode — A = $00 (zwykła) lub $FF (odwrócone bity danych, dla MSB offsetu)
; gamma_data — wejście z pominięciem pierwszej flagi (ZX0_MODE musi być $00)
; Bity czytane są inline (makro mZX0_GetBit), bo to najgorętsza pętla depackera.
; -----------------------------------------------------------------------------
.macro mZX0_GetBit
        asl ZX0_BITS
        bne *+5             ; pomiń jsr refill (3 bajty)
        jsr refill
.endm

get_gamma
        lda #0
get_gamma_mode
        sta ZX0_MODE
        jsr gamma_init
gamma_flag
        mZX0_GetBit
        bcs gamma_done
gamma_data
        mZX0_GetBit
        lda ZX0_MODE
        beq @plain
        rol @               ; odwróć bit: C = !C  (A=$FF: rol → bit0=C, C=1)
        eor #1
        lsr @
@plain
        rol ZX0_LEN
        rol ZX0_LEN+1
        jmp gamma_flag
gamma_done
        rts

gamma_init
        lda #1
        sta ZX0_LEN
        lda #0
        sta ZX0_LEN+1
        rts

; refill — bufor bitów pusty: wczytaj bajt, zwróć jego najstarszy bit w C
refill
        lda (SRC_PTR),y
        inc SRC_PTR
        bne @rs
        inc SRC_PTR+1
@rs     sec
        rol @
        sta ZX0_BITS
        rts

; -----------------------------------------------------------------------------
; get_bit — następny bit strumienia w C (Y musi być 0)
; -----------------------------------------------------------------------------
get_bit
        asl ZX0_BITS
        bne @ok
        lda (SRC_PTR),y
        inc SRC_PTR
        bne @gs
        inc SRC_PTR+1
@gs     sec                 ; nowy znacznik
        rol @
        sta ZX0_BITS
@ok     rts

; -----------------------------------------------------------------------------
; copy_match — kopiuje ZX0_LEN bajtów z (DST_PTR - ZX0_OFS) do DST_PTR
; copy_block — kopiuje ZX0_LEN bajtów z (ZX0_CPY) do (DST_PTR), przesuwa oba
;              wskaźniki; kopia bajt po bajcie w przód, więc nakładanie się
;              (offset < długość) działa poprawnie. Na wyjściu Y = 0.
; -----------------------------------------------------------------------------
copy_match
        lda DST_PTR
        sec
        sbc ZX0_OFS
        sta ZX0_CPY
        lda DST_PTR+1
        sbc ZX0_OFS+1
        sta ZX0_CPY+1
copy_block
        ldy #0
        ldx ZX0_LEN+1       ; pełne strony po 256 B
        beq @partial
@page
        lda (ZX0_CPY),y
        sta (DST_PTR),y
        iny
        bne @page
        inc ZX0_CPY+1
        inc DST_PTR+1
        dex
        bne @page
@partial
        ldx ZX0_LEN         ; reszta (0..255)
        beq @done
@rest
        lda (ZX0_CPY),y
        sta (DST_PTR),y
        iny
        dex
        bne @rest
        tya                 ; przesuń wskaźniki o resztę
        clc
        adc ZX0_CPY
        sta ZX0_CPY
        bcc @c1
        inc ZX0_CPY+1
@c1     tya
        clc
        adc DST_PTR
        sta DST_PTR
        bcc @done
        inc DST_PTR+1
@done
        ldy #0
        rts
.endp
