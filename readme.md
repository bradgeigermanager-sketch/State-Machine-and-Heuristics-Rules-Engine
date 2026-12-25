```markdown
# Tool Library — Title Research Tools

> Find a film. Check free → library → ILL → rent → buy. Validate before you buy. Save the result as JSON.

**One file:** `index.html` (v4.6) — open it in a browser, no server, no install, no login.
**One record:** JSON in Tool 12 is the source of truth. Prose is explanation, JSON is saved.

---

## Quick start (30 seconds)

### Human

1. Open `index.html`
2. **Presets** → select **Sheridan — Own** → **Apply Preset to ALL Titles**
3. **Batch** → **+ Add Title** → type Title / Director / Year (or click a row to edit it below)
4. Run tools top-to-bottom, or click **Run Full Chain for ALL Titles**
5. **Tool 12: export_save** → check **SELF-CHECK** → **Download JSON** / **Download CSV**

### LLM

Read the instructions in `<head>`, then call tools in chain order:
```

identify_title -> get_identifiers -> check_kanopy -> check_hoopla
-> check_local_streaming -> check_library_holdings -> request_ill
-> check_rent_buy -> validate_buy -> check_ppr -> suggest_alternative -> export_save

````

- Each tool is a `<section data-tool="...">`. Read its `<!-- TOOL: ... -->` comment for `INPUT / OUTPUT / VALIDATE / STOP / NEXT / LOOKUP`.
- **STOP** if Kanopy / Hoopla `found=true AND language_match=true` → `export_save`.
- **STOP** if Library `public_found=true AND goal != Own` → `export_save`.
- **STOP** if `validate_buy valid=false` → do NOT buy → `suggest_alternative`.
- One Tool Call = One Edition. DVD = `title-1a`, Blu-ray = `title-1b`.
- Never guess. Use `null` / `NOT_FOUND`. Never invent ISBN / OCLC / price.
- Before “Done”, call `export_save` and output **JSON + SELF-CHECK**.

---

## What it does

| Step | Tool | What it checks |
|---|---|---|
| 1 | `identify_title` | Director / Year / Runtime, cross-checked IMDb / TMDB / WorldCat |
| 2 | `get_identifiers` | ISBN-13 / OCLC / UPC — one edition per call |
| 3 | `check_kanopy` | Free via Kanopy — read-only, never press Play (uses a ticket) |
| 4 | `check_hoopla` | Free via Hoopla — read-only, never press Borrow (uses a credit) |
| 5 | `check_local_streaming` | Local / Broadcaster / Archive / iPlayer — Archive = Personal only, iPlayer = UK only, no VPN |
| 6 | `check_library_holdings` | Public / National / University via OCLC — Call # = shelf, OCLC = identity |
| 7 | `request_ill` | ILL email, cost / time / loan — ILL = borrow, Acquisitions = purchase |
| 8 | `check_rent_buy` | Rent / Buy Digital / Free Ads / Official YouTube only |
| 9 | `validate_buy` | **Must pass before buy:** Region / TV / Bootleg / Scalper (>3× official) / Educational / DIFFERENT_PACK / NO_PLAYER / NO_RETURN |
| 10 | `check_ppr` | Public Performance Rights — required for Classroom / Public |
| 11 | `suggest_alternative` | 2 *different* films, same topic, if Don't Buy |
| 12 | `export_save` | Save / Export / Import / Re-check — JSON + CSV + SELF-CHECK |

**Worked example built in:** *Helvetica* — Gary Hustwit, 2007, 80 min, DVD, ISBN `978-1-68143-838-2`, OCLC `86087398`, Goal = Own → Result = `Bought`, $16.95.

**Built-in profile:** Sheridan, WY, USA | Sheridan County Public Library | DVD Region 1 | Blu-ray Region A | NTSC | USD | ILL $0, 3–10 days, 2–3 weeks.

---

## Batch, overrides, presets

### Batch table

- One row = one edition. Click a row to edit it in the tools below.
- **Run Selected Tool for ALL Titles** — same tool, same `batch_id`, one batch run.
- **Run Full Chain for ALL Titles** — respects STOP per title (e.g. Kanopy finds Title 2 → Title 2 stops, others continue).
- Re-check re-runs only Kanopy / Library / Rent-Buy — reuses `identify_title` + `get_identifiers`.

### Per-title overrides

Each row has its own overrides: Kanopy Found? / Lang?, Hoopla Found? / Lang?, Library Public?, Rent Price, Buy Price / Region.

Priority: **override → form → title field**

- Blank override = use form value.
- **Bulk fill** sets an override for ALL titles, then tweak the exceptions per row.
- Overrides are saved in JSON (`title.overrides`) and in CSV Notes.
- Single-title Run uses the form only; batch runs use overrides.

### Presets

Presets set **Profile + overrides for ALL titles** in one click. Then tweak exceptions per row.

Built-ins (in `<script id="preset-spec">`):

| Preset | Use / Goal | Skips | Requires |
|---|---|---|---|
| Sheridan — Own (default) | Personal / Own | — | — |
| Watch Once — Rent First | Personal / Watch once | `validate_buy` | — |
| Classroom / Teach | Classroom / Teach | — | `check_ppr` |
| Public Screening | Public / Teach | `check_rent_buy` | `check_ppr` |
| Library Only — No Buy | Personal / Watch once | Rent / Buy / PPR | — |
| Free Streaming Only | Personal / Watch once | Library / ILL / Rent / Buy / PPR / Alternative | — |

**Custom presets:** set up Profile + overrides → enter a name → **Save Current as Custom Preset** → appears as `★` in the list, saved in browser.

