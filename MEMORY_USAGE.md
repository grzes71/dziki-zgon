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
| **`$0600` – `$1D35`** | 5942 B | `title.rle` | Dane (Grafika) | Bajty wyemitowane przez ten plik źródłowy. |
| **`$1D36` – `$1DCA`** | 149 B | `dziki-zgon.asm` | Dane (Sprites) | Bajty wyemitowane przez ten plik źródłowy. |
| **`$1DCB` – `$1E2C`** | 98 B | `moon.asm` | Dane (Sprites) | Bajty wyemitowane przez ten plik źródłowy. |
| **`$1E2D` – `$1E8A`** | 94 B | `title_text.asm` | Dane (Teksty) | Bajty wyemitowane przez ten plik źródłowy. |
| **`$1E8B` – `$1FB8`** | 302 B | `contents-story_text.asm` | Dane (Teksty) | Bajty wyemitowane przez ten plik źródłowy. |
| **`$2000` – `$202A`** | 43 B | `pmg.asm` | Kod programu | Bajty wyemitowane przez ten plik źródłowy. |
| **`$202B` – `$2071`** | 71 B | `rle.asm` | Kod programu | Bajty wyemitowane przez ten plik źródłowy. |
| **`$2072` – `$21D0`** | 351 B | `world_renderer.asm` | Kod programu | Bajty wyemitowane przez ten plik źródłowy. |
| **`$21D1` – `$2220`** | 80 B | `ACTOR_ACTIVE (+19)` | RAM (Bufor .ds) | Bufory runtime (.ds): ACTOR_ACTIVE, ACTOR_X, ACTOR_Y, ACTOR_Y_OLD, ACTOR_INTENT_X, ACTOR_INTENT_Y, ACTOR_DIR, ACTOR_ANIM_FRAME, ACTOR_ANIM_TIMER, ACTOR_ANIM_SPEED, ACTOR_PTRS_TABLE_LO, ACTOR_PTRS_TABLE_HI, ACTOR_ANIM_LIMITS_LO, ACTOR_ANIM_LIMITS_HI, ACTOR_HEIGHT, ACTOR_COLOR, ACTOR_STRATEGY, ACTOR_SPEED, ACTOR_PAUSE_TIMER, ACTOR_TYPE. |
| **`$2221` – `$2221`** | 1 B | `actor.asm` | Kod programu | Bajty wyemitowane przez ten plik źródłowy. |
| **`$2222` – `$225D`** | 60 B | `COLLISION_GRID` | RAM (Bufor .ds) | Bufory runtime (.ds): COLLISION_GRID. |
| **`$225E` – `$22F4`** | 151 B | `engine_frame.asm` | Kod programu | Bajty wyemitowane przez ten plik źródłowy. |
| **`$22F5` – `$2321`** | 45 B | `engine_scheduler.asm` | Kod programu | Bajty wyemitowane przez ten plik źródłowy. |
| **`$2322` – `$232E`** | 13 B | `input.asm` | Kod programu | Bajty wyemitowane przez ten plik źródłowy. |
| **`$232F` – `$244D`** | 287 B | `player.asm` | Kod programu | Bajty wyemitowane przez ten plik źródłowy. |
| **`$244E` – `$26FA`** | 685 B | `npc.asm` | Kod programu | Bajty wyemitowane przez ten plik źródłowy. |
| **`$26FB` – `$28AE`** | 436 B | `collision.asm` | Kod programu | Bajty wyemitowane przez ten plik źródłowy. |
| **`$28AF` – `$2942`** | 148 B | `inventory.asm` | Kod programu | Bajty wyemitowane przez ten plik źródłowy. |
| **`$2943` – `$2943`** | 1 B | `dialogue.asm` | Kod programu | Bajty wyemitowane przez ten plik źródłowy. |
| **`$2944` – `$2944`** | 1 B | `quest.asm` | Kod programu | Bajty wyemitowane przez ten plik źródłowy. |
| **`$2945` – `$2945`** | 1 B | `animation.asm` | Kod programu | Bajty wyemitowane przez ten plik źródłowy. |
| **`$2946` – `$29DC`** | 151 B | `world.asm` | Kod programu | Bajty wyemitowane przez ten plik źródłowy. |
| **`$29DD` – `$2A72`** | 150 B | `audio.asm` | Kod programu | Bajty wyemitowane przez ten plik źródłowy. |
| **`$2A73` – `$2C3C`** | 458 B | `render.asm` | Kod programu | Bajty wyemitowane przez ten plik źródłowy. |
| **`$2C3D` – `$2C8C`** | 80 B | `rotated_chars_global.asm` | Dane (Tabele) | Bajty wyemitowane przez ten plik źródłowy. |
| **`$2C8D` – `$2DB8`** | 300 B | `rotated_chars_proc.asm` | Kod programu | Bajty wyemitowane przez ten plik źródłowy. |
| **`$2DB9` – `$3076`** | 702 B | `animated_chars.asm` | Dane (Tabele) | Bajty wyemitowane przez ten plik źródłowy. |
| **`$3077` – `$307B`** | 5 B | `msg_line.asm` | Kod programu | Bajty wyemitowane przez ten plik źródłowy. |
| **`$307C` – `$309F`** | 36 B | `msg_buf` | RAM (Bufor .ds) | Bufory runtime (.ds): msg_buf. |
| **`$30A0` – `$3242`** | 419 B | `msg_line.asm` | Kod programu | Bajty wyemitowane przez ten plik źródłowy. |
| **`$3243` – `$324B`** | 9 B | `iis.asm` | Kod programu | Bajty wyemitowane przez ten plik źródłowy. |
| **`$324C` – `$3271`** | 38 B | `INTERACTIVE_OBJ_COMPLETE` | RAM (Bufor .ds) | Bufory runtime (.ds): INTERACTIVE_OBJ_COMPLETE. |
| **`$3272` – `$347E`** | 525 B | `iis.asm` | Kod programu | Bajty wyemitowane przez ten plik źródłowy. |
| **`$347F` – `$3482`** | 4 B | `secret_object.asm` | Kod programu | Bajty wyemitowane przez ten plik źródłowy. |
| **`$3483` – `$34A8`** | 38 B | `SECRET_COLLECTED_FLAGS` | RAM (Bufor .ds) | Bufory runtime (.ds): SECRET_COLLECTED_FLAGS. |
| **`$34A9` – `$35D3`** | 299 B | `secret_object.asm` | Kod programu | Bajty wyemitowane przez ten plik źródłowy. |
| **`$35D4` – `$3655`** | 130 B | `title_colors.asm` | Dane (Tabele) | Bajty wyemitowane przez ten plik źródłowy. |
| **`$3656` – `$375B`** | 262 B | `title.asm` | Kod programu | Bajty wyemitowane przez ten plik źródłowy. |
| **`$375C` – `$3973`** | 536 B | `title_colors.asm` | Dane (Tabele) | Bajty wyemitowane przez ten plik źródłowy. |
| **`$3974` – `$397A`** | 7 B | `title.asm` | Kod programu | Bajty wyemitowane przez ten plik źródłowy. |
| **`$397B` – `$397D`** | 3 B | `game.asm` | Kod programu | Bajty wyemitowane przez ten plik źródłowy. |
| **`$397E` – `$3986`** | 9 B | `GAME_PALETTE` | RAM (Bufor .ds) | Bufory runtime (.ds): GAME_PALETTE. |
| **`$3987` – `$3E29`** | 1187 B | `game.asm` | Kod programu | Bajty wyemitowane przez ten plik źródłowy. |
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
| **`$71C8` – `$890F`** | 5960 B | `screens.asm` | Dane (World) | Bajty wyemitowane przez ten plik źródłowy. |
| **`$8910` – `$89A7`** | 152 B | `exits.asm` | Dane (World) | Bajty wyemitowane przez ten plik źródłowy. |
| **`$89A8` – `$917E`** | 2007 B | `interactive_objects.asm` | Dane (World) | Bajty wyemitowane przez ten plik źródłowy. |
| **`$917F` – `$9388`** | 522 B | `secret_objects.asm` | Dane (World) | Bajty wyemitowane przez ten plik źródłowy. |
| **`$9389` – `$94AF`** | 295 B | `contents-gameover-fail_text.asm` | Dane (Teksty) | Bajty wyemitowane przez ten plik źródłowy. |
| **`$94B0` – `$95CE`** | 287 B | `contents-gameover-success_text.asm` | Dane (Teksty) | Bajty wyemitowane przez ten plik źródłowy. |
| **`$95CF` – `$96C8`** | 250 B | `contents-travel-JAR_WIECZNEJ_ZGAGI_text.asm` | Dane (Teksty) | Bajty wyemitowane przez ten plik źródłowy. |
| **`$96C9` – `$97C5`** | 253 B | `contents-travel-LAS_PIJANEGO_ZAJACA_text.asm` | Dane (Teksty) | Bajty wyemitowane przez ten plik źródłowy. |
| **`$97C6` – `$98EF`** | 298 B | `contents-travel-OLD_WYZIMA_text.asm` | Dane (Teksty) | Bajty wyemitowane przez ten plik źródłowy. |
| **`$98F0` – `$9A01`** | 274 B | `contents-travel-SAMOTNIA_MISTRZA_text.asm` | Dane (Teksty) | Bajty wyemitowane przez ten plik źródłowy. |
| **`$9A02` – `$9B2C`** | 299 B | `contents-travel-WHITE_FIELD_text.asm` | Dane (Teksty) | Bajty wyemitowane przez ten plik źródłowy. |
| **`$9D20` – `$9D45`** | 38 B | `header-story_text.asm` | Dane (Teksty) | Bajty wyemitowane przez ten plik źródłowy. |
| **`$9D46` – `$9D56`** | 17 B | `header-gameover-fail_text.asm` | Dane (Teksty) | Bajty wyemitowane przez ten plik źródłowy. |
| **`$9D57` – `$9E0B`** | 181 B | `header-gameover-success_text.asm` | Dane (Teksty) | Bajty wyemitowane przez ten plik źródłowy. |
| **`$9E0C` – `$9E70`** | 101 B | `text_headers.asm` | Kod programu | Bajty wyemitowane przez ten plik źródłowy. |
| **`$9E71` – `$9F15`** | 165 B | `story.asm` | Kod programu | Bajty wyemitowane przez ten plik źródłowy. |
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

