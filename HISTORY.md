# Project History

<!-- AGENT INSTRUCTIONS: Prepend new entries directly below this comment using format '## [YYYY-MM-DD] - [Brief Title]'. Never replace existing entries. Use relative paths. -->

## [2026-12-19] - Remove Empty Engine Stubs and Fix Free RAM in memory_map.pdf

- Removed the empty `engine/dialogue.asm`, `engine/quest.asm` and `engine/animation.asm` (each only `rts`) and their per-frame `jsr` calls in [engine/engine_scheduler.asm](engine/engine_scheduler.asm); updated [ARCHITECTURE.md](ARCHITECTURE.md) and [README.md](README.md). Free RAM 6 512 → **6 524 B**.
- [scripts/generate_memory_map.py](scripts/generate_memory_map.py): `.ds` runtime buffers (read from `gen/game.lst` / `gen/game.lab` via [scripts/memory_layout.py](scripts/memory_layout.py)) are now drawn as occupied "BUFFERS" instead of counted as free RAM; new `--lab` / `--lst` options. Stale RLE labels replaced, ZX0 and SFX zero-page rows added.
- [tests/test_memory_map.py](tests/test_memory_map.py): `.ds` buffers are reported as occupied, and the PDF free RAM agrees with the `MEMORY_USAGE.md` layout.

## [2026-12-19] - Run-Encoded Screen Objects

- [world_builder/asm_generator.py](world_builder/asm_generator.py): `encode_screen_objects` merges consecutive identical objects placed at a constant step (right or down, step ≤ 7 half-cells, ≤ 16 objects) into one 3-byte run entry `code, packed_xy | $80, param`; single objects stay 2 bytes. `packed_xy` is now `y_half * 20 + x_half`, which frees bit 7 for the run flag. YAML order is preserved, so overlapping objects draw exactly as before. The screen count byte now counts entries.
- [lib/world_renderer.asm](lib/world_renderer.asm): `build_screen` decodes `packed_xy` with a divide-by-20 loop and repeats the object for runs (secret skip and collision marking still apply to every copy). `SCREEN_PTR` ends on the last object byte as before, so `Load_Screen_Enemies` is unchanged.
- Sizes: `screens.asm` 5 960 → 4 932 B, `world_renderer.asm` 352 → 441 B. Free RAM 5 573 → **6 512 B** (+939 B).
- Tests: new [tests/test_screen_render_reference.py](tests/test_screen_render_reference.py) draws all 38 real screens in the full game binary and compares VRAM with a reference rendering of the YAML; new run tests in [tests/test_world_renderer.py](tests/test_world_renderer.py) (horizontal, vertical, collected secret inside a run) and [tests/test_world_builder.py](tests/test_world_builder.py) (encoder). Checked against the previous build: VRAM, collision grid and actor state identical on all screens, with and without collected secrets.

## [2026-12-19] - Compact Interactive/Secret Object Tables and Build-Time Message Encoding

- [world_builder/asm_generator.py](world_builder/asm_generator.py): interactive and secret objects are now stored per slot instead of per screen. New `INTERACTIVE_OBJ_SLOT` / `SECRET_OBJ_SLOT` (indexed by ScreenId, `$FF` = none) plus `INTERACTIVE_OBJ_COUNT` / `SECRET_OBJ_COUNT`; all other `INTERACTIVE_OBJ_*` / `SECRET_OBJ_*` tables are slot-indexed. `*_PRESENT` tables removed.
- [engine/iis.asm](engine/iis.asm), [engine/secret_object.asm](engine/secret_object.asm), [lib/world_renderer.asm](lib/world_renderer.asm): look up the slot once (`iis_slot`, `secret_slot`); `INTERACTIVE_OBJ_COMPLETE` and `SECRET_COLLECTED_FLAGS` shrink to one byte per object.
- Added [world_builder/text_encoding.py](world_builder/text_encoding.py): messages and item names are encoded at build time (ASCII as-is, Polish letters as `screencode | $80`, 1 byte). [engine/msg_line.asm](engine/msg_line.asm) strips bit 7 instead of decoding UTF-8 (`decode_utf8` removed); `secret_msg_prefix` re-encoded.
- Sizes: interactive data 2 007 → 1 433 B, secret data 522 → 337 B, `msg_line.asm` 424 → 235 B, runtime flags 76 → 22 B. Free RAM 4 591 → **5 573 B** (+982 B).
- Tests updated for slot indexing ([tests/test_iis.py](tests/test_iis.py), [tests/test_secret_object.py](tests/test_secret_object.py), [tests/world_renderer_test.asm](tests/world_renderer_test.asm)) and message encoding ([tests/test_msg_line.py](tests/test_msg_line.py)); added [tests/test_text_encoding.py](tests/test_text_encoding.py).

