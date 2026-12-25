```markdown
# Changelog — Tool Library: Title Research Tools

All notable changes to `index.html` (and presets) will be documented here.
Format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

---

## [4.6.0] — 2026-12-24 — Final bundled release

### Added
- **Preset sharing (v4.6)**
    - Export selected preset as JSON — Copy to clipboard / Download `preset-<id>.json`
    - Share link — preset encoded as `#preset=<base64url(JSON)>` in the URL
    - Auto-load preset from share link on page open (validated, saved as `★` custom preset)
    - Import preset JSON — paste JSON → validate → save as custom preset
    - Import from share link — paste a link → decode → import
    - Preset validation: rejects missing `id` / `label`, unknown tool names in `overrides`, unknown `profile` keys, bad `skip_tools` / `require_tools`
    - Preset JSON shape matches `<script id="preset-spec">`, so exported JSON can be pasted straight into the HTML file or kept as `/presets/preset-<id>.json`

### Changed
- Bundled all prior improvements (v4.1–v4.5) into one final `index.html` — no patching needed
- Version bumped to `4.6` (`data-form-version="4.6"`, `state.version = "4.6"`)

### Fixed
- Share-link hash is cleaned after auto-load, so refresh does not re-import the same preset

---

## [4.5.0] — 2026-12-24 — Override presets

### Added
- **Override presets (v4.5)**
    - 6 built-in presets in `<script id="preset-spec" type="application/json">` (LLM-readable):
        - `Sheridan — Own (default)` — normal flow, Region 1 / NTSC
        - `Watch Once — Rent First` — skip `validate_buy`
        - `Classroom / Teach` — PPR required, Archive blocked, Goal = Teach
        - `Public Screening` — PPR required, no Archive, no Rent
        - `Library Only — No Buy` — Library / ILL only, skip Rent / Buy / PPR
        - `Free Streaming Only` — Kanopy / Hoopla / Local only, stop on first hit
    - Preset preview — shows exactly what Profile + overrides will be set before applying
    - Apply preset → sets Profile + overrides for **all** titles, then per-row exceptions can still be tweaked
    - Custom presets — save current setup as a named preset, stored in browser (`localStorage`)
    - Delete custom preset, Clear preset (keeps titles)
    - Batch chain respects preset `skip_tools` (skipped) and `require_tools` (forced, e.g. `check_ppr` for Classroom/Public)
    - Active preset badge in Presets section + `state.active_preset` in JSON

### Changed
- Preset spec is data, not JS — adding a preset = adding one object to `preset-spec`

---

## [4.4.0] — 2026-12-24 — Per-title overrides in batch table

### Added
- **Per-title overrides (v4.4)**
    - Override columns in batch table: Kanopy Found? / Lang?, Hoopla Found? / Lang?, Library Public?, Rent Price, Buy Price / Region
    - Stored as `title.overrides = { check_kanopy: {found, language_match}, ... }` — saved in JSON, survives reload
    - Batch runner priority: **override → form → title field**
    - Blank override = no override = fall back to form value
    - Bulk fill overrides — set Kanopy / Hoopla / Library / Buy Region / Buy Price for ALL titles, then tweak exceptions
    - Clear ALL overrides
    - Batch log marks rows that used an override with `[override]`
    - STOP / BLOCKED is per-title — stopped titles are skipped in `Run Full Chain`, others continue
    - Overrides included in CSV Notes column + JSON

### Changed
- Single-title Run uses form only (`useOverrides: false`); batch runs use overrides (`useOverrides: true`)

---

## [4.3.0] — 2026-12-24 — Multi-title batch + live lookup links

### Added
- **Multi-title batch table (v4.3)**
    - Add / Remove / Duplicate titles, Add Blu-ray Edition of Selected
    - One row = one edition (`title-1a` DVD, `title-1b` Blu-ray)
    - Click a row to edit it in the tools below (two-way `data-bind` sync)
    - “Run Selected Tool for ALL Titles” — same tool, same `batch_id`, one batch run
    - “Run Full Chain for ALL Titles” — respects STOP per title
    - Batch status per title: `idle / done / blocked / stopped`, plus Where Found
    - Batch export: JSON `titles[]`, CSV one row per title
    - Re-check re-runs only Kanopy / Library / Rent-Buy for all titles
- **Live lookup links (v4.3)**
    - `LOOKUP:` line in each tool's `<!-- TOOL: -->` comment decides which links appear
    - Builders are pure functions of current title fields (`title_original`, `director`, `year`, `isbn13`, `oclc`)
    - Links update live as you type — generated from DOM, not hardcoded URLs
    - Sources: IMDb, TMDB, WorldCat, Open Library, ISBN Search, Kanopy, Hoopla, Archive.org, JustWatch, Reelgood, YouTube (official search), Swank, Criterion PPR, Kino Lorber PPR, Retailer / Publisher
    - All links are read-only search pages — never auto-press Play / Borrow

---

## [4.2.0] — 2026-12-24 — DOM-parsed JS engine

### Added
- **Generic engine — DOM is the spec**
    - JS parses `section[data-tool]` + `<!-- TOOL: ... -->` comments on load — no hardcoded tool names
    - Parses `INPUT / OUTPUT / VALIDATE / STOP / BLOCK-IF-INVALID / NEXT / LOOKUP` from the comment
    - Builds chain order from `data-chain-order`
    - Coerces `Y/N → true/false`, `number`, `bool` from `data-type` in one place (`coerce()`)