1.  **`$1FB9` – `$1FFF` (71 B)**: wolny RAM.
2.  **`$3E2A` – `$3E7F` (86 B)**: wolny RAM.
3.  **`$3F88` – `$3FFF` (120 B)**: wolny RAM.
4.  **`$5FEC` – `$5FFF` (20 B)**: mały bufor wyrównania.
5.  **`$9B2D` – `$9D1F` (499 B)**: wolny RAM.
6.  **`$9F16` – `$9FFF` (234 B)**: wolny RAM.
7.  **`$BD86` – `$BFFF` (634 B)**: wolny RAM.

Łącznie czysty, bezpośrednio dostępny wolny RAM w tej chwili to **1 664 B**.

---

## Współdzielenie i Optymalizacja Pamięci

Projekt wysoce optymalizuje zużycie pamięci poprzez nakładanie na siebie buforów ekranów, które nie są wyświetlane jednocześnie:

*   **Współdzielona Arena VRAM (`$4000–$5E0F`)**:
    *   Rozległe bitmapy i bufory nie są już trzymane osobno - wszystkie sceny (Title, Game, GameOver) używają wspólnie pamięci na `$4000`.
    *   W stanie **Game**, ekran gry (rozgrywka) używa trybu **ANTIC 5** (górne 10 linii) oraz **ANTIC 2** (dolne 4 linie). Zajmuje to jedynie 560 B (400 B + 160 B), rezydując we wspólnej arenie na `$4000`. W połowie ekranu w oparciu o DLI gra dynamicznie podmienia również zestaw znaków (`CHBASE`).
    *   W stanie **GameOver** i **Title**, skompresowane w `ROM_DATA` grafiki `.rle` są dekompresowane proceduralnie przez depacker na `$4000`, przywracając ekran w całości.
    *   Dzięki temu rozwiązaniu udało się odzyskać gigantyczny ciągły obszar od `$6800` do `$7FFF` na logikę gry.