## [2026-12-19] - Replace RLE with ZX0 Compression for Title Image, Sprites and Texts

- Added [scripts/zx0.py](scripts/zx0.py): pure-Python ZX0 v2 (forward) compressor with optimal parsing and a reference decompressor (no native dependency; self-check on every build).
- Added [lib/zx0.asm](lib/zx0.asm) (`ZX0_Depack`, `mZX0_Depack src, dst`): 6502 depacker with page-wise block copy and inline bit reads; ZP `$AA–$B2` declared in [zeropage.asm](zeropage.asm). Placed in low RAM after the title data (freed by the better compression); removed `lib/rle.asm`.
- [scripts/img2asm.py](scripts/img2asm.py): new `-c zx0`; [Makefile](Makefile) builds `gen/title.zx0`, logo and moon with ZX0. [scripts/rle_compress_text.py](scripts/rle_compress_text.py): new `--codec` (default `zx0`).
- Switched all depack call sites (title, story, gameover, travel screen, text headers) to `mZX0_Depack` / `ZX0_Depack`.
- Sizes: title 5 942 → 3 303 B, texts 2 588 → 2 167 B, logo 149 → 99 B, moon 98 → 83 B, depacker 71 → 269 B. Free RAM 1 664 → **4 591 B** (+2 927 B).
- Tests: new [tests/test_zx0.py](tests/test_zx0.py) (Python round-trips, 6502 depacker vs Python incl. the full title image, pointer end state, step budget). [tests/test_state_transitions.py](tests/test_state_transitions.py): test stub moved from `$0600` (was overwriting the title data) to `$0580`; `TITLE_INIT` step budget raised to 400k (ZX0 title depack ≈ 182k instructions).

## [2026-12-19] - Exclude .ds Runtime Buffers from Free RAM and Generate MEMORY_USAGE.md Table

- Added [scripts/memory_layout.py](scripts/memory_layout.py): parses the MADS listing (`gen/game.lst`) and label table to attribute every loaded byte to its source file, detect `.ds` reservations (BSS) and fixed runtime regions (VRAM arena, footer, PMG), and compute real free gaps in `$0600–$BFFF`.
- [scripts/check_memory.py](scripts/check_memory.py) no longer counts `.ds` buffers (`ACTOR_*`, `COLLISION_GRID`, `msg_buf`, `INTERACTIVE_OBJ_COMPLETE`, `SECRET_COLLECTED_FLAGS`, `GAME_PALETTE`) as free RAM; it now errors when a loaded XEX segment overlaps a `.ds` buffer or runtime region, prints real free RAM, and accepts `--lst`.
- [MEMORY_USAGE.md](MEMORY_USAGE.md): "Szczegółowa Tabela Zajętości Pamięci" and "Analiza Wolnej Pamięci RAM" are now generated on every build (stale hand-written rows removed). Real free RAM: **1 664 B** (portal `memory.json` follows automatically).
- [hardware.asm](hardware.asm): fixed swapped labels (`VVBLKI = $0222`, `VVBLKD = $0224`).
- [Makefile](Makefile): replaced `-@mkdir gen` with `ENSURE_GEN_DIR` (no more ~12 "Error 1 (ignored)" lines per build).
- [tests/conftest.py](tests/conftest.py): ignored PySide6 GUI test files are now listed in the pytest summary with the reason.
- [main.asm](main.asm): clarified `system_init` comment (IRQs stay masked, so OS VBLANK stage 2 never copies shadow registers).
- Added [tests/test_memory_layout.py](tests/test_memory_layout.py) (7 tests). XEX binary is byte-identical (SHA256 `0b27eca1…`).

## [2026-11-08] - Remove Unused ASAP and rmt2atasm Step from Release Workflow

- Removed obsolete `Install ASAP and rmt2atasm` step from [.github/workflows/release.yml](.github/workflows/release.yml) that failed on `HTTP 504` when downloading `rmt2atasm.exe` from GitHub Releases.
- Removed unused `ASAPCONV` and `RMT2ATASM` variables from [Makefile](Makefile).

## [2026-11-08] - Ignore Generated Portal Data in Git & Harden CI Dependency Downloads

