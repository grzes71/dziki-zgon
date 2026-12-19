# AI Context — Dziki Zgon

## Projekt

Gra przygodowo-zręcznościowa na Atari 800 XL / 65 XE (64 KB RAM), humorystyczna parodia Wiedźmina. Widok z góry, ekrany przełączane krawędziowo, sterowanie joystick + FIRE.

## Architektura kodu

Projekt używa modułowej architektury z `icl` (MADS include library). Jeden plik `main.asm` jest punktem startowym — zawiera maszynę stanów przełączającą ekrany.

```
main.asm                     # Punkt startowy, maszyna stanów (title→story→game→gameover→title)
├── hardware.asm             # Definicje rejestrów GTIA/ANTIC/POKEY/OS + stałe projektu
├── zeropage.asm             # Zmienne page zero ($80 SRC_TMP, $9B GAME_STATE, mailboxy SFX)
├── lib/
│   ├── pmg.asm              # Procedury PMG: pmg_clear_all, pmg_clear_range
│   ├── zx0.asm              # Dekompresor ZX0 v2 (ZX0_Depack)
│   └── world_renderer.asm   # Procedury renderowania map świata z World Buildera (build_screen)
├── engine/                  # Modularny potok gry (50 FPS fixed update)
│   ├── engine_scheduler.asm # Główny scheduler klatki (Input→Player→NPC→Collision→IIS→Secret→Inventory...)
│   ├── engine_frame.asm     # Handler VBLANK NMI (audio, timer, charset anim, msg_line, shadow copy)
│   ├── iis.asm              # Interactive Inspection System (badanie obiektów na mapie)
│   ├── secret_object.asm    # Wytropienie i podnoszenie sekretnych przedmiotów
│   ├── travel_screen.asm    # Logika ekranu podróży między regionami (portale)
│   └── msg_line.asm         # Dynamiczny system komunikatów w dolnej linii statusu
├── scenes/
│   ├── title/title.asm      # Ekran tytułowy: title_init + title_run + DLI
│   ├── story/story.asm      # Ekran fabularny
│   ├── game/game.asm        # Właściwa rozgrywka
│   └── gameover/gameover.asm# Ekran końca gry (sukces / porażka)
├── world_builder/           # Pythonowy kompilator YAML → 6502 SoA ASM
├── world_studio/            # Edytor wizualny map i regionów (PySide6)
├── object_studio/           # Edytor kafelków i właściwości obiektów (PySide6)
└── tests/                   # Zestaw 108 testów jednostkowych/integracyjnych (pytest + py65)
```

**Konwencja**: każda scena eksportuje `_init` (konfiguracja jednorazowa) i `_run` (obsługa klatki). `_run` ustawia `GAME_STATE` by przejść do następnego stanu.

**Maszyna stanów**: `GAME_STATE` ($9B) — 0=title, 1=story, 2=game, 3=gameover. Gameover wraca do title.

## Pliki kluczowe

| Plik | Rola |
|---|---|
| `main.asm` | Punkt startowy + maszyna stanów, kompilowany do `dziki_zgon.xex` |
| `hardware.asm` | Wspólne definicje rejestrów GTIA/ANTIC/POKEY i stałe |
| `zeropage.asm` | Alokacja zmiennych pamięci Zero Page (`$80–$A9`) |
| `engine/engine_scheduler.asm` | Główny potok klatki gry (14 kroków wykonawczych) |
| `scenes/title/title.asm` | Logika ekranu tytułowego (init, run, DLI, tabele kolorów) |
| `scenes/*/` | Kolejne sceny — każda z własnym `_init` i `_run` |
| `lib/pmg.asm` | Współdzielone procedury PMG |
| `lib/world_renderer.asm` | Renderowanie świata wygenerowanego w World Builder do VRAM |
| `world_builder/` | Kompilator świata gry (YAML → optymalne struktury ASM SoA) |
| `world_studio/` | Edytor map/ekranów GUI w PySide6 (pisze bezpośrednio do YAML SSOT) |
| `object_studio/` | Edytor obiektów/kafelków GUI w PySide6 |
| `tests/` | Testy jednostkowe/integracyjne MPU 6502 (`pytest` + `py65`) |
| `scripts/img2asm.py` | Konwerter PNG → .bin + .asm + _colors.asm + _displaylist.asm (+ `.zx0` przy `-c zx0`, `.rle` przy `-c rle`) |
| `scripts/check_memory.py` | Automatyczny walidator mapy pamięci zintegrowany z Makefile |
| `fonts/` | Surowe pliki czcionek `.fnt` (`gen/font.asm` $6000, `gen/game_font.asm` $6400) |
| `MEMORY_USAGE.md` | Szczegółowa mapa pamięci i alokacji wolnego RAM-u (Single Source of Truth) |
| `ARCHITECTURE.md` | Dokumentacja wysokopoziomowa silnika i potoku wykonawczego |
| `docs/KONSPEKT.md` | Dokument projektowy — fabuła, regiony, mechaniki |

## Build