---

## Preset sharing

Presets are portable. No server, no account.

| Action | How |
|---|---|
| Export JSON | Select preset → **Export Selected Preset — Copy JSON** |
| Download file | **Download Preset .json** → `preset-<id>.json` |
| Share link | **Make Share Link** → **Copy Share Link** → send it |
| Open share link | Page auto-decodes `#preset=<base64url(JSON)>`, validates, saves as `★` custom preset |
| Import JSON | Paste JSON into **Import preset JSON** → **Import Preset JSON** |
| Import from link | Paste a share link → **Import from Share Link** |

Preset JSON shape:

```json
{
  "id": "my-preset",
  "label": "My Preset",
  "desc": "What this preset is for.",
  "profile": {"use": "Personal", "goal": "Own", "dvd_region": "1", "bluray_region": "A", "tv_system": "NTSC"},
  "overrides": {
    "check_kanopy": {"found": false, "language_match": false},
    "check_hoopla": {"found": false, "language_match": false},
    "check_library_holdings": {"public_found": false}
  },
  "skip_tools": ["validate_buy"],
  "require_tools": ["check_ppr"],
  "note": "Optional note."
}
````

Invalid presets are rejected with a reason (missing `id` / `label`, unknown tool in `overrides`, unknown `profile` key, bad `skip_tools` / `require_tools`).

---

## Live lookup links

Each tool shows read-only search links, generated from the current title's fields (`title_original`, `director`, `year`, `isbn13`, `oclc`). They update live as you type.

Sources: IMDb, TMDB, WorldCat, Open Library, ISBN Search, Kanopy, Hoopla, Archive.org, JustWatch, Reelgood, YouTube (official search), Swank, Criterion PPR, Kino Lorber PPR, Retailer / Publisher.

> **Do NOT** press Play on Kanopy or Borrow on Hoopla to “preview” — that uses a ticket / credit. Read the page only.

---

## Export

Tool 12 is the record. Always run it before “Done”.

- **JSON** — single source of truth: `state = {version, profile, titles[], tool_calls[], batch_id, active_preset, ...}`
- **CSV** — one row per title: Title, Director, Year, Runtime, Version, Language, ISBN13, OCLC, Result, Price, Total, Where Found, Checked Date, Re-check Date, Notes
- **SELF-CHECK** — checks *each* title: Director + Year + Runtime, ISBN-13 valid, OCLC present, Result set, `validate_buy` before Bought, PPR if Classroom/Public
- **Copy JSON / Download JSON / Download CSV / Print / PDF**
- **Import JSON** — paste a previous export → restores Profile + titles + tool calls
- Saved automatically in browser (`localStorage`) — reload keeps your work. **Reset All** clears it.

---

## How to add a tool (for contributors)

The DOM is the spec. JS derives everything from it — no hardcoded tool names.

Add one section:

```html
<section class="tool" data-tool="my_new_tool" data-chain-order="13">
  <!--
  TOOL: my_new_tool
  INPUT: field_a, field_b
  OUTPUT: field_a, field_b, error
  VALIDATE: MY_VALIDATOR_CODE
  STOP: field_a=true
  LOOKUP: tmdb, worldcat
  NEXT: export_save
  -->
  <input name="field_a" data-type="bool">
  <input name="field_b" data-type="text">
  <div class="lookups" data-lookups></div>
  <button data-run>Run Tool</button>
</section>
```

Rules:

- `section[data-tool]` = one tool, `data-chain-order` = order in chain
- `<!-- TOOL: -->` comment = machine-readable spec: `INPUT / OUTPUT / VALIDATE / STOP / BLOCK-IF-INVALID / NEXT / LOOKUP / DO-NOT`
- `input/select/textarea[name]` = field, `data-type="bool|number|text|url"` = coercion (`Y/N → true/false`)
- `data-bind="title_original"` = two-way sync with batch table (for title fields only)
- `VALIDATE:` codes must exist in the `VALIDATORS` registry in `<script>` — add a new validator there if you add a new code
- `STOP:` format: `key=true AND key2=false` — generic evaluator parses it
- `LOOKUP:` keys must exist in `LOOKUPS` builders — add a new builder if you add a new source

### How to add a preset

Add one object to `<script id="preset-spec">`:

```json
{
  "id": "my-preset",
  "label": "My Preset",
  "desc": "What it is for.",
  "profile": {"use": "Personal", "goal": "Own"},
  "overrides": {"check_kanopy": {"found": false}},
  "skip_tools": [],
  "require_tools": []
}
```

Or export any preset as JSON and save it as `/presets/preset-my-preset.json`.

---

## File layout

```
/index.html                  # v4.6 — the tool library
/README.md                   # this file
/CHANGELOG.md                # v4.0 → v4.6 history
/presets/
  preset-sheridan-own.json
  preset-classroom-teach.json
  preset-public-screening.json
```

## Tests to try

1. Apply **Sheridan — Own** → Batch table shows Kanopy / Hoopla / Library = `N`
2. Add `PUSH` → set its Kanopy override to `Y` / Lang `Y` → Run Tool 3 for ALL → `PUSH` STOPs, others continue
3. Change Buy Price to `189.99` → Run Tool 9 → should BLOCK with `SCALPER`
4. Export a preset → open its share link in a new tab → preset auto-loads as `★`
5. Run Tool 12 → SELF-CHECK Pass, JSON has `titles[]` + `overrides`, CSV has one row per title

## License / Use

Personal use. No data leaves your browser except the links you click and the share link you send (which contains only the preset JSON you chose to share).

```