- Added generated portal directories (`website/src/data/`, `website/public/download/`, `reports/portal/`) to [.gitignore](.gitignore) and untracked generated JSON files from Git.
- Updated `PortalDataPipeline._save_json` in [scripts/export_portal_data.py](scripts/export_portal_data.py) to mirror JSON files into `website/src/data/` (creating the directory if needed) only when exporting to the canonical `reports/portal/` directory rather than temporary test directories (`tmp_path`).
- Updated [tests/test_memory_integrity.py](tests/test_memory_integrity.py) to generate `memory.json` into `tmp_path` so unit tests pass on a clean clone without pre-existing untracked files in `reports/portal/`.
- Switched `atari-image-converter` (updated to `v0.7.0`) and `atari-music` (`v0.8.0`) in [requirements.txt](requirements.txt) to install via `git+https://` tag refs instead of GitHub Release binary URLs, avoiding `HTTP 504 Gateway Time-out` errors on `github.com/.../releases/download`.
- Added retry loops (`pip install --retries 5 --timeout 30`) and `curl --retry 5 --retry-all-errors --retry-delay 3` across [.github/workflows/release.yml](.github/workflows/release.yml) and [.github/workflows/portal-deploy.yml](.github/workflows/portal-deploy.yml).

## [2026-11-08] - Update README to Reflect Current Project State

- Updated [README.md](README.md): ANTIC modes (E title, 2 text/status, 5 gameplay map), PMG hero/enemy layout, Zero Page range `$80–$D4`, memory validation note.
- Refreshed project tree: all `engine/` and `lib/` modules, `audio/` (title DSL, travel theme), `chars/`, `fonts/*.fnt`, `texts/`, `scripts/`, `website/`, `reports/`, `docs/`, `.github/workflows/`.
- Updated requirements table (Python 3.12+, Make, NumPy, pytest, `atari-music`, `atari-image-converter`, Node.js 22 for portal) and Windows setup (removed unused rmt2atasm / asapconv steps).
- Documented all Makefile targets (`texts`, `fonts`, `xex`, `test`, `check_memory`, `memory_map`, `smoke-test`, `portal_data`), portal build steps, and CI workflows.

## [2026-11-03] - Decouple Memory Integrity Unit Test from Volatile Binary Hash in Release Pipeline

- Resolved failure in [.github/workflows/release.yml](.github/workflows/release.yml) during automated version bump: `release_helper.py --update-title` modified `texts/title.txt`, altering the SHA256 of newly built `dziki_zgon.xex`.
- Decoupled [tests/test_memory_integrity.py](tests/test_memory_integrity.py) from volatile on-disk binary hash during generic test runs (`pytest tests/`), focusing the unit test on architectural invariants, non-overlapping segments, Zero Page SSOT adherence, and internal JSON provenance consistency.
- Updated [scripts/verify_memory_integrity.py](scripts/verify_memory_integrity.py) with `require_binary_match` parameter and internal provenance validation (`binary.sha256 == binary_provenance.binary_sha256`).
- Preserved strict binary hash verification in [scripts/verify_memory_integrity.py](scripts/verify_memory_integrity.py) CLI when called as part of `make portal_data` and [.github/workflows/portal-deploy.yml](.github/workflows/portal-deploy.yml).
- Verified `make all` (191 tests, MADS assembly, memory validation), `make portal_data`, and `npm run build` all pass with exit code 0.


## [2026-11-03] - Implement Static Official Game Portal & Memory Provenance Pipeline