```bash
make          # wszystko: sprite'y → tło → yaml → TESTY → XEX → check_memory
make sprites  # tylko moon + dziki-zgon
make bg       # tylko tło
make test     # uruchamia zestaw testów jednostkowych i integracyjnych z pytest
make clean    # usuwa wygenerowane
```

Wymagania: Python 3.10+, Pillow 12.x, MADS 2.1.x, GNU Make, Pydantic v2, PyYAML, PySide6, pytest, py65.
Instalacja zależności: `pip install -r requirements.txt`

## Narzędzia GUI (Object Studio & World Studio)

Do wizualnego projektowania danych (YAML) bez dotykania kodu używane są dwie natywne aplikacje napisane w PySide6:
1. **Object Studio** (`object_studio/`): Graficzny kreator `world/objects.yaml`. Renderuje kafelki na podstawie załadowanej czcionki (`.fnt`) oraz definicji kolorów (ANTIC 4/5), pozwalając na edycję rozmiarów, flag (blocking/interactive) i z mapowania na znaki Atari.
2. **World Studio** (`world_studio/`): Kompleksowy edytor map i ekranów regionów. Zapewnia skalowalny makro-widok całego regionu (renderowany dynamicznie z powiązań między ekranami) oraz mikro-edytor (`Screen Canvas` - 40x12 znaków) pozwalający na łatwe rozmieszczanie wygenerowanych obiektów, wsparcie poleceń powtarzania (`repeat-x/y` docinane do granic ekranu) oraz ustawianie pozycji startowej Gracza. Zapisuje wprost do plików `.yaml` zgodnie z zasadą SSOT.

## Narzędzie World Builder

Projekt używa dedykowanego kompilatora w Pythonie (`world_builder/`) do konwersji definicji świata gry w formacie YAML na zoptymalizowany kod asemblera dla układu 6502. 
- Uruchamianie: `python -m world_builder <input_dir> <output_dir>` (np. `python -m world_builder world gen/world`)
- **Struktura YAML (SSOT)**: 
  - `world.yaml` (ustawienia początkowe gracza)
  - `objects.yaml` (lista obiektów: `code`, `size`, `flags`)
  - Katalogi regionów (np. `WHITE_FIELD/`), a w nich `region.yaml` oraz definicje poszczególnych ekranów w podkatalogu `screens/*.yaml`.
- **Zoptymalizowany kod ASM**: Kompilator przetwarza obiekty na format "Structure of Arrays" (SoA) gotowy do bezpośredniego indeksowania `LDA OBJ_SIZE,x` po kodzie obiektu. Rozmiary (`width`/`height`) pakowane są do 4 bitów poprzez odjęcie `1` (zakres wymiarów 1-16).
- **Zarządzanie Pamięcią**: Automatycznie generuje tablice wskaźników 16-bit (LO/HI) do poszczególnych ekranów i regionów oraz przydziela im globalne identyfikatory `ScreenId` / `RegionId`.
- **Rygorystyczna Walidacja**: Wykrywa niedostępne ekrany, nakładanie się obiektów, wyjścia obiektów poza sprzętowy ekran (bazując na "śladzie" `X+W` i `Y+H`) oraz błędy nawigacyjne.

## Testowanie i Debugowanie

W projekcie zawarte są narzędzia wspomagające testowanie i diagnozowanie problemów z pamięcią gry:

1. **Automatyczne Testy (Pytest + Py65)**
   - Wbudowane zautomatyzowane ramy testów dla kodu 6502 (`make test`, będące też częścią `make all`).
   - Pozwalają na testowanie modułów asemblera (np. `build_screen`) symulując mikroprocesor za pomocą `py65.devices.mpu6502.MPU()`.
   - **Testy jednostkowe**: Inicjują czystą pamięć, wstrzykują atrapy rejestrów, uruchamiają MPU i badają zrzutowany VRAM.
   - **Testy integracyjne**: Potrafią parsować autentyczne pliki `.yaml` z mapą, wyliczać poprawną macierz oczekiwanych płytek ekranowych i porównywać je w 100% z wykonanym skompilowanym blokiem gry po przejściu procedur asemblerowych. Zapobiega to np. ukrytym błędom przekroczenia limitu rozmiaru tablic przez instrukcje procesora (wykryto np. wrap 8-bitowy).

2. **`atari-smoke-test`**
   - Własna aplikacja CLI (Python) służąca do automatycznego weryfikowania poprawności uruchamiania obrazów XEX w emulatorze Altirra.
   - Jeśli po uruchomieniu gry emulator "wisi" albo wyłącza się przedwcześnie, `atari-smoke-test` to wykryje i rzuci odpowiedni błąd (np. kod wyjścia 5 - `EmulatorCrashedError`).
   - Uruchamianie (w środowisku `.venv`): `python -m atari_smoke_test.main --xex dziki_zgon.xex --timeout 5`

