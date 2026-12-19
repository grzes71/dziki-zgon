;----------------------------------------
; lib/world_renderer.asm — Silnik renderujący świat (World Builder)
;----------------------------------------

;==============================================================
; Tablice offsetów wierszy dla ANTIC 5 (szerokość = 40)
; Używane do błyskawicznego obliczania adresów VRAM: Y * 40
;==============================================================
row_offsets_lo
    dta <(GAME_SCREEN_A5 + 0*40), <(GAME_SCREEN_A5 + 1*40), <(GAME_SCREEN_A5 + 2*40), <(GAME_SCREEN_A5 + 3*40)
    dta <(GAME_SCREEN_A5 + 4*40), <(GAME_SCREEN_A5 + 5*40), <(GAME_SCREEN_A5 + 6*40), <(GAME_SCREEN_A5 + 7*40)
    dta <(GAME_SCREEN_A5 + 8*40), <(GAME_SCREEN_A5 + 9*40), <(GAME_SCREEN_A5 + 10*40), <(GAME_SCREEN_A5 + 11*40)

row_offsets_hi
    dta >(GAME_SCREEN_A5 + 0*40), >(GAME_SCREEN_A5 + 1*40), >(GAME_SCREEN_A5 + 2*40), >(GAME_SCREEN_A5 + 3*40)
    dta >(GAME_SCREEN_A5 + 4*40), >(GAME_SCREEN_A5 + 5*40), >(GAME_SCREEN_A5 + 6*40), >(GAME_SCREEN_A5 + 7*40)
    dta >(GAME_SCREEN_A5 + 8*40), >(GAME_SCREEN_A5 + 9*40), >(GAME_SCREEN_A5 + 10*40), >(GAME_SCREEN_A5 + 11*40)

;==============================================================
; build_screen — buduje ekran z danych mapy dla GAME_SCREEN_ID
;==============================================================
.proc build_screen
    ; 1. Wyczyść COLLISION_GRID (60 bajtów)
    ldy #59
    lda #0
@clear_grid
    sta COLLISION_GRID,y
    dey
    bpl @clear_grid

    ldx GAME_SCREEN_ID
    lda SCREEN_POINTERS_LO,x
    sta SCREEN_PTR
    lda SCREEN_POINTERS_HI,x
    sta SCREEN_PTR+1

    ldy #0
    lda (SCREEN_PTR),y          ; Liczba wpisów (obiekt lub seria obiektów)
    bne @start_objects
    jmp @end                    ; Jeśli 0 -> koniec
@start_objects
    tax                         ; X = licznik wpisów

@object_loop
    ; Advance SCREEN_PTR by 1
    inc SCREEN_PTR
    bne @read_code
    inc SCREEN_PTR+1
@read_code
    ldy #0
    lda (SCREEN_PTR),y
    sta OBJ_CODE
    
    inc SCREEN_PTR
    bne @read_packed
    inc SCREEN_PTR+1