- Created build-time Python data exporter in [scripts/export_portal_data.py](scripts/export_portal_data.py) extracting verified data from single-source-of-truth files into [reports/portal/](reports/portal/) (`game.json`, `world.json`, `objects.json`, `sprites.json`, `assets.json`, `music.json`, `memory.json`, `releases.json`, `latest.json`).
- Added rigorous memory integrity validation in [scripts/verify_memory_integrity.py](scripts/verify_memory_integrity.py) and [tests/test_memory_integrity.py](tests/test_memory_integrity.py): asserts non-overlapping runtime segments, disjoint free gaps, exact 48 KB user RAM arithmetic ($0000–$BFFF = 49,152 B), Zero Page SSOT match against [zeropage.asm](zeropage.asm), and binary SHA256 provenance tracking.
- Clearly partitioned free headroom into Safe Usable Free Space (1,426 B) and Reserved Alignment Buffers (172 B), classifying sub-32B gaps and hardware page padding as unverified/reserved.
- Added `portal_data` phony target to [Makefile](Makefile) to regenerate and validate all reports and memory integrity without altering existing build steps.
- Created static Astro & Tailwind CSS portal in [website/](website/) with base URL `/dziki-zgon/`, crisp pixel art rendering (`image-rendering: pixelated`), and toggleable CRT scanlines.
- Implemented 10 content pages: Homepage (`/`), Game Story & Controls (`/game/`), World Explorer with 40x12 screen maps and exits (`/world/`), Objects Catalogue (`/objects/`), Graphics & Sprites Gallery (`/gallery/`), POKEY Music Catalogue (`/music/`), 64 KB Memory Map & Zero Page (`/memory/`), Engine Architecture (`/technical/`), Releases & Downloads (`/releases/`), and Development Timeline (`/history/`).
- Configured independent GitHub Actions deployment workflow in [.github/workflows/portal-deploy.yml](.github/workflows/portal-deploy.yml): builds `dziki_zgon.xex` from current source on `push`, `workflow_dispatch`, and PR validation via MADS Linux x86_64, uses published release assets on `release`, and preserves [.github/workflows/release.yml](.github/workflows/release.yml).
- All 191 unit and integration tests pass cleanly with exit code 0.


## [2026-11-03] - Add Rapid Damage Flicker for Dual-Player Hero (P0 + P1)

- Enhanced damage flash in [engine/render.asm](engine/render.asm) to rapidly flicker between `HERO_COLOR_DAMAGE` ($34) and standard hero colors (`HERO_COLOR_0` / `HERO_COLOR_1`) during active collisions.
- Used `FrameCounter & #$02` to alternate colors every 2 frames (12.5 Hz on 50 Hz PAL), producing a distinct retro damage flicker across both `Player 0` and `Player 1`.


## [2026-11-02] - Switch Title Screen Music to Music DSL Format

- Configured title screen audio to use [audio/dziki-zgon-title.dsl](audio/dziki-zgon-title.dsl) as the source of truth for the title theme ("Vaults of Nhyrmeth", 90 BPM, D minor, 16-bit bass).
- Updated [scripts/compile_music.py](scripts/compile_music.py) to support both `.dsl` and `.json` files via `atari_music.ai.dsl.parse_music_dsl`.
- Updated [Makefile](Makefile) `MUSIC_TITLE_DSL` and target dependency to build `gen/music_title.asm` from [audio/dziki-zgon-title.dsl](audio/dziki-zgon-title.dsl).
- Updated [requirements.txt](requirements.txt) to `atari-music` v0.8.0.
- Regenerated memory map and validated memory layout in [MEMORY_USAGE.md](MEMORY_USAGE.md). All 189 unit/integration tests and smoke test passed.

## [2026-11-01] - Decouple Footstep SFX Cadence from Animation Speed

- Introduced `HERO_STEP_SFX_INTERVAL = 6` in [hardware.asm](hardware.asm) to maintain standard footstep audio frequency (every 6 frames) independently of the hero's visual sprite animation speed.
- Added `player_step_timer` in [engine/player.asm](engine/player.asm) to track footstep intervals, decoupling `Request_SFX_Step` from `ACTOR_ANIM_FRAME` increments.
- Reset `player_step_timer` to 0 on direction change (`set_player_dir`), when stationary (`@move`), and during stage init in [scenes/game/game.asm](scenes/game/game.asm).
- Updated mock equates in [tests/actor_test.asm](tests/actor_test.asm) and [tests/real_collision_test.asm](tests/real_collision_test.asm).
- Added `test_player_step_sfx_independent_cadence` to [tests/test_actor_system.py](tests/test_actor_system.py) verifying 6-frame audio cadence during 4-frame sprite animation.

## [2026-11-01] - Increase Hero Left/Right Animation Speed by ~50%

- Added equates HERO_ANIM_SPEED_HORIZ = 4 (~50% faster, 4 frames/step) and HERO_ANIM_SPEED_VERT = 6 (standard, 6 frames/step) in [hardware.asm](hardware.asm).
- Updated set_player_dir in [engine/player.asm](engine/player.asm) to dynamically set ACTOR_ANIM_SPEED,x to HERO_ANIM_SPEED_HORIZ for horizontal directions (RIGHT, LEFT) and HERO_ANIM_SPEED_VERT for vertical directions (UP, DOWN).
- Updated animation step condition in [engine/player.asm](engine/player.asm) to cmp ACTOR_ANIM_SPEED,x; bcc @done for robust threshold comparison on speed changes.
- Set initial hero speed in [scenes/game/game.asm](scenes/game/game.asm) to HERO_ANIM_SPEED_HORIZ matching initial facing direction (RIGHT).
- Added HERO_ANIM_SPEED_HORIZ and HERO_ANIM_SPEED_VERT mock equates to [tests/actor_test.asm](tests/actor_test.asm) and [tests/real_collision_test.asm](tests/real_collision_test.asm).