3. **`dump.py` (Zrzucanie segmentów pamięci XEX)**
   - W przypadku pojawienia się błędu "PROGRAM ERROR" lub zawieszenia programu zaraz po starcie, użyj skryptu `dump.py` do sprawdzenia wewnętrznej struktury wybudowanego pliku XEX.
   - Uruchamianie: `python dump.py`
   - Pokazuje on przedziały adresów każdego z zapisanych bloków, dzięki czemu łatwo wykryjesz czy MADS połączył ("zmergował") bloki leżące blisko siebie w jeden wielki segment i czy przez to np. blok inicjalizacyjny (jak `org $AC00`) nie został przykryty zerami ładującymi się z bloku nadrzędnego (jak `org $AA82` w `rmtplayr`).

4. **`check_memory.py` (Automatyczna walidacja mapy pamięci)**
   - Skrypt zintegrowany bezpośrednio z Makefile. Podczas kompilacji (`make all`) automatycznie weryfikuje zajętość RAM-u.
   - Analizuje zrzuconą przez kompilator tablicę symboli `game.lab` i samodzielnie aktualizuje tabele adresów i pojemności bloków w `MEMORY_USAGE.md`.
   - Zwalnia nas to z ręcznego aktualizowania dokumentacji pamięci — plik MD zawsze w 100% odpowiada temu, co siedzi w pliku XEX.

## Tryb graficzny

- **ANTIC E** (Graphics 7), 160×192 px, 4 kolory (2 bpp), 40 B/linia — ekran tytułowy
- **ANTIC D** (Graphics 7 narrow), 128×96 px, 4 kolory (2 bpp) — ekran game over
- **ANTIC 2** (Graphics 0), 40×24 znaków, 1 kolor (biały na czarnym, COLPF1=$0E) — ekran opisu (story) i współdzielony bufor tekstu pod $5E10
- **Gra właściwa** używa dwóch trybów łączonych w jednym ekranie (Display List):
  - **ANTIC 5** (górne 10 linii), 40×10 znaków podwójnej wysokości, kolorowa plansza gry (używa czcionki kafelków pod $6400, `CHBASE=$64`)
  - **ANTIC 2** (dolne linie), 40 znaków/linia, panel statusowy (używa systemowej czcionki pod $6000, `CHBASE=$60` przełączanego w DLI):
  - **Info Line** (górna linia statusowa): 
    - Pozycje 0–1: zarezerwowane znaki ramki
    - Pozycje 2–21: nazwa regionu (max 20 znaków)
    - Pozycje 22–31: Inventory `[........]` (10 znaków: `[` kod 59, 8 slotów po kodzie 14, `]` kod 61)
    - Pozycja 32: spacja (1 znak odstępu)
    - Pozycje 33–37: timer gry MM:SS
    - Pozycje 38–39: zarezerwowane znaki ramki
  - **Message Line** (dolna linia statusowa): 
    - Pozycje 0–1: zarezerwowane znaki (kody 4 i 8)
    - Pozycje 2–37: treść komunikatów i interakcji (max 36 znaków)
    - Pozycje 38–39: zarezerwowane znaki (kody 9 i 7)
- Kolory: indeks 0→COLBK, 1→COLPF0, 2→COLPF1, 3→COLPF2
- Generator `_colors.asm` zapisuje **bezpośrednio do GTIA** ($D016-$D01A) i dostarcza stałe `.equ` (`TITLE_COLBK`, `TITLE_COLPF0`-2) do użycia w DLI

## Mapa pamięci

Szczegółowa mapa pamięci, wolnych bloków oraz objaśnienia znajdują się w dedykowanym dokumencie [MEMORY_USAGE.md](MEMORY_USAGE.md). Skrócony podział pamięci:

| Adres | Zawartość |
|---|---|
| $0080-$00A9 | Page zero: `SRC_TMP`, `SRC_PTR`, `DST_PTR`, wskaźniki świata, `FrameCounter`, `InputState_*`, actor PMG, `GAME_STATE` ($9B), przejścia ekranów, mailboxy SFX |
| $00CB-$00DD | Rejestry robocze odtwarzacza muzyki RMT (zmienne mono playera) |
| $0700-$1F2C | Dane (ROM): skompresowany obrazek tytułowy (`title.rle`) + logo "Dziki Zgon" + księżyc (sprites RLE) |
| $2000-$3BF7 | Kod programu: `main.asm`, `lib/` (pmg, world_renderer; depacker `zx0.asm` leży w niskim RAM-ie za danymi tytułu), `engine/`, `scenes/` |
| $3E80-$3FE7 | Display Lists (Title/Story/Game/GameOver/Travel) |
| $4000-$5E0F | **VRAM_ARENA** (współdzielony bufor ekranu scen: title, game, gameover) |
| $5E10-$5F4F | **FOOTER_ADDR** (współdzielony bufor tekstu: stopka tytułu / Story / GameOver) |
| $6000-$63FF | Czcionka systemowa (interfejs) gry (`gen/font.asm`, `CHBASE=$60`) |
| $6400-$67FF | Czcionka mapy gry (`gen/game_font.asm`, `CHBASE=$64`) |
| $6800-$8CDD | Dane świata Gry z World Buildera (obiekty, ekrany, wyjścia, interakcje, sekrety) |
| $8CDE-$8D2B | Skompresowane zasoby tekstowe `all_texts.asm` |
| $8D2C-$8DC6 | Sterownik audio dla scen (`title_audio.asm`) |
| $9000-$93FF | Czcionka Game Over / Travel (`GO_CHARSET`, `CHBASE=$90`) |
| $9400-$9B37 | Dane ekranów Game Over (Porażka i Sukces) |
| $9B40-$9ED7 | Dane ekranu Podróży (`TravelScreen_Data`) |
| $A000-$A7FF | PMG memory (`PMBASE_ADDR=$A000`, single-line) |
| $A9E0-$B610 | Odtwarzacz RMT: zmienne ($A9E0), kod player'a ($AD00), moduł muzyczny ($B300) |
| $B611-$B79F | Sprite'y postaci (Gerwalt + przeciwnicy) |
| $B7A0-$BBAB | Procedury ekranu podróży i sceny Game Over |