@read_packed
    ; packed_xy = run_flag << 7 | (y_half * 20 + x_half)
    lda (SCREEN_PTR),y
    sta RUN_FLAG                ; bit 7 = seria (za nim bajt parametrów)
    and #$7F
    ; Y = 0 (z ldy #0 wyżej): dzielenie przez 20 odejmowaniem (max 5 obrotów)
@div20
    cmp #20
    bcc @div20_done
    sbc #20                     ; C=1 po cmp
    iny
    bne @div20                  ; zawsze skacze
@div20_done
    asl                         ; x_half * 2 = OBJ_X
    sta OBJ_X
    tya
    asl                         ; y_half * 2 = OBJ_Y
    sta OBJ_Y

    lda #0
    sta RUN_LEFT
    bit RUN_FLAG
    bpl @single
    ; Seria: bajt parametrów = vertical << 7 | step << 4 | (count - 1)
    inc SCREEN_PTR
    bne @read_run
    inc SCREEN_PTR+1
@read_run
    ldy #0
    lda (SCREEN_PTR),y
    sta RUN_FLAG
    and #$0F
    sta RUN_LEFT                ; liczba kopii po pierwszej
    lda RUN_FLAG
    lsr
    lsr
    lsr                         ; A = step * 2 (w znakach) w bitach 1-3
    and #%00001110
    ldy #0
    bit RUN_FLAG
    bmi @run_vertical
    sta RUN_DX
    sty RUN_DY
    bpl @single                 ; N=0 z bit RUN_FLAG -> zawsze skacze
@run_vertical
    sta RUN_DY
    sty RUN_DX
@single

    txa
    pha                         ; Zapisz licznik wpisów

@draw_object
    ; Sprawdź czy ten obiekt to zebrany obiekt Secret na obecnym screenie
    ldy GAME_SCREEN_ID
    lda SECRET_OBJ_SLOT,y
    bmi @not_secret_collected   ; $FF = brak sekretu na tym ekranie
    tay                         ; Y = slot (indeks tablic SECRET_OBJ_*)
    lda SECRET_COLLECTED_FLAGS,y
    beq @not_secret_collected
    lda OBJ_CODE
    cmp SECRET_OBJ_CODE,y
    bne @not_secret_collected
    lda OBJ_X
    cmp SECRET_OBJ_X,y
    bne @not_secret_collected
    lda OBJ_Y
    cmp SECRET_OBJ_Y,y
    bne @not_secret_collected

    ; Jest to zebrany obiekt Secret -> pomiń rysowanie i kolizje!
    jmp @next_copy

@not_secret_collected
    ; Wypakuj rozmiar
    ldx OBJ_CODE
    lda OBJ_SIZE,x
    
    ; Szerokość: górne 4 bity + 1
    pha
    lsr
    lsr
    lsr
    lsr
    clc
    adc #1
    sta OBJ_W
    
    ; Wysokość: dolne 4 bity + 1
    pla
    and #$0F
    clc
    adc #1
    sta OBJ_H

    ; Pobierz wskaźnik kafelków (potrzebny również do wykrywania pustych kafli w kolizjach)
    ldx OBJ_CODE
    lda OBJ_TILES_LO,x
    sta TILE_PTR
    lda OBJ_TILES_HI,x
    sta TILE_PTR+1

    ; --- Oznacz w siatce kolizji, jeśli obiekt jest blokujący ---
    lda OBJ_FLAGS,x
    and #$80
    beq @skip_col_mark
    jsr mark_object_blocking
@skip_col_mark

    ; Rysowanie
    lda #0
    sta TMP_Y
    ldx #0                      ; X = tile index

@row_loop
    lda #0
    sta TMP_X
    
    ; Oblicz DST_PTR używając tablic dla wiersza (OBJ_Y + TMP_Y)
    lda OBJ_Y
    clc
    adc TMP_Y
    tay                         ; Y = Screen Row Index
    lda row_offsets_lo,y
    clc
    adc OBJ_X
    sta DST_PTR
    lda row_offsets_hi,y
    adc #0
    sta DST_PTR+1

    ldy #0                      ; Y = offset w kolumnach na ekranie

@col_loop
    txa
    tay                         ; Y = indeks kafelka
    lda (TILE_PTR),y            ; Pobierz kafelek

    ldy TMP_X                   ; Y = kolumna (offset ekranu dla danego wiersza)
    sta (DST_PTR),y             ; Rysuj na ekran

    inx                         ; Następny kafelek
    
    inc TMP_X
    lda TMP_X
    cmp OBJ_W
    bne @col_loop

    inc TMP_Y
    lda TMP_Y
    cmp OBJ_H
    bne @row_loop

@next_copy
    ; Kolejna kopia w serii?
    lda RUN_LEFT
    beq @next_entry
    dec RUN_LEFT
    lda OBJ_X
    clc
    adc RUN_DX
    sta OBJ_X
    lda OBJ_Y
    clc
    adc RUN_DY
    sta OBJ_Y
    jmp @draw_object

@next_entry
    ; Powrót do pętli głównej
    pla
    tax                         ; Przywróć X (licznik wpisów)

    dex
    beq @end
    jmp @object_loop

@end
    jsr Load_Screen_Enemies
    rts

RUN_FLAG dta $00                ; bajt packed_xy / parametrów serii
RUN_LEFT dta $00                ; ile kopii serii zostało do narysowania
RUN_DX   dta $00                ; krok serii w poziomie (znaki)
RUN_DY   dta $00                ; krok serii w pionie (znaki)
.endp

;==============================================================
; mark_object_blocking — oznacza obiekt w siatce COLLISION_GRID
; Wejście: OBJ_X, OBJ_Y, OBJ_W, OBJ_H
;==============================================================
.proc mark_object_blocking
    lda #0
    sta TMP_TILE_IDX

    lda OBJ_Y
    sta TMP_Y_GRID
@row_loop
    lda OBJ_X
    sta TMP_X_GRID
@col_loop
    ; Sprawdź kafelek pod TMP_TILE_IDX w (TILE_PTR)
    ldy TMP_TILE_IDX
    lda (TILE_PTR),y
    beq @skip_tile_mark

    ; Oblicz Row * 5
    lda TMP_Y_GRID
    asl
    asl            ; Row * 4
    clc
    adc TMP_Y_GRID ; Row * 5
    sta TMP_GRID_INDEX

    ; Dodaj Col / 8
    lda TMP_X_GRID
    lsr
    lsr
    lsr            ; Col / 8
    clc
    adc TMP_GRID_INDEX
    tay            ; Y = index w COLLISION_GRID

    ; Oblicz bit mask (Col & 7)
    lda TMP_X_GRID
    and #$07
    tax            ; X = bit index (0..7)
    lda bit_masks,x

    ; Ustaw bit
    ora COLLISION_GRID,y
    sta COLLISION_GRID,y

@skip_tile_mark
    inc TMP_TILE_IDX

    ; Kolumny loop
    inc TMP_X_GRID
    lda TMP_X_GRID
    sec
    sbc OBJ_X
    cmp OBJ_W
    bcc @col_loop

    ; Wiersze loop
    inc TMP_Y_GRID
    lda TMP_Y_GRID
    sec
    sbc OBJ_Y
    cmp OBJ_H
    bcc @row_loop

    rts

bit_masks
    dta $80, $40, $20, $10, $08, $04, $02, $01

TMP_X_GRID     dta $00
TMP_Y_GRID     dta $00
TMP_GRID_INDEX dta $00
TMP_TILE_IDX   dta $00
.endp

