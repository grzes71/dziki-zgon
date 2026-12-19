# Mapa Pamięci i Zużycie RAM — Dziki Zgon

Dokument ten opisuje bieżący podział pamięci RAM komputera Atari 800 XL / 65 XE (64 KB) w projekcie gry. 

## Podsumowanie konfiguracji systemowej

*   **Pamięć RAM**: Dostępna w pełnym zakresie od `$0000` do `$BFFF` (56 KB RAM).
*   **BASIC ROM**: Wyłączony (`PORTB = $FF` / `%11111111`), co zwalnia dodatkowe 8 KB RAM w obszarze `$A000–$BFFF`.
*   **OS ROM**: Włączony (wspiera obsługę przerwań NMI oraz DLI za pośrednictwem handlera OS ROM). RAM pod OS ROM (`$C000–$CFFF` i `$E000–$FFFF`) oraz rejestry sprzętowe (`$D000–$DFFF`) są niedostępne dla kodu gry jako zwykły RAM.

---

## Szczegółowa Tabela Zajętości Pamięci

<!-- Sekcja generowana automatycznie przez scripts/check_memory.py z gen/game.lst, gen/game.lab i dziki_zgon.xex. Nie edytuj ręcznie. -->

| Zakres adresów (Hex) | Rozmiar (Dec) | Nazwa / Symbol | Typ obszaru | Opis i zastosowanie |
| :--- | :--- | :--- | :--- | :--- |
| **`$0600` – `$12E6`** | 3303 B | `title.zx0` | Kod programu | Bajty wyemitowane przez ten plik źródłowy. |
| **`$12E7` – `$1349`** | 99 B | `dziki-zgon.asm` | Dane (Sprites) | Bajty wyemitowane przez ten plik źródłowy. |
| **`$134A` – `$139C`** | 83 B | `moon.asm` | Dane (Sprites) | Bajty wyemitowane przez ten plik źródłowy. |
| **`$139D` – `$13F5`** | 89 B | `title_text.asm` | Dane (Teksty) | Bajty wyemitowane przez ten plik źródłowy. |
| **`$13F6` – `$14F3`** | 254 B | `contents-story_text.asm` | Dane (Teksty) | Bajty wyemitowane przez ten plik źródłowy. |
| **`$14F4` – `$1600`** | 269 B | `zx0.asm` | Kod programu | Bajty wyemitowane przez ten plik źródłowy. |
| **`$2000` – `$202A`** | 43 B | `pmg.asm` | Kod programu | Bajty wyemitowane przez ten plik źródłowy. |
| **`$202B` – `$21E3`** | 441 B | `world_renderer.asm` | Kod programu | Bajty wyemitowane przez ten plik źródłowy. |
| **`$21E4` – `$2233`** | 80 B | `ACTOR_ACTIVE (+19)` | RAM (Bufor .ds) | Bufory runtime (.ds): ACTOR_ACTIVE, ACTOR_X, ACTOR_Y, ACTOR_Y_OLD, ACTOR_INTENT_X, ACTOR_INTENT_Y, ACTOR_DIR, ACTOR_ANIM_FRAME, ACTOR_ANIM_TIMER, ACTOR_ANIM_SPEED, ACTOR_PTRS_TABLE_LO, ACTOR_PTRS_TABLE_HI, ACTOR_ANIM_LIMITS_LO, ACTOR_ANIM_LIMITS_HI, ACTOR_HEIGHT, ACTOR_COLOR, ACTOR_STRATEGY, ACTOR_SPEED, ACTOR_PAUSE_TIMER, ACTOR_TYPE. |
| **`$2234` – `$2234`** | 1 B | `actor.asm` | Kod programu | Bajty wyemitowane przez ten plik źródłowy. |
| **`$2235` – `$2270`** | 60 B | `COLLISION_GRID` | RAM (Bufor .ds) | Bufory runtime (.ds): COLLISION_GRID. |
| **`$2271` – `$2307`** | 151 B | `engine_frame.asm` | Kod programu | Bajty wyemitowane przez ten plik źródłowy. |
| **`$2308` – `$2334`** | 45 B | `engine_scheduler.asm` | Kod programu | Bajty wyemitowane przez ten plik źródłowy. |
| **`$2335` – `$2341`** | 13 B | `input.asm` | Kod programu | Bajty wyemitowane przez ten plik źródłowy. |
| **`$2342` – `$2460`** | 287 B | `player.asm` | Kod programu | Bajty wyemitowane przez ten plik źródłowy. |
| **`$2461` – `$270D`** | 685 B | `npc.asm` | Kod programu | Bajty wyemitowane przez ten plik źródłowy. |
| **`$270E` – `$28C1`** | 436 B | `collision.asm` | Kod programu | Bajty wyemitowane przez ten plik źródłowy. |
| **`$28C2` – `$2955`** | 148 B | `inventory.asm` | Kod programu | Bajty wyemitowane przez ten plik źródłowy. |
| **`$2956` – `$2956`** | 1 B | `dialogue.asm` | Kod programu | Bajty wyemitowane przez ten plik źródłowy. |
| **`$2957` – `$2957`** | 1 B | `quest.asm` | Kod programu | Bajty wyemitowane przez ten plik źródłowy. |
| **`$2958` – `$2958`** | 1 B | `animation.asm` | Kod programu | Bajty wyemitowane przez ten plik źródłowy. |
| **`$2959` – `$29EF`** | 151 B | `world.asm` | Kod programu | Bajty wyemitowane przez ten plik źródłowy. |
| **`$29F0` – `$2A85`** | 150 B | `audio.asm` | Kod programu | Bajty wyemitowane przez ten plik źródłowy. |
| **`$2A86` – `$2C4F`** | 458 B | `render.asm` | Kod programu | Bajty wyemitowane przez ten plik źródłowy. |
| **`$2C50` – `$2C9F`** | 80 B | `rotated_chars_global.asm` | Dane (Tabele) | Bajty wyemitowane przez ten plik źródłowy. |
| **`$2CA0` – `$2DCB`** | 300 B | `rotated_chars_proc.asm` | Kod programu | Bajty wyemitowane przez ten plik źródłowy. |
| **`$2DCC` – `$3089`** | 702 B | `animated_chars.asm` | Dane (Tabele) | Bajty wyemitowane przez ten plik źródłowy. |
| **`$308A` – `$308E`** | 5 B | `msg_line.asm` | Kod programu | Bajty wyemitowane przez ten plik źródłowy. |
| **`$308F` – `$30B2`** | 36 B | `msg_buf` | RAM (Bufor .ds) | Bufory runtime (.ds): msg_buf. |
| **`$30B3` – `$3198`** | 230 B | `msg_line.asm` | Kod programu | Bajty wyemitowane przez ten plik źródłowy. |
| **`$3199` – `$31A2`** | 10 B | `iis.asm` | Kod programu | Bajty wyemitowane przez ten plik źródłowy. |
| **`$31A3` – `$31B0`** | 14 B | `INTERACTIVE_OBJ_COMPLETE` | RAM (Bufor .ds) | Bufory runtime (.ds): INTERACTIVE_OBJ_COMPLETE. |
| **`$31B1` – `$33C9`** | 537 B | `iis.asm` | Kod programu | Bajty wyemitowane przez ten plik źródłowy. |
| **`$33CA` – `$33CE`** | 5 B | `secret_object.asm` | Kod programu | Bajty wyemitowane przez ten plik źródłowy. |
| **`$33CF` – `$33D6`** | 8 B | `SECRET_COLLECTED_FLAGS` | RAM (Bufor .ds) | Bufory runtime (.ds): SECRET_COLLECTED_FLAGS. |
| **`$33D7` – `$3506`** | 304 B | `secret_object.asm` | Kod programu | Bajty wyemitowane przez ten plik źródłowy. |
| **`$3507` – `$3588`** | 130 B | `title_colors.asm` | Dane (Tabele) | Bajty wyemitowane przez ten plik źródłowy. |
| **`$3589` – `$368E`** | 262 B | `title.asm` | Kod programu | Bajty wyemitowane przez ten plik źródłowy. |
| **`$368F` – `$38A6`** | 536 B | `title_colors.asm` | Dane (Tabele) | Bajty wyemitowane przez ten plik źródłowy. |
| **`$38A7` – `$38AD`** | 7 B | `title.asm` | Kod programu | Bajty wyemitowane przez ten plik źródłowy. |
| **`$38AE` – `$38B0`** | 3 B | `game.asm` | Kod programu | Bajty wyemitowane przez ten plik źródłowy. |
| **`$38B1` – `$38B9`** | 9 B | `GAME_PALETTE` | RAM (Bufor .ds) | Bufory runtime (.ds): GAME_PALETTE. |
| **`$38BA` – `$3D5C`** | 1187 B | `game.asm` | Kod programu | Bajty wyemitowane przez ten plik źródłowy. |
| **`$3E80` – `$3E85`** | 6 B | `title_displaylist.asm` | Display Lists | Bajty wyemitowane przez ten plik źródłowy. |
| **`$3E86` – `$3EEA`** | 101 B | `REPT` | Display Lists | Bajty wyemitowane przez ten plik źródłowy. |
| **`$3EEB` – `$3EED`** | 3 B | `title_displaylist.asm` | Display Lists | Bajty wyemitowane przez ten plik źródłowy. |
| **`$3EEE` – `$3F46`** | 89 B | `REPT` | Display Lists | Bajty wyemitowane przez ten plik źródłowy. |
| **`$3F47` – `$3F74`** | 46 B | `title_displaylist.asm` | Display Lists | Bajty wyemitowane przez ten plik źródłowy. |
| **`$3F75` – `$3F7F`** | 11 B | `REPT` | Display Lists | Bajty wyemitowane przez ten plik źródłowy. |
| **`$3F80` – `$3F87`** | 8 B | `main.asm` | Kod programu | Bajty wyemitowane przez ten plik źródłowy. |
| **`$4000` – `$5E0F`** | 7696 B | `VRAM_ARENA` | VRAM / Bufor | Współdzielona arena wideo (title, game, gameover, travel). |
| **`$5E10` – `$5F4F`** | 320 B | `FOOTER_ADDR` | RAM (Bufor .ds) | Bufory runtime (.ds): FOOTER_ADDR. |
| **`$5F50` – `$5F73`** | 36 B | `SECRET_MSG_BUF` | RAM (Bufor) | Bufor roboczy na sklejony komunikat podniesienia sekretu. |
| **`$5F74` – `$5FEB`** | 120 B | `ICON_ADDR` | RAM (Bufor) | Bufor nagłówka z ikonami dla ekranów tekstowych. |
| **`$6000` – `$63FF`** | 1024 B | `font.asm` | Dane (Charset) | Bajty wyemitowane przez ten plik źródłowy. |
| **`$6400` – `$67FF`** | 1024 B | `game_font.asm` | Dane (Charset) | Bajty wyemitowane przez ten plik źródłowy. |
| **`$6800` – `$70DF`** | 2272 B | `objects.asm` | Dane (World) | Bajty wyemitowane przez ten plik źródłowy. |
| **`$70E0` – `$71C7`** | 232 B | `regions.asm` | Dane (World) | Bajty wyemitowane przez ten plik źródłowy. |
| **`$71C8` – `$850B`** | 4932 B | `screens.asm` | Dane (World) | Bajty wyemitowane przez ten plik źródłowy. |
| **`$850C` – `$85A3`** | 152 B | `exits.asm` | Dane (World) | Bajty wyemitowane przez ten plik źródłowy. |
| **`$85A4` – `$8B3C`** | 1433 B | `interactive_objects.asm` | Dane (World) | Bajty wyemitowane przez ten plik źródłowy. |
| **`$8B3D` – `$8C8D`** | 337 B | `secret_objects.asm` | Dane (World) | Bajty wyemitowane przez ten plik źródłowy. |
| **`$8C8E` – `$8D81`** | 244 B | `contents-gameover-fail_text.asm` | Dane (Teksty) | Bajty wyemitowane przez ten plik źródłowy. |
| **`$8D82` – `$8E76`** | 245 B | `contents-gameover-success_text.asm` | Dane (Teksty) | Bajty wyemitowane przez ten plik źródłowy. |
| **`$8E77` – `$8F42`** | 204 B | `contents-travel-JAR_WIECZNEJ_ZGAGI_text.asm` | Dane (Teksty) | Bajty wyemitowane przez ten plik źródłowy. |
| **`$8F43` – `$900B`** | 201 B | `contents-travel-LAS_PIJANEGO_ZAJACA_text.asm` | Dane (Teksty) | Bajty wyemitowane przez ten plik źródłowy. |
| **`$900C` – `$90F7`** | 236 B | `contents-travel-OLD_WYZIMA_text.asm` | Dane (Teksty) | Bajty wyemitowane przez ten plik źródłowy. |
| **`$90F8` – `$91D7`** | 224 B | `contents-travel-SAMOTNIA_MISTRZA_text.asm` | Dane (Teksty) | Bajty wyemitowane przez ten plik źródłowy. |
| **`$91D8` – `$92BD`** | 230 B | `contents-travel-WHITE_FIELD_text.asm` | Dane (Teksty) | Bajty wyemitowane przez ten plik źródłowy. |
| **`$9D20` – `$9D46`** | 39 B | `header-story_text.asm` | Dane (Teksty) | Bajty wyemitowane przez ten plik źródłowy. |
| **`$9D47` – `$9D59`** | 19 B | `header-gameover-fail_text.asm` | Dane (Teksty) | Bajty wyemitowane przez ten plik źródłowy. |
| **`$9D5A` – `$9E0F`** | 182 B | `header-gameover-success_text.asm` | Dane (Teksty) | Bajty wyemitowane przez ten plik źródłowy. |
| **`$9E10` – `$9E74`** | 101 B | `text_headers.asm` | Kod programu | Bajty wyemitowane przez ten plik źródłowy. |
| **`$9E75` – `$9F19`** | 165 B | `story.asm` | Kod programu | Bajty wyemitowane przez ten plik źródłowy. |
| **`$A000` – `$A7FF`** | 2048 B | `PMG` | Pamięć PMG | Player/Missile Graphics (PMBASE=$A0, rozdzielczość jednoliniowa). |
| **`$A800` – `$AB6F`** | 880 B | `player.asm` | Kod programu | Bajty wyemitowane przez ten plik źródłowy. |
| **`$AB70` – `$B082`** | 1299 B | `music_title.asm` | Dane (Muzyka) | Bajty wyemitowane przez ten plik źródłowy. |
| **`$B083` – `$B221`** | 415 B | `music_intro.asm` | Dane (Muzyka) | Bajty wyemitowane przez ten plik źródłowy. |
| **`$B222` – `$B407`** | 486 B | `music_gameover_failure.asm` | Dane (Muzyka) | Bajty wyemitowane przez ten plik źródłowy. |
| **`$B408` – `$B59D`** | 406 B | `music_gameover_success.asm` | Dane (Muzyka) | Bajty wyemitowane przez ten plik źródłowy. |
| **`$B59E` – `$B81A`** | 637 B | `music_travel.asm` | Dane (Muzyka) | Bajty wyemitowane przez ten plik źródłowy. |
| **`$B81B` – `$B8C6`** | 172 B | `audio.asm` | Kod programu | Bajty wyemitowane przez ten plik źródłowy. |
| **`$B8C7` – `$B9A7`** | 225 B | `gameover.asm` | Kod programu | Bajty wyemitowane przez ten plik źródłowy. |
| **`$B9A8` – `$BA59`** | 178 B | `travel_screen.asm` | Kod programu | Bajty wyemitowane przez ten plik źródłowy. |
| **`$BA5A` – `$BCE1`** | 648 B | `gerwalt-color.sprite.asm` | Dane (Sprites) | Bajty wyemitowane przez ten plik źródłowy. |
| **`$BCE2` – `$BCFD`** | 28 B | `bazyliszek.sprite.asm` | Dane (Sprites) | Bajty wyemitowane przez ten plik źródłowy. |
| **`$BCFE` – `$BD21`** | 36 B | `kikimora.sprite.asm` | Dane (Sprites) | Bajty wyemitowane przez ten plik źródłowy. |
| **`$BD22` – `$BD41`** | 32 B | `strzyga.sprite.asm` | Dane (Sprites) | Bajty wyemitowane przez ten plik źródłowy. |
| **`$BD42` – `$BD85`** | 68 B | `sukkub.sprite.asm` | Dane (Sprites) | Bajty wyemitowane przez ten plik źródłowy. |