> PORTB=$FF (OS ROM on, BASIC off). Program startuje jawnie przez `jmp start` na $2000.

## Display List — generator i ograniczenia ANTIC

ANTIC ma 12-bitowy licznik adresu podczas pobierania linii → nie może przekroczyć granicy 4KB ($x000→$y000). `img2asm.py` rozwiązuje to przez:

1. `pack_pixels()` — dodaje padding ($00) przy granicach 4KB, wyrównując kolejną linię do $x000
2. `_compute_dl_segments()` — dzieli DL na 2 segmenty, każdy LMS na adresie $x000
3. `generate_asm_displaylist()` — generuje DL z `dta $4E/$4F, a(Label+offset)`

Parametr `--screen-base` (domyślnie 0x4000) — kluczowy dla poprawnego liczenia adresów bezwzględnych.

## PMG (Player/Missile Graphics)

- **Single-line resolution** (`DMA_PMG_ON=$3E`), `PMBASE_ADDR=$A000`
- Układ PMG: `MISSILES=$A300`, `PLAYER0=$A400`, `PLAYER1=$A500`, `PLAYER2=$A600`, `PLAYER3=$A700`
- Wszystkie rejestry zapisywane bezpośrednio do sprzętu (shadow nieużywane)
- 4 graczy (P0-P3) + missiles (M0-M3), PRIOR zależny od sceny
- Tytuł: x1 (`SIZEP0-3=$00`), `PRIOR=$11` (5th player), `COLPF3` dla missile
- Story/GameOver: PMG wyłączane (`GRACTL=0`, czyszczenie PMG)
- Dane sprite'ów transponowane z formatu wierszowego `[P0,P1,P2,P3,M]xN` do per-player

## DLI — sekcje

Projekt używa DLI w co najmniej dwóch scenach:

1. **Title**: DLI_Handler steruje kolorami, PRIOR i tęczą PMG (logo + księżyc/gwiazdy).
2. **GameOver**: DLI_Gameover przełącza paletę pomiędzy obrazkiem i migotaniem tekstu (efekt pulse/rainbow).
3. **Game**: Używa łańcucha przerwań DLI w `DLIST_GAME` (przełączają wektor `VDSLST` w trakcie skanowania klatki):
   - `game_dli`: uruchamia się przy pustej linii przed Info Line ($90), ładuje paletę statusu oraz `CHBASE=$60`. Na koniec przepina `VDSLST` na `game_dli_msg`.
   - `game_dli_msg`: uruchamia się przy Message Line ($82), na razie pełni funkcję placeholderu i przywraca `VDSLST` na `game_dli` dla kolejnej klatki.

System palet etapów oparty jest na szybkim indeksowaniu tablic konfiguracyjnych w trakcie startu sceny (`update_stage_colors`).

## Dopasowanie kolorów (CIELAB/CIE2000)

`rgb_to_atari()` używa rzeczywistej palety Atari PAL (256×RGB z `rgb2a8.cpp`), konwertuje do CIELAB i porównuje uproszczoną formułą CIE2000 (K1=0.045, K2=0.015). Znacznie lepsze perceptualnie niż odległość Euklidesowa w RGB.

## Znane pułapki

