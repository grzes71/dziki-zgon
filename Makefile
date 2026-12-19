# Makefile — Dziki Zgon
# Budowanie projektu na Atari 800 XL / 65 XE

# ---- Narzędzia ----
ifeq ($(OS),Windows_NT)
    MADS      ?= c:/Apps/Mad-Assembler-2.1.6/bin/windows_x86_64/mads.exe
    ifeq ($(wildcard $(CURDIR)/.venv/Scripts/python.exe),)
        PYTHON ?= python
    else
        PYTHON ?= $(CURDIR)/.venv/Scripts/python.exe
    endif
else
    MADS      ?= /usr/local/bin/mads
    ifeq ($(wildcard $(CURDIR)/.venv/bin/python),)
        PYTHON ?= python3
    else
        PYTHON ?= $(CURDIR)/.venv/bin/python
    endif
endif
export MADS

# ---- Cross-platform: wykrywanie OS (Windows vs Linux/macOS) ----
ifeq ($(OS),Windows_NT)
    RM    := cmd /c del /q
    RMDIR := cmd /c rmdir /s /q
    MKDIR := mkdir
else
    RM    := rm -f
    RMDIR := rm -rf
    MKDIR := mkdir -p
endif

# ---- Pliki ----
ASM_MAIN    := main.asm
XEX_OUT     := dziki_zgon.xex
GEN_DIR     := gen
# Tworzy katalog gen/ bez błędu, gdy już istnieje (działa w cmd i w sh)
ENSURE_GEN_DIR = @$(PYTHON) -c "import os; os.makedirs('$(GEN_DIR)', exist_ok=True)"

BG_PREFIX   := title
BG_IMG      := img/$(BG_PREFIX).png

# Pliki generowane przez img2asm.py (w katalogu gen/)
BG_BIN      := $(GEN_DIR)/$(BG_PREFIX).bin
BG_ASM      := $(GEN_DIR)/$(BG_PREFIX).asm
BG_COLORS   := $(GEN_DIR)/$(BG_PREFIX)_colors.asm
BG_DL       := $(GEN_DIR)/$(BG_PREFIX)_displaylist.asm

# Sprite'y
MOON_ASM    := $(GEN_DIR)/moon.asm
MOON_IMG    := img/moon.png
TITLE_ASM   := $(GEN_DIR)/dziki-zgon.asm
TITLE_IMG   := img/dziki-zgon.png