## [2026-11-01] - Implement 4-Color Hero (P0+P1) and 5th-Player Enemies (P2, P3, M0-M3)

- Migrated Gerwalt hero sprite to 4-color mode defined in [sprites/gerwalt-color.sprite.json](sprites/gerwalt-color.sprite.json) with Color 1 `$F4` (`PCOLR0`), Color 2 `$18` (`PCOLR1`), and hardware GTIA OR-color mix `$FC`.
- Updated [scripts/sprite2asm.py](scripts/sprite2asm.py) with label fallback to `description` when `id` is numeric, generating `{sid}_P0_PTRS`, `{sid}_P1_PTRS`, and backward-compatible alias `{sid}_PTRS`.
- Updated [hardware.asm](hardware.asm) with `PRIOR_HERO_4C_5TH = $31` (enabling GTIA bit 5 color OR-mix, bit 4 fifth-player mode, and bit 0 PMG priority over playfield), alongside hero color equates `HERO_COLOR_0 = $F4`, `HERO_COLOR_1 = $18`, `HERO_COLOR_MIX = $FC`, and `HERO_COLOR_DAMAGE = $34`.
- Updated [engine/engine_frame.asm](engine/engine_frame.asm) to copy `GPRIOR` to `PRIOR` at VBLANK every frame, preserving the 4-color overlap and 5th-player modes across mid-frame DLI changes.
- Redesigned PMG rendering engine in [engine/render.asm](engine/render.asm):
  - Actor 0 (Hero): Renders Layer 0 to `PLAYER0` ($A400) and Layer 1 to `PLAYER1` ($A500) simultaneously with damage flash on `PCOLR0`.
  - Actors 1 & 2 (Enemies 1 & 2): Unified into an indexed loop rendering to `PLAYER2` ($A600) and `PLAYER3` ($A700) with independent colors `PCOLR2` and `PCOLR3`.
  - Actor 3 (Enemy 3): Rendered as the 5th player using all 4 missiles in `MISSILES` ($A300) with positions `HPOSM3..0` spaced by 2 color clocks to form a seamless 8px sprite inheriting `COLPF3`.
- Updated [scenes/game/game.asm](scenes/game/game.asm): configured `SIZEM = $00` (normal 1x missile width), initialized `PRIOR_HERO_4C_5TH`, removed obsolete `init_game_missiles`, hid missiles in `game_dli` status bar interrupt (`HPOSM0..3 = 0`), and updated `update_stage_colors` and `get_collision_damage` to maintain hero colors.
- Relocated [lib/text_headers.asm](lib/text_headers.asm) to `$9D20` in [main.asm](main.asm), freeing 220 bytes in the lower code arena to resolve XEX segment bounds and ensure 179 bytes of headroom before the Display List at `$3E80`.
- Updated test harnesses [tests/actor_test.asm](tests/actor_test.asm) and [engine/world.asm](engine/world.asm) to support multi-player equates and pointer tables; all 188 unit and integration tests pass.

## [2026-11-01] - Add Memory Checker and Vector Memory Map Generator

- Modernized [scripts/check_memory.py](scripts/check_memory.py) to parse Atari XEX DOS 2 binaries directly, validate hardware constraints ($BFFF OS ROM boundary, $D000-$DFFF hardware registers, non-overlapping segments with INITAD support, 1 KB Display List crossings), verify runtime arena isolation, and automatically update [MEMORY_USAGE.md](MEMORY_USAGE.md).
- Created [scripts/generate_memory_map.py](scripts/generate_memory_map.py) providing terminal memory reports, detailed Zero Page allocations, top free memory headroom regions, and vector PDF diagrams (`memory_map.pdf`).
- Updated [tests/test_memory_map.py](tests/test_memory_map.py) with unit and integration tests covering binary segment parsing, overlap validation, Display List boundary checks, memory map continuity, and PDF generation.
- Added `check_memory`, `memory_map`, and `map` targets to [Makefile](Makefile), running automated memory validation on every build.