1. **Init scen i NMI**: `system_init` zeruje `DMACTL/NMIEN/GRACTL` przed wejściem do sceny. Każda scena musi jawnie przywrócić potrzebne ustawienia.
2. **Kolory bezpośrednio do GTIA**: `img2asm.py` generuje `sta $D016-$D01A` (nie shadow OS). Plik `_colors.asm` jest includowany globalnie (stałe `.equ`) i lokalnie w `_init` (kod `lda`/`sta`).
3. **DLI timing**: DMA kradnie cykle, więc punkty DLI muszą być testowane na docelowym emulatorze/sprzęcie.
4. **VRAM_ARENA ownership**: Title/Game/GameOver współdzielą ten sam bufor `$4000-$5E0F`; każda scena musi kompletnie odtworzyć własny ekran w `_init`.
5. **Wspólny bufor tekstu**: Story/GameOver/stopka Title współdzielą `$5E10-$5F4F`; przejścia scen nie mogą zakładać trwałości poprzedniej treści.
6. **MADS `OPT h+`**: MADS 2.1.6 wymaga wielkich liter dyrektyw i ostrożności przy wielu segmentach `org`.
7. **Przerwanie VBLANK (Omijanie OS)**: Standardowe OS VBLANK (skok przez wektor `SYSVBV`) automatycznie przepisuje wszystkie rejestry-cienie do układów wejścia-wyjścia, często psując własne optymalizacje silnika np. modyfikacje wyświetlania w DLI lub ręczne zarządzanie kolorami w `STATE_GAME`. Odpowiedzią jest napisanie własnego Frame Handlera (`Engine_FrameHandler`), który ręcznie przepisuje wymagane cienie (np. `SDLSTL` czy `CHBAS`) i kończy działanie skokiem do drugiej fazy VBLANK przez `jmp (VVBLKI)`. Zabezpiecza to własne renderowanie, a jednocześnie zachowuje obsługę klawiatury sprzętowej OS-u.
8. **Modyfikacja rozmiarów planszy gry (World Builder)**: Zmiana limitów na planszy (np. z 10 wierszy na 12) to rozproszona zmiana architektoniczna, która zawsze wymaga aktualizacji w trzech miejscach: w Pythonowych walidatorach map (`validator.py` oraz `model.py` - Pydantic), w tabelach wektorów matematycznych (`row_offsets_lo/hi` w `world_renderer.asm`), Display Liście i rozkładzie pamięci (`game.asm`), oraz w twardych limitach kolizji i obcinania obszaru osi Y w silniku fizyki (`engine/collision.asm`).

## Szczegóły techniczne

### Tryb graficzny

| Parametr | Tytuł | Story | Gra właściwa | Game Over |
|---|---|---|---|---|
| Tryb ANTIC | **E** (Graphics 7) | **2** (Graphics 0) | **5** (10 linii) + **2** (HUD) | **D** (Graphics 7 narrow) + **2** (tekst) |
| Rozdzielczość | 160 × 192 px | 40 × 24 znaków (8×8 px) | 40 × 12 znaków (4×16 px) | 128 × 96 px + 40 znaków tekstu |
| Kolory | 4 (2 bpp) | 1 + COLBK (biały na czarnym) | 4 + COLBK | 4 (2 bpp) + DLI tęcza |
| Pamięć ekranu | $4000–$5E0F (7696 B) | $5E10–$5F4F (320 B, RLE) | $4000–$422F (560 B, wspólna arena VRAM) | $4000–$4ADF (2784 B, wspólna arena VRAM) + $5E10 tekst |
| Charset | $6000–$63FF (font.asm) | $6000–$63FF (font.asm) | $6400–$67FF (game_font.asm) + $6000 (interfejs) | $9000–$93FF (GO_CHARSET) |
| Display List | $3E80 | $3E80 | $3E80 | $3E80 |
| Kod programu | $2000 | $2000 | $2000 | $2000 |
| PORTB | $FF — BASIC off, OS on | ← | ← | ← |
| Czcionka | CHBASE=$60 | CHBASE=$60 | CHBASE=$64 (gra) / CHBASE=$60 (DLI HUD) | CHBASE=$90 |


> PORTB=$FF (OS ROM on, BASIC off). Program startuje jawnie przez `jmp start` na $2000.

## Display List — generator i ograniczenia ANTIC

ANTIC ma 12-bitowy licznik adresu podczas pobierania linii → nie może przekroczyć granicy 4KB ($x000→$y000). `img2asm.py` rozwiązuje to przez:

1. `pack_pixels()` — dodaje padding ($00) przy granicach 4KB, wyrównując kolejną linię do $x000
2. `_compute_dl_segments()` — dzieli DL na 2 segmenty, każdy LMS na adresie $x000
3. `generate_asm_displaylist()` — generuje DL z `dta $4E/$4F, a(Label+offset)`

Parametr `--screen-base` (domyślnie 0x4000) — kluczowy dla poprawnego liczenia adresów bezwzględnych.

## PMG (Player/Missile Graphics)

- **Single-line resolution** (`DMA_PMG_ON=$3E`), `PMBASE_ADDR=$A000`
- Układ PMG: `MISSILES=$A300`, `PLAYER0=$A400`, `PLAYER1=$A500`, `PLAYER2=$A600`, `PLAYER3=$A700`
- Wszystkie rejestry zapisywane bezpośrednio do sprzętu (shadow nieużywane)
- 4 graczy (P0-P3) + missiles (M0-M3), PRIOR zależny od sceny
- Tytuł: x1 (`SIZEP0-3=$00`), `PRIOR=$11` (5th player), `COLPF3` dla missile
- Story/GameOver: PMG wyłączane (`GRACTL=0`, czyszczenie PMG)
- Dane sprite'ów transponowane z formatu wierszowego `[P0,P1,P2,P3,M]xN` do per-player