- Chain navigator — sticky chain bar, “Next” highlight, auto-scroll to next tool
- Profile parsed from DOM (`data-profile-field`), not hardcoded in JS
- Validator registry keyed by `VALIDATE:` codes
- STOP-rule evaluator parses `STOP: found=true AND language_match=true` from the comment
- Real export: JSON + CSV + SELF-CHECK, Copy / Download / Import / Save to browser
- Re-check mode: reuse `identify_title` + `get_identifiers`, re-run only Kanopy / Library / Rent-Buy
- Accessibility: `<label>`, focus to next tool, `aria-live` for status, print-friendly

### Changed
- Removed all per-tool `alert()` handlers — replaced with status badges + inline errors
- `onclick="runTool('...')"` per tool → one generic `data-run` wiring for all tools

### Fixed
- Kanopy / Hoopla / Library examples no longer contradict each other
- Y/N in HTML correctly translated to `true/false` in JSON in one place

---

## [4.1.0] — 2026-12-24 — Cleaned-up functional version

### Added
- Real JS (not `alert()` buttons) — tools validate, write to shared `state`, render JSON + CSV
- One source of truth — all tools read/write one `state` object
- Validation: ISBN-13 checksum, OCLC format, region / TV checks, scalper (>3× official), bootleg seller list
- Stop rules enforced in code: Kanopy hit → stop, `validate_buy=false` → buy blocked, PPR auto-required for Classroom/Public
- One edition = one record (`title-1a` / `title-1b`)
- Batch mode: same `batch_id` reused across titles
- Export: Copy JSON, Download JSON, Download CSV, Save to browser, Import JSON, Re-check
- Cleaner UI: collapsible tools, status badges, no repeated boilerplate

### Fixed
- Fixed inconsistencies in Kanopy / Hoopla / Library examples
- Fixed Y/N → `true/false` conversion

---

## [4.0.0] — Original — HTML as Tool Library

### Added
- **Tool Library v4.0 — Title Research Tools** (`index.html`)
- 12 tools as embedded HTML sections, each with `<!-- TOOL: ... -->` comment for LLM:
    1. `identify_title` — Director / Year / Runtime, cross-checked IMDb / TMDB / WorldCat
    2. `get_identifiers` — ISBN-13 / OCLC / UPC, one edition per call
    3. `check_kanopy` — Free via Kanopy, read-only, never press Play
    4. `check_hoopla` — Free via Hoopla, read-only, never press Borrow
    5. `check_local_streaming` — Local / Broadcaster / Archive / iPlayer, with Archive=Personal-only, iPlayer=UK-only rules
    6. `check_library_holdings` — Public / National / University catalogs via OCLC
    7. `request_ill` — ILL email generator, cost / time / loan tracking
    8. `check_rent_buy` — Rent / Buy Digital / Free Ads / Official YouTube only
    9. `validate_buy` — Validator: Region / TV / Bootleg / Scalper / Educational / DIFFERENT_PACK / NO_PLAYER / NO_RETURN
    10. `check_ppr` — Public Performance Rights, required for Classroom / Public
    11. `suggest_alternative` — 2 different films, same topic, if Don't Buy
    12. `export_save` — Save / Export / Import / Re-check, JSON + CSV + SELF-CHECK
- Chain + stop rules in `<head>` instructions (20 lines)
- Tool Index (12 lines) for LLM to read only tools it needs
- Worked example: full chain for *Helvetica* (Gary Hustwit, 2007, 80 min, DVD, Goal=Own) → Result=Bought
- Built-in profile: Sheridan, WY, USA | Sheridan County Public Library | DVD Region 1 | Blu-ray Region A | NTSC | USD | ILL $0, 3–10 days, 2–3 weeks
- JSON Schema (`llm-schema`) + `LLM-EXPORT-JSON` block as single source of truth
- Tests: `PUSH` (Fredrik Gertten, 2019, not “Push 2009”), `Streetwise` (Martin Bell, 1984, not 1985)

### Known limitations in v4.0 (fixed in v4.1+)
- Buttons were `alert()` placeholders — no real JS
- Tool logic duplicated in HTML + prose + (missing) JS
- No batch table, no overrides, no presets, no sharing, no live lookups

---

## [3.2.0] — Previous generation

### Changed
- Single form, ~400 lines, LLM fills all fields
- Superseded by v4.0 tool-library approach (12 tools, ~250 lines, LLM calls 3–9 tools per title)

---

## Versioning

- `index.html`: `data-form-version="4.6"`, `state.version = "4.6"`
- `CHANGELOG.md`: this file
- Presets: `preset-spec` version is tied to `index.html` version

## File layout (recommended)
```

/index.html                  # v4.6 — the tool library (this file)
/CHANGELOG.md                # this file
/presets/
  preset-sheridan-own.json
  preset-classroom-teach.json
  preset-public-screening.json

```

## How to test a new version

1. Open `index.html` → apply **Sheridan — Own** preset
2. Add 2 titles → set one Kanopy override to `Y` → Run Tool 3 for ALL Titles → one should STOP, one should continue
3. Change Buy Price to `189.99` → Run Tool 9 → should BLOCK with `SCALPER`
4. Export a preset → open its share link in a new tab → preset should auto-load as `★`
5. Run Tool 12 → SELF-CHECK should Pass, JSON should have `titles[]` + `overrides`
```