## [2026-11-01] - Add 2-Color and 4-Color Auto-Detection and Thresholding to Image Import

- Added `detect_image_color_mode` in [sprite_studio/image_import.py](sprite_studio/image_import.py) to automatically recognize whether an image is indexed 2-color or indexed 4-color based on palette entries and unique colors.
- Implemented `convert_frame_to_pixels` in [sprite_studio/image_import.py](sprite_studio/image_import.py) supporting direct pixel-perfect palette extraction for indexed images, and multi-level thresholding (distributing luminance across 4 color levels `0`..`3`) in 4-color mode alongside classic 2-color binarization.
- Extended [sprite_studio/widgets/import_dialog.py](sprite_studio/widgets/import_dialog.py) with automatic format detection display, `Color Mode` selector (2-color vs 4-color), 4-color thresholding sensitivity, and multi-color frame canvas preview.
- Updated [sprite_studio/main.py](sprite_studio/main.py) to pass target sprite color context to import dialog and auto-upgrade sprites to 4-color mode when importing 4-color frames.
- Added comprehensive unit tests in [tests/test_image_import_4color.py](tests/test_image_import_4color.py).

## [2026-11-01] - Add 4-Color PMG Sprite Support to Sprite Studio

- Created [sprite_studio/palette.py](sprite_studio/palette.py) with standard 256 Atari GTIA color palette lookup (`get_atari_rgb`), GTIA hardware OR-color mixing simulation (`mix_atari_colors`), and interactive `AtariColorDialog` picker.
- Extended [sprite_studio/models.py](sprite_studio/models.py) with `color_mode` (2 or 4), `color2` (Layer 1 color), helper methods `is_4color()`, `get_layer_pixels(idx, layer)`, and static method `combine_layer_frames(p0, p1)`.
- Updated [sprite_studio/validation.py](sprite_studio/validation.py) to validate `color_mode` (2 or 4), `color2` (0..255), frame pixel characters (`'0'..'3'` in 4-color mode, `'0'..'1'` in 2-color mode), and alphanumeric string or integer IDs.
- Updated [sprite_studio/io.py](sprite_studio/io.py) to serialize and deserialize `color_mode` and `color2`, with auto-detection for multi-color pixel data and full backward compatibility for existing 2-color sprite files.
- Extended [sprite_studio/widgets/pixel_editor.py](sprite_studio/widgets/pixel_editor.py) with `PaletteBar` (color swatches for pens 0..3 with Atari RGB colors), 4-color canvas rendering, numeric key shortcuts (`0`, `1`, `2`, `3`), and Layer View filtering (`Combined`, `Layer P0`, `Layer P1`).
- Updated [sprite_studio/widgets/preview.py](sprite_studio/widgets/preview.py) to animate and render all 4 colors (transparent, color1, color2, overlap mix).
- Updated [sprite_studio/widgets/properties.py](sprite_studio/widgets/properties.py) with a Color Mode selector, Atari color pickers for Color 1 and Color 2, and real-time computed overlap mix preview.
- Updated [sprite_studio/widgets/sprite_list.py](sprite_studio/widgets/sprite_list.py) to display `[4C]` or `[2C]` indicators next to sprite IDs.
- Added Tools menu in [sprite_studio/main.py](sprite_studio/main.py) with "Combine Two Sprites into 4-Color Sprite..." dialog and "Split 4-Color Sprite into Two 2-Color Sprites" actions, complete with Undo/Redo integration.
- Updated [scripts/sprite2asm.py](scripts/sprite2asm.py) to generate dual-layer PMG bitplanes (`{id}_P0_FRAME_{n}`, `{id}_P1_FRAME_{n}`, `{id}_P0_PTRS`, `{id}_P1_PTRS`, `_IS_4COLOR = 1`, `_COLOR0`, `_COLOR1`, `_COLOR_MIX`) for 4-color sprites, while keeping 2-color output intact.
- Updated [scripts/png2sprite.py](scripts/png2sprite.py) to support `--colors 4` and `--color2` arguments for converting 4-color PNGs.
- Updated specification [.sdd/sprite-studio.md](.sdd/sprite-studio.md) to version 2.0 and documentation [SPRITES.md](SPRITES.md).
- Added test suites in [tests/test_sprite_studio_models.py](tests/test_sprite_studio_models.py), [tests/test_sprite_studio_validation_io.py](tests/test_sprite_studio_validation_io.py), and [tests/test_sprite2asm_4color.py](tests/test_sprite2asm_4color.py).