SPRITES_JSON_DIR := sprites
SPRITES_JSON := $(wildcard $(SPRITES_JSON_DIR)/*.sprite.json)
SPRITES_ASM := $(patsubst $(SPRITES_JSON_DIR)/%.sprite.json, $(GEN_DIR)/%.sprite.asm, $(SPRITES_JSON))

# Czcionki
FONT_FNT    := fonts/font.fnt
FONT_ASM    := $(GEN_DIR)/font.asm
GAME_FONT_FNT := fonts/game.fnt
GAME_FONT_ASM := $(GEN_DIR)/game_font.asm
ANIM_CHARS_JSON := chars/animated.json
ANIM_CHARS_ASM := $(GEN_DIR)/animated_chars.asm
ROT_CHARS_JSON := chars/rotated.json
ROT_CHARS_GLOBAL_ASM := $(GEN_DIR)/rotated_chars_global.asm
ROT_CHARS_PROC_ASM := $(GEN_DIR)/rotated_chars_proc.asm

# Muzyka (Atari POKEY Music)
MUSIC_TITLE_DSL     := audio/dziki-zgon-title.dsl
MUSIC_INTRO_JSON    := audio/dziki-zgon-intro.json
MUSIC_GAMEOVER_FAIL_JSON := audio/dziki-zgon-game-over-failure.json
MUSIC_GAMEOVER_SUCC_JSON := audio/dziki-zgon-game-over-success.json
MUSIC_TRAVEL_JSON   := audio/dziki-zgon-travel.json

MUSIC_TITLE_ASM     := $(GEN_DIR)/music_title.asm
MUSIC_INTRO_ASM     := $(GEN_DIR)/music_intro.asm
MUSIC_GAMEOVER_FAIL_ASM  := $(GEN_DIR)/music_gameover_failure.asm
MUSIC_GAMEOVER_SUCC_ASM  := $(GEN_DIR)/music_gameover_success.asm
MUSIC_TRAVEL_ASM    := $(GEN_DIR)/music_travel.asm
ALL_MUSIC_ASM       := $(MUSIC_TITLE_ASM) $(MUSIC_INTRO_ASM) $(MUSIC_GAMEOVER_FAIL_ASM) $(MUSIC_GAMEOVER_SUCC_ASM) $(MUSIC_TRAVEL_ASM)

TEXTS_SRC := $(wildcard texts/*.txt)
TEXTS_ASM := $(patsubst texts/%.txt, $(GEN_DIR)/%_text.asm, $(TEXTS_SRC))

# Śwat Gry (World Builder)
WORLD_DIR := world
WORLD_GEN_DIR := $(GEN_DIR)/world
WORLD_INC := $(WORLD_GEN_DIR)/world.inc
WORLD_YAMLS := $(wildcard $(WORLD_DIR)/*.yaml) $(wildcard $(WORLD_DIR)/*/*.yaml) $(wildcard $(WORLD_DIR)/*/screens/*.yaml)
WORLD_SCRIPTS := $(wildcard world_builder/*.py)

# ---- Cele ----
.PHONY: all xex bg sprites texts fonts music world clean run smoke-test test check_memory memory_map map portal_data

all: texts sprites bg fonts music world $(XEX_OUT) test check_memory

# Updated Makefile rules
xex: $(XEX_OUT)

$(XEX_OUT): $(GEN_DIR)/all_texts.asm $(MOON_ASM) $(TITLE_ASM) $(BG_BIN) $(FONT_ASM) $(GAME_FONT_ASM) $(ANIM_CHARS_ASM) $(ROT_CHARS_GLOBAL_ASM) $(ROT_CHARS_PROC_ASM) $(ALL_MUSIC_ASM) audio/player.asm audio/audio.asm $(WORLD_INC) $(ASM_MAIN)
	@echo "=== Asemblacja $(ASM_MAIN) → $(XEX_OUT) ==="
	$(MADS) $(ASM_MAIN) -o:$(XEX_OUT) -l:$(GEN_DIR)/game.lst -t:$(GEN_DIR)/game.lab
	@echo "=== Weryfikacja mapy pamięci ==="
	$(PYTHON) scripts/check_memory.py $(GEN_DIR)/game.lab MEMORY_USAGE.md $(XEX_OUT)

check_memory: $(XEX_OUT)
	@echo "=== Weryfikacja mapy pamieci XEX ==="
	$(PYTHON) scripts/check_memory.py $(XEX_OUT) --lab $(GEN_DIR)/game.lab --md MEMORY_USAGE.md

memory_map: $(XEX_OUT)
	@echo "=== Generowanie mapy pamieci PDF oraz raportu ==="
	$(PYTHON) scripts/generate_memory_map.py $(XEX_OUT) --pdf memory_map.pdf

map: memory_map

# Cel generowania danych portalu WWW
portal_data:
	@echo === Generowanie i walidacja danych portalu ===
	$(PYTHON) scripts/export_portal_data.py --root-dir . --out-dir reports/portal
	@echo === Weryfikacja integralnosci pamieci ===
	$(PYTHON) scripts/verify_memory_integrity.py

# Kompilator świata gry
world: $(WORLD_INC)

$(WORLD_INC): $(WORLD_YAMLS) $(WORLD_SCRIPTS)
	@echo "=== Kompilacja świata gry ==="
	$(PYTHON) -m world_builder $(WORLD_DIR) $(WORLD_GEN_DIR)

# Generowanie tekstów
texts: $(GEN_DIR)/all_texts.asm

$(GEN_DIR)/all_texts.asm: $(TEXTS_ASM) scripts/gen_texts_list.py
	@echo "=== Generowanie $@ ==="
	$(ENSURE_GEN_DIR)
	$(PYTHON) scripts/gen_texts_list.py $@ $(TEXTS_ASM)

$(GEN_DIR)/%_text.asm: texts/%.txt scripts/rle_compress_text.py scripts/zx0.py
	$(ENSURE_GEN_DIR)
	$(PYTHON) scripts/rle_compress_text.py -i $< -o $@

# Generowanie tła (bin + colors + display list)
bg: $(BG_BIN)

$(BG_BIN): $(BG_IMG) scripts/img2asm.py scripts/zx0.py
	$(ENSURE_GEN_DIR)
	@echo "=== Konwersja $(BG_IMG) → $(BG_PREFIX).* ==="
	cd $(GEN_DIR) && $(PYTHON) ../scripts/img2asm.py ../$(BG_IMG) 2 --all -o $(BG_PREFIX) --footer 0x5E10 --screen-base 0x4000 -c zx0

# Generowanie sprite'ów
sprites: $(MOON_ASM) $(TITLE_ASM) $(SPRITES_ASM)

$(GEN_DIR)/%.sprite.asm: $(SPRITES_JSON_DIR)/%.sprite.json scripts/sprite2asm.py
	$(ENSURE_GEN_DIR)
	@echo "=== Generowanie asemblera z duszka: $< ==="
	$(PYTHON) scripts/sprite2asm.py -i $< -o $@

$(MOON_ASM): $(MOON_IMG) scripts/img2asm.py scripts/zx0.py
	$(ENSURE_GEN_DIR)
	@echo "=== Konwersja $(MOON_IMG) → $(MOON_ASM) ==="
	cd $(GEN_DIR) && $(PYTHON) ../scripts/img2asm.py ../$(MOON_IMG) 1 --asm -o moon.asm -l 4 -c zx0

$(TITLE_ASM): $(TITLE_IMG) scripts/img2asm.py scripts/zx0.py
	$(ENSURE_GEN_DIR)
	@echo "=== Konwersja $(TITLE_IMG) → $(TITLE_ASM) ==="
	cd $(GEN_DIR) && $(PYTHON) ../scripts/img2asm.py ../$(TITLE_IMG) 1 --asm -o dziki-zgon.asm -l 5 -c zx0

# Generowanie czcionek
fonts: $(FONT_ASM) $(GAME_FONT_ASM) $(ANIM_CHARS_ASM) $(ROT_CHARS_GLOBAL_ASM) $(ROT_CHARS_PROC_ASM)

$(FONT_ASM): $(FONT_FNT) scripts/fnt2asm.py
	$(ENSURE_GEN_DIR)
	@echo "=== Konwersja $(FONT_FNT) → $(FONT_ASM) ==="
	$(PYTHON) scripts/fnt2asm.py -i $(FONT_FNT) -o $@ -l FontData

$(GAME_FONT_ASM): $(GAME_FONT_FNT) scripts/fnt2asm.py
	$(ENSURE_GEN_DIR)
	@echo "=== Konwersja $(GAME_FONT_FNT) → $(GAME_FONT_ASM) ==="
	$(PYTHON) scripts/fnt2asm.py -i $(GAME_FONT_FNT) -o $@ -l GameFontData

$(ROT_CHARS_GLOBAL_ASM) $(ROT_CHARS_PROC_ASM): $(ROT_CHARS_JSON) scripts/gen_rotated_charset.py
	$(ENSURE_GEN_DIR)
	@echo "=== Konwersja $(ROT_CHARS_JSON) → rotated_chars ==="
	$(PYTHON) scripts/gen_rotated_charset.py -i $(ROT_CHARS_JSON) -g $(ROT_CHARS_GLOBAL_ASM) -p $(ROT_CHARS_PROC_ASM)

$(ANIM_CHARS_ASM): $(ANIM_CHARS_JSON) $(ROT_CHARS_JSON) scripts/gen_animated_charset.py
	$(ENSURE_GEN_DIR)
	@echo "=== Konwersja $(ANIM_CHARS_JSON) → $(ANIM_CHARS_ASM) ==="
	$(PYTHON) scripts/gen_animated_charset.py -i $(ANIM_CHARS_JSON) -o $@

# Generowanie muzyki
music: $(ALL_MUSIC_ASM)

$(MUSIC_TITLE_ASM): $(MUSIC_TITLE_DSL) scripts/compile_music.py
	$(ENSURE_GEN_DIR)
	@echo "=== Kompilacja muzyki Title ($< → $@) ==="
	$(PYTHON) scripts/compile_music.py -i $< -o $@ -l music_title_data

$(MUSIC_INTRO_ASM): $(MUSIC_INTRO_JSON) scripts/compile_music.py
	$(ENSURE_GEN_DIR)
	@echo "=== Kompilacja muzyki Intro ($< → $@) ==="
	$(PYTHON) scripts/compile_music.py -i $< -o $@ -l music_intro_data

$(MUSIC_GAMEOVER_FAIL_ASM): $(MUSIC_GAMEOVER_FAIL_JSON) scripts/compile_music.py
	$(ENSURE_GEN_DIR)
	@echo "=== Kompilacja muzyki GameOver Failure ($< → $@) ==="
	$(PYTHON) scripts/compile_music.py -i $< -o $@ -l music_gameover_failure_data

$(MUSIC_GAMEOVER_SUCC_ASM): $(MUSIC_GAMEOVER_SUCC_JSON) scripts/compile_music.py
	$(ENSURE_GEN_DIR)
	@echo "=== Kompilacja muzyki GameOver Success ($< → $@) ==="
	$(PYTHON) scripts/compile_music.py -i $< -o $@ -l music_gameover_success_data

$(MUSIC_TRAVEL_ASM): $(MUSIC_TRAVEL_JSON) scripts/compile_music.py
	$(ENSURE_GEN_DIR)
	@echo "=== Kompilacja muzyki Travel ($< → $@) ==="
	$(PYTHON) scripts/compile_music.py -i $< -o $@ -l music_travel_data

smoke-test: all
	@echo "=== Uruchamianie atari-smoke-test ==="
	$(PYTHON) -m atari_smoke_test.main --xex $(XEX_OUT) --timeout 5

test: $(ANIM_CHARS_ASM) $(XEX_OUT)
	@echo "=== Uruchamianie testów jednostkowych (Py65) ==="
	$(PYTHON) -m pytest tests/

# Sprzątanie
clean:
	@echo "=== Usuwanie plików wygenerowanych ==="
	-$(RM) $(XEX_OUT)
	-$(RMDIR) $(GEN_DIR)

# Pomoc
help:
	@echo "Dostępne cele:"
	@echo "  make          — buduje wszystko + $(XEX_OUT)"
	@echo "  make world    — buduje świat z plików YAML do gen/world"
	@echo "  make bg       — konwertuje obraz tła ($(BG_IMG))"
	@echo "  make sprites  — konwertuje sprite'y (moon + dziki-zgon)"
	@echo "  make fonts    — konwertuje czcionki (.fnt → .asm)"
	@echo "  make music    — konwertuje muzykę (.json → .asm)"
	@echo "  make clean    — usuwa pliki wygenerowane"
	@echo "  make help     — ta pomoc"
	@echo ""
	@echo "Żeby zmienić tło: make clean BG_PREFIX=title-2 && make"