*   **Współdzielona Stopka Tekstowa (`$5E10–$5F4F`)**:
    *   W stanie **Title** `copy_title_footer` przywraca tekst zachęty z ROM (`TitleFooterROM`).
    *   W stanie **Story** `copy_story_text` dekompresuje tekst fabularny (RLE) w to samo miejsce.
    *   W stanie **GameOver** `copy_gameover_text` dekompresuje tekst "GAME OVER" (RLE) w to samo miejsce.
    *   Każda scena samodzielnie przygotowuje swój tekst przed włączeniem DMA — brak konfliktów.

## Player/Missile Graphics (PMG) Alignment

Pamięć PMG została przeniesiona do obszaru pod ROM-em BASIC (**`PMBASE = $A0`**) aby wyeliminować 768-bajtową dziurę wyrównania w dolnym RAM-ie. W trybie rozdzielczości jednoliniowej (single-line resolution):
*   Adres bazowy: `PMBASE_ADDR = $A000`
*   Pociski (`MISSILES`) zajmują offset `$300` → adres `$A300`.
*   Gracze (`PLAYER0`–`PLAYER3`) zajmują kolejne offsety co 256 B → `$A400`, `$A500`, `$A600`, `$A700`.
*   Czcionki `game_font.asm` oraz `font.asm` zostały umieszczone w bezpiecznej dolnej połowie pamięci (`$6400` oraz `$6000`), a przełączanie ich odbywa się poprzez DLI w trakcie generowania obrazu. Dawna przestrzeń na font gry na `$A800` pod ROM-em przestała być aktywnie czytana przez ANTIC.
*   Dziura wyrównania `$A000–$A2FF` (768 B) znajduje się teraz pod ROM-em BASIC, gdzie i tak nie byłaby użyteczna dla ciągłego kodu/danych — nie marnuje cennego dolnego RAM-u.