## DLI — sekcje

Projekt używa DLI w co najmniej dwóch scenach:

1. **Title**: DLI_Handler steruje kolorami, PRIOR i tęczą PMG (logo + księżyc/gwiazdy).
2. **GameOver**: DLI_Gameover przełącza paletę pomiędzy obrazkiem i migotaniem tekstu (efekt pulse/rainbow).
3. **Game**: Używa łańcucha przerwań DLI w `DLIST_GAME` (przełączają wektor `VDSLST` w trakcie skanowania klatki):
   - `game_dli`: uruchamia się przy pustej linii przed Info Line ($90), ładuje paletę statusu oraz `CHBASE=$60`. Na koniec przepina `VDSLST` na `game_dli_msg`.
   - `game_dli_msg`: uruchamia się przy Message Line ($82), na razie pełni funkcję placeholderu i przywraca `VDSLST` na `game_dli` dla kolejnej klatki.

System palet etapów oparty jest na szybkim indeksowaniu tablic konfiguracyjnych w trakcie startu sceny (`update_stage_colors`).

## Dopasowanie kolorów (CIELAB/CIE2000)

`rgb_to_atari()` używa rzeczywistej palety Atari PAL (256×RGB z `rgb2a8.cpp`), konwertuje do CIELAB i porównuje uproszczoną formułą CIE2000 (K1=0.045, K2=0.015). Znacznie lepsze perceptualnie niż odległość Euklidesowa w RGB.

## Znane pułapki

1. **Init scen i NMI**: `system_init` zeruje `DMACTL/NMIEN/GRACTL` przed wejściem do sceny. Każda scena musi jawnie przywrócić potrzebne ustawienia.
2. **Kolory bezpośrednio do GTIA**: `img2asm.py` generuje `sta $D016-$D01A` (nie shadow OS). Plik `_colors.asm` jest includowany globalnie (stałe `.equ`) i lokalnie w `_init` (kod `lda`/`sta`).
3. **DLI timing**: DMA kradnie cykle, więc punkty DLI muszą być testowane na docelowym emulatorze/sprzęcie.
4. **VRAM_ARENA ownership**: Title/Game/GameOver współdzielą ten sam bufor `$4000-$5E0F`; każda scena musi kompletnie odtworzyć własny ekran w `_init`.
5. **Wspólny bufor tekstu**: Story/GameOver/stopka Title współdzielą `$5E10-$5F4F`; przejścia scen nie mogą zakładać trwałości poprzedniej treści.
6. **MADS `OPT h+`**: MADS 2.1.6 wymaga wielkich liter dyrektyw i ostrożności przy wielu segmentach `org`.
7. **Przerwanie VBLANK (Omijanie OS)**: Standardowe OS VBLANK (skok przez wektor `SYSVBV`) automatycznie przepisuje wszystkie rejestry-cienie do układów wejścia-wyjścia, często psując własne optymalizacje silnika np. modyfikacje wyświetlania w DLI lub ręczne zarządzanie kolorami w `STATE_GAME`. Odpowiedzią jest napisanie własnego Frame Handlera (`Engine_FrameHandler`), który ręcznie przepisuje wymagane cienie (np. `SDLSTL` czy `CHBAS`) i kończy działanie skokiem do drugiej fazy VBLANK przez `jmp (VVBLKI)`. Zabezpiecza to własne renderowanie, a jednocześnie zachowuje obsługę klawiatury sprzętowej OS-u.
8. **Modyfikacja rozmiarów planszy gry (World Builder)**: Zmiana limitów na planszy (np. z 10 wierszy na 12) to rozproszona zmiana architektoniczna, która zawsze wymaga aktualizacji w trzech miejscach: w Pythonowych walidatorach map (`validator.py` oraz `model.py` - Pydantic), w tabelach wektorów matematycznych (`row_offsets_lo/hi` w `world_renderer.asm`), Display Liście i rozkładzie pamięci (`game.asm`), oraz w twardych limitach kolizji i obcinania obszaru osi Y w silniku fizyki (`engine/collision.asm`).

## Szczegóły techniczne

### Tryb graficzny

| Parametr | Tytuł | Story | Gra właściwa | Game Over |
|---|---|---|---|---|
| Tryb ANTIC | **E** (Graphics 7) | **2** (Graphics 0) | **4** (Graphics 12) | **D** (Graphics 7 narrow) + **3** (tekst) |
| Rozdzielczość | 160 × 192 px | 40 × 24 znaków (8×8 px) | 40 × 24 znaków (4×8 px) | 128 × 96 px + 32 znaki tekstu |
| Kolory | 4 (2 bpp) | 1 + COLBK (biały na czarnym) | 4 + COLBK | 4 (2 bpp) + DLI tęcza |
| Pamięć ekranu | $4000–$5E0F (7696 B) | $5E10–$5F4F (320 B, RLE) | $4000–$43BF (960 B, wspólna arena VRAM) | $4000–$4ADF (2784 B, wspólna arena VRAM) + $5E10 tekst |
| Charset | $6000–$63FF (font.asm) | $6000–$63FF (font.asm) | $A800–$ABFF (kafelki terenu) | $6000–$63FF (font.asm) |
| Display List | $3E80 | $3E80 | $3E80 | $3E80 |
| Kod programu | $2000 | $2000 | $2000 | $2000 |
| PORTB | $FF — BASIC off, OS on | ← | ← | ← |
| Czcionka | CHBASE=$60 | CHBASE=$60 | CHBASE=$A8 | CHBASE=$60 |