---

## Analiza Wolnej Pamięci RAM

<!-- Sekcja generowana automatycznie przez scripts/check_memory.py z gen/game.lst, gen/game.lab i dziki_zgon.xex. Nie edytuj ręcznie. -->

Wolne obszary RAM w zakresie `$0600`–`$BFFF` po odjęciu segmentów XEX, buforów `.ds` i stałych obszarów runtime (arena VRAM, stopka, PMG):

1.  **`$1601` – `$1FFF` (2559 B)**: wolny RAM.
2.  **`$3D5D` – `$3E7F` (291 B)**: wolny RAM.
3.  **`$3F88` – `$3FFF` (120 B)**: wolny RAM.
4.  **`$5FEC` – `$5FFF` (20 B)**: mały bufor wyrównania.
5.  **`$92BE` – `$9D1F` (2658 B)**: wolny RAM.
6.  **`$9F1A` – `$9FFF` (230 B)**: wolny RAM.
7.  **`$BD86` – `$BFFF` (634 B)**: wolny RAM.

Łącznie czysty, bezpośrednio dostępny wolny RAM w tej chwili to **6 512 B**.

---

## Współdzielenie i Optymalizacja Pamięci

Projekt wysoce optymalizuje zużycie pamięci poprzez nakładanie na siebie buforów ekranów, które nie są wyświetlane jednocześnie:

*   **Współdzielona Arena VRAM (`$4000–$5E0F`)**:
    *   Rozległe bitmapy i bufory nie są już trzymane osobno - wszystkie sceny (Title, Game, GameOver) używają wspólnie pamięci na `$4000`.
    *   W stanie **Game**, ekran gry (rozgrywka) używa trybu **ANTIC 5** (górne 10 linii) oraz **ANTIC 2** (dolne 4 linie). Zajmuje to jedynie 560 B (400 B + 160 B), rezydując we wspólnej arenie na `$4000`. W połowie ekranu w oparciu o DLI gra dynamicznie podmienia również zestaw znaków (`CHBASE`).
    *   W stanie **GameOver** i **Title**, skompresowane w `ROM_DATA` grafiki `.zx0` są dekompresowane proceduralnie przez depacker na `$4000`, przywracając ekran w całości.
    *   Dzięki temu rozwiązaniu udało się odzyskać gigantyczny ciągły obszar od `$6800` do `$7FFF` na logikę gry.

*   **Współdzielona Stopka Tekstowa (`$5E10–$5F4F`)**:
    *   W stanie **Title** `copy_title_footer` przywraca tekst zachęty z ROM (`TitleFooterROM`).
    *   W stanie **Story** `copy_story_text` dekompresuje tekst fabularny (ZX0) w to samo miejsce.
    *   W stanie **GameOver** `copy_gameover_text` dekompresuje tekst "GAME OVER" (ZX0) w to samo miejsce.
    *   Każda scena samodzielnie przygotowuje swój tekst przed włączeniem DMA — brak konfliktów.

## Player/Missile Graphics (PMG) Alignment

Pamięć PMG została przeniesiona do obszaru pod ROM-em BASIC (**`PMBASE = $A0`**) aby wyeliminować 768-bajtową dziurę wyrównania w dolnym RAM-ie. W trybie rozdzielczości jednoliniowej (single-line resolution):
*   Adres bazowy: `PMBASE_ADDR = $A000`
*   Pociski (`MISSILES`) zajmują offset `$300` → adres `$A300`.
*   Gracze (`PLAYER0`–`PLAYER3`) zajmują kolejne offsety co 256 B → `$A400`, `$A500`, `$A600`, `$A700`.
*   Czcionki `game_font.asm` oraz `font.asm` zostały umieszczone w bezpiecznej dolnej połowie pamięci (`$6400` oraz `$6000`), a przełączanie ich odbywa się poprzez DLI w trakcie generowania obrazu. Dawna przestrzeń na font gry na `$A800` pod ROM-em przestała być aktywnie czytana przez ANTIC.
*   Dziura wyrównania `$A000–$A2FF` (768 B) znajduje się teraz pod ROM-em BASIC, gdzie i tak nie byłaby użyteczna dla ciągłego kodu/danych — nie marnuje cennego dolnego RAM-u.