### Rejestry kolorów

**ANTIC E** mapuje 2-bitowe indeksy pikseli na rejestry GTIA.
Kolory zapisywane **bezpośrednio do sprzętu** (bez użycia rejestrów shadow OS).
Plik `title_colors.asm` zawiera zarówno kod inicjalizacji, jak i stałe `.equ`
(`TITLE_COLBK`, `TITLE_COLPF0`–`TITLE_COLPF2`) do użycia w DLI.

**ANTIC 4** (gra): każdy znak używa 4 kolorów — bity w definicji znaku
wybierają COLBK (00), COLPF0 (01), COLPF1 (10) lub COLPF2 (11).
COLPF3 dostępny jako 5. kolor (bit 7 kodu znaku) lub dla PMG.

| Piksel | Rejestr | Stała .equ | Adres |
|---|---|---|---|
| `00` | COLBK | `TITLE_COLBK` | `$D01A` |
| `01` | COLPF0 | `TITLE_COLPF0` | `$D016` |
| `10` | COLPF1 | `TITLE_COLPF1` | `$D017` |
| `11` | COLPF2 | `TITLE_COLPF2` | `$D018` |

### Rejestry sprzętowe (przerwania systemowe)

Program działa przy włączonym OS ROM. Sceny korzystające z muzyki i DLI włączają NMI (DLI + VBI), a odtwarzacz jest podpięty pod Immediate VBLANK (`$0222`), co stabilizuje odtwarzanie i unika blokady przez flagę `CRITIC`.

Wszystkie rejestry sprzętowe są modyfikowane bezpośrednio:

| Rejestr | Adres | Opis |
|---|---|---|
| DMACTL | `$D400` | Włączenie DMA ($3E = playfield + PMG single-line) |
| DLISTL/H | `$D402`/`$D403` | Adres Display List (sprzętowo, nie shadow!) |
| NMIEN | `$D40E` | $C0 = włączony DLI oraz VBI (niezbędny do muzyki) |
| IRQEN | `$D20E` | 0 = IRQ wyłączone (blokada za pomocą `sei` + rejestr IRQEN) |

### Obsługa granicy 4KB (ANTIC limitation)

ANTIC używa 12-bitowego licznika podczas pobierania linii — nie może przekroczyć granicy bloku 4KB (`$x000`). Konwerter automatycznie:

1. **Dodaje padding** (bajty `$00`) między liniami przy granicy 4KB
2. **Generuje 2-segmentową Display List** — każdy segment zaczyna LMS od równego adresu `$x000`
3. Efekt: **zero artefaktów**, wszystkie 192 linie wyświetlone poprawnie

```
Segment 1: LMS=$4000  →  102 linie (0–101)  →  $4000–$4FE7
Padding:                →   16 bajtów $00    →  $4FF0–$4FFF
Segment 2: LMS=$5000  →   90 linii (102–191) →  $5000–$5E0F
```

### Format danych obrazu

- Pakowanie **MSB-first** (lewy piksel w najstarszych bitach)
- 2 bpp: 4 piksele na bajt — `[7:6][5:4][3:2][1:0]`
- 1 bpp: 8 pikseli na bajt — `[7][6][5][4][3][2][1][0]`

### Kompresja RLE

Dostępna opcjonalna kompresja danych ekranu (obrazów) oraz tekstów (przez dedykowane skrypty w `scripts/`):

```bash
# Kompresja tła/sprite'ów z opcją RLE:
python scripts/img2asm.py img/title.png 2 --asm -c zx0

# Kompresja tekstów:
python scripts/rle_compress_text.py -i story -o gen/story_text.asm
```

Gra wykorzystuje wspólny depacker 6502 ZX0 zdefiniowany w [lib/zx0.asm](lib/zx0.asm) (`mZX0_Depack src, dst`); dane pakuje [scripts/zx0.py](scripts/zx0.py). Poniższy opis RLE dotyczy już tylko opcji `-c rle` / `--codec rle` narzędzi.

Format RLE (PackBits + marker EOF):
- `$00–$7F` → ciąg `cmd + 1` literałów (1..128)
- `$80`     → znacznik końca danych (EOF)
- `$81–$FF` → powtórzenie kolejnego bajtu `(cmd & $7F) + 1` razy (2..128)

## Zasady Zarządzania Pamięcią (Lessons Learned)

1. **Bezwzględna granica OS ROM ($C000+)**:
   - Pamięć od `$C000` do `$FFFF` przy włączonym OS ROM (`PORTB` bit 0 = 1) mieści OS Kernel oraz rejestry sprzętowe `$D000`–`$DFFF`.
   - **Wszystkie dane, tablice, obrazki RLE i sprite'y MUSZĄ kończyć się najpóźniej na `$BFFF`**.
2. **Rezerwacja Odtwarzacza RMT ($A9E0 – $B610)**:
   - Zakres `$A9E0`–`$B610` mieści zmienne, tabele częstotliwości/głośności, kod playera `$AD00` oraz moduł `$B300`. Zabronione jest umieszczanie w tym zakresie jakichkolwiek sprite'ów lub danych gry.
3. **Brak backtracking instrukcji `org` w `main.asm`**:
   - Dyrektywy `org` muszą tworzyć ciąg rosnący. Cofanie `org` powoduje nadpisywanie bloków w pliku binary XEX podczas ładowania przez Atari DOS.
4. **Rozdzielenie stref pamięci RAM**:
   - Niski RAM `$0700`–`$1FFF`: `TitleScreen_Data` ($0700), logo/moon sprites ($1E36).
   - Wysoki RAM `$8570`–`$9FFF`: `GameOverScreen_Data` ($8570).
   - RAM pod BASIC ROM `$B611`–`$BFFF`: Sprite'y postaci ($B611).

## Testowanie z Py65

Projekt używa [py65](https://github.com/mnaberez/py65) — emulatora 6502 w Pythonie — do testowania kodu asemblerowego bez uruchamiania pełnego emulatora Atari.

### Instalacja

```bash
pip install -r requirements.txt
```

### Uruchomienie monitora

```bash
py65mon
```

### Podstawowe komendy

| Komenda | Opis |
|---|---|
| `load "dziki_zgon.xex" 0` | Ładuje plik `.xex` pod adres `$0000` |
| `registers` | Wyświetla stan rejestrów (PC, A, X, Y, SP, flags) |
| `disassemble $2000:$2100` | Deasembluje kod w podanym zakresie |
| `mem $4000:$4040` | Wyświetla zawartość pamięci |
| `add_breakpoint $2060` | Ustawia pułapkę (breakpoint) na adresie |
| `goto $2000` | Uruchamia wykonanie od adresu |
| `step` | Wykonuje jedną instrukcję (krok) |
| `fill $4000:$5FFF 0` | Wypełnia zakres zerami |
| `help` | Lista wszystkich komend |

### Przykład sesji testowej

```bash
py65mon
.load "dziki_zgon.xex" 0        # ładuje plik XEX
.add_breakpoint $2060            # pułapka w title_init
.goto $2000                      # start od jmp start
registers                        # sprawdź stan po pułapce
disassemble $2000:$2100          # podejrzyj kod
mem $4000:$4040                  # pierwsze linie ekranu
step                             # wykonaj krok
```

Pełna dokumentacja: [`docs/py65.md`](docs/py65.md)

## Lessons Learned (Zbadane problemy i rozwiązania)

### 1. Synchronizacja pozycji pionowej (Y) Duszków (PMG) i Fizyki
* **Problem**: Postać startowała i poruszała się na innej wysokości wizualnej niż rejestrowały to systemy kolizji i zmian ekranów. Często "wklinowywała się" w obiekty blokujące w miejscach, w których wizualnie ich nie było.
* **Rozwiązanie**: Należy pamiętać, że PMG hardware na Atari zaczyna rysowanie od linii skanującej 32 (co odpowiada górnej krawędzi ekranu w trybie normalnym). Wszystkie operacje (renderowanie, kolizje z krawędziami ekranu, spawnowanie) muszą być zsynchronizowane z offsetem sprzętowym `32` (poprzednio błędnie stosowano przesunięcia typu 56 dla renderingu i 32 dla fizyki, co prowadziło do rozbieżności). Granice w `engine/collision.asm` to teraz `32` (góra) do `210` (dół).

### 2. Autorski VBLANK (Engine_FrameHandler) i "Wyciekanie" Kolorów DLI
* **Problem**: Ustawione w kreatorze (YAML) kolory postaci (np. zielony dla Geralta) były ignorowane - postać była rysowana na biało.
* **Rozwiązanie**: Gra używa własnego procedury podpiętej do VBLANK (`Engine_FrameHandler`), by płynnie uruchamiać odtwarzacz muzyki RMT, omijając przy tym OS-owy Immediate VBLANK (`SYSVBV`). Wymaga to jednak **ręcznego** przepisywania wartości ze wszystkich tzw. "rejestrów cieni" z pamięci RAM do układu sprzętowego. Menedżer zapomniał kopiować rejestry kolorów graczy (`$02C0-$02C3` do `PCOLR0-3`), przez co modyfikacje koloru dokonywane przez DLI paska statusu (na samym dole ekranu) utrzymywały się w rejestrach sprzętowych w kolejnej klatce (podczas rysowania gry), całkowicie nadpisując intencje logiki. Należy mieć to na uwadze przy pisaniu autorskich handlerów VBLANK!
