```markdown
# HTML Tools for LLMs — Generalized Overview

> One HTML file = a tool library an LLM can read, call, and save from.
> The HTML is the spec. The JS is a generic interpreter. The JSON is the record.

This README is the pattern behind `index.html` (Title Research Tools v4.6).
Copy this pattern for any domain: research, checklists, ordering, triage, auditing, etc.

---

## 1. The core idea

| Layer | What it is | Who reads it |
|---|---|---|
| **HTML sections** | Embedded tool definitions | Human + LLM + JS |
| **`<!-- TOOL: ... -->` comments** | Machine-readable spec per tool | LLM + JS |
| **Generic JS engine** | Parses DOM → runs any tool | Browser |
| **JSON export** | Single source of truth | Human + LLM + storage |
| **Presets** | Reusable starting configs | Human + LLM |
| **Batch table** | Multi-item runs | Human + LLM |

**Rule:** Define a tool **once**, in HTML. Never duplicate it in JS, prose, and JSON.
```

HTML section (spec)
  ↓  JS parses on load
Tool registry
  ↓  JS runs generically
State (JSON)
  ↓  Tool 12 / export_save
Saved JSON + SELF-CHECK

```

---

## 2. File structure
```

index.html
├── <head>
│   ├── LLM-TOOL-LIBRARY-INSTRUCTIONS (HTML comment, read first)
│   ├── <script id="preset-spec" type="application/json"> (optional presets)
│   └── <style>
├── <body>
│   ├── #chainBar (sticky: current tool, next, export)
│   ├── Profile section (optional, parsed from DOM)
│   ├── Presets section (optional)
│   ├── Batch table (optional, for multi-item)
│   ├── <section data-tool="..."> × N (the tools)
│   ├── <section data-tool="export_save"> (always last)
│   └── <script> (generic engine — no hardcoded tool names)

````

---

## 3. The 5 rules for LLM-readable HTML tools

### Rule 1 — One section = one tool

```html
<section class="tool" data-tool="check_kanopy" data-chain-order="3">
  <!-- TOOL: ... -->
  <!-- inputs -->
  <!-- lookups -->
  <button data-run>Run Tool 3</button>
</section>
````

- `data-tool="..."` — tool id, kebab / snake_case, stable. This is the name the LLM calls.
- `data-chain-order="3"` — order in the chain. JS sorts by this.
- `data-run` on the button — JS wires it generically. No `onclick="runTool('...')"` per tool.

### Rule 2 — The comment IS the spec

Every tool section contains **one** `<!-- TOOL: ... -->` comment. LLM and JS read the *same* lines.

```html
<!--
TOOL: check_kanopy
INPUT: found, language_match, tickets_left, url
OUTPUT: found, language_match, tickets_left, url
VALIDATE: REQUIRED
STOP: found=true AND language_match=true
BLOCK-IF-INVALID: false
LOOKUP: kanopy
DO-NOT: Do NOT press Play. Play uses a ticket. Read page only.
NEXT: check_hoopla
EXAMPLE: check_kanopy("PUSH", "EN") -> {found:true, language_match:true} -> STOP, export_save
TEST: check_kanopy("Helvetica") -> {found:false}
-->
```

| Key | Meaning | Required? |
| --- | --- | --- |
| `TOOL:` | Tool id, must match `data-tool` | Yes |
| `INPUT:` | Comma-separated field names the tool needs | Yes |
| `OUTPUT:` | Comma-separated field names the tool produces | Yes |
| `VALIDATE:` | Comma-separated validator codes (see §6) | If validation needed |
| `STOP:` | Stop rule, e.g. `found=true AND language_match=true` | If tool can end the chain |
| `BLOCK-IF-INVALID:` | `true` / `false` — if validators fail, block the chain | If validator tool |
| `LOOKUP:` | Comma-separated lookup keys (see §7) | If external searches help |
| `DO-NOT:` | Hard prohibitions — LLM must obey, JS must not do it either | Always for dangerous actions |
| `NEXT:` | Next tool id, or `(end)` | Yes |
| `EXAMPLE:` | One worked example, with real values | Strongly recommended |
| `TEST:` | One edge / disambiguation test | Strongly recommended |
| `FALLBACK:` | What to try if primary source fails, e.g. `imdb -> tmdb -> worldcat` | If fallbacks exist |

**Comment style rules:**

- One key per line, `KEY: value`
- Lists are comma-separated, no brackets, no quotes
- `STOP:` is always `key=value AND key2=value` — never prose, never `OR`
- `VALIDATE:` codes are `UPPER_SNAKE_CASE`, must exist in the JS validator registry
- Keep comments short. LLM reads *all* of them — brevity is a feature.
- Never put secrets, passwords, or personal data in comments.

### Rule 3 — Inputs are fields, not prose

```html
<input name="found" data-type="bool" value="N">
<input name="isbn13" data-type="text" value="978-...">
<input name="price" data-type="number" type="number" step="0.01" value="16.95">
<select name="format" data-type="text"><option>DVD</option><option>Blu-ray</option></select>
<textarea name="email_text" rows="3"></textarea>
```

| Attribute | Meaning |
| --- | --- |
| `name="..."` | Field key — must match a name in `INPUT:` / `OUTPUT:` |
| `data-type="bool"` | Coerce `Y/N`, `true/false` → `true/false` in JSON |
| `data-type="number"` | Coerce string → number, `""` → `null` |
| `data-type="text"` | Trim whitespace |
| `data-type="url"` | Trim, keep as string |
| `data-bind="title_original"` | Two-way sync with batch table (for item fields only) |
| `readonly` | Computed output — JS writes it, human does not type it |

**Coercion happens in ONE place** (`coerce()` in JS). HTML uses `Y/N`, JSON uses `true/false`. Never convert in 12 places.

### Rule 4 — Chain + stop + block are data, not code

```html
<!-- In <head>, as an HTML comment the LLM reads first: -->
<!--
LLM-TOOL-LIBRARY-INSTRUCTIONS:
1. This file is a TOOL LIBRARY, not a form. Call tools in chain order.
2. Each <section data-tool> is one tool. Read its <!-- TOOL: --> comment.
3. Chain: tool_a -> tool_b -> tool_c -> export_save
4. STOP if ...
5. STOP if ...
6. One Tool Call = One Item / One Edition.
7. Never guess. Use null / NOT_FOUND. Never invent IDs / prices.
8. JSON in export_save is single source of truth.
9. Before "Done", call export_save and output JSON + SELF-CHECK.
-->
```

JS must:

- Build the chain from `data-chain-order` + `NEXT:` — never hardcode `if(tool==="...")`
- Evaluate `STOP:` generically — `key=value AND key2=value`
- Enforce `BLOCK-IF-INVALID: true` generically — if validators fail, block
- Show “Next: …” and highlight the next section

### Rule 5 — JSON is the record, prose is explanation

- Always end with an `export_save` tool: `result, json, csv, self_check`
- `SELF-CHECK` is a list of `✓ / ✗` checks, one per item, derived from state — not hand-written prose
- Human output = JSON + SELF-CHECK. Prose can explain, but JSON is what gets saved.

---

## 4. Embedded comments — full template

### 4a. Head instructions (LLM reads first)

Put this in `<head>`, before anything else the LLM might skim past:

```html
<!--
LLM-TOOL-LIBRARY-INSTRUCTIONS (read first):
1. This file is a TOOL LIBRARY, not a form. Call tools in chain order.
2. Each <section data-tool="..."> is one tool. Read its <!-- TOOL: ... --> comment for INPUT/OUTPUT/VALIDATE/STOP/NEXT/LOOKUP.
3. Chain: identify_title -> get_identifiers -> check_kanopy -> ... -> export_save
4. STOP if [tool] [condition] -> export_save.
5. STOP if [validator] valid=false -> do NOT proceed -> suggest_alternative.
6. One Tool Call = One Item / One Edition. [Your domain rule, e.g. DVD = title-1a, Blu-ray = title-1b]
7. Never guess. Use null / NOT_FOUND. Never invent [IDs / prices / dates].
8. JSON in export_save is single source of truth. HTML Y/N -> JSON true/false.
9. Before "Done", call export_save and output JSON + SELF-CHECK.
10. [Domain-specific hard rule, e.g. "Do NOT press Play / Borrow to preview."]
-->
```

Keep it to **10 lines max**. LLM will actually read 10 lines. It will skim 50.

### 4b. Tool Index (for large libraries)

If you have >8 tools, add a 12-line index in `<head>` so the LLM reads only what it needs:

```html
<!--
TOOL INDEX (read only tools you need):
1. identify_title — find the correct item
2. get_identifiers — IDs for one edition
3. check_kanopy — free source A
...
12. export_save — save / export / import / re-check
-->
```

### 4c. Per-tool comment (the contract)

```html
<!--
TOOL: <tool_id>
INPUT: <field1>, <field2>
OUTPUT: <field1>, <field2>, error
VALIDATE: <CODE1>, <CODE2>
STOP: <field>=<value> AND <field2>=<value2>
BLOCK-IF-INVALID: true
LOOKUP: <key1>, <key2>
DO-NOT: <hard prohibition>
FALLBACK: <source1> -> <source2> -> <source3>
NEXT: <next_tool_id>
EXAMPLE: <tool>(<input>) -> {<output>} -> <what happens next>
TEST: <tool>(<tricky input>) -> {<correct output>} (NOT <common mistake>)
-->
```

Delete keys that don't apply. Don't leave `STOP:` empty — omit it.

### 4d. What NOT to put in comments

- ❌ Secrets, API keys, passwords, personal data
- ❌ Long prose explanations — put those in `<p class="help">` for humans, not in the comment
- ❌ `OR` in `STOP:` — JS evaluator only supports `AND`
- ❌ Validator codes that don't exist in JS
- ❌ Lookup keys that don't exist in JS
- ❌ Tool ids that don't match `data-tool`

---

## 5. Generic JS engine — what it must do (and must NOT do)

### Must do

1. **Parse DOM on load** → build `TOOLS[]` from `section[data-tool]` + `<!-- TOOL: -->` comment
2. **Coerce fields** in one `coerce()` — `Y/N → bool`, `"" → null`, string → number
3. **Run validators** from `VALIDATE:` via a registry — `VALIDATORS = { CODE: (data, state) => [errors] }`
4. **Evaluate STOP** generically — parse `key=value AND ...`
5. **Enforce BLOCK** generically — if `BLOCK-IF-INVALID: true` and errors, block
6. **Wire buttons** generically — `document.querySelectorAll('[data-run]')`
7. **Render export** generically — JSON + CSV + SELF-CHECK from `state`
8. **Persist** — `localStorage`, Import / Export JSON

### Must NOT do

- ❌ `if(tool === "check_kanopy") { ... } else if(tool === "check_hoopla") { ... }` — 12 branches
- ❌ Hardcode tool names, chain order, stop rules, or validator lists in JS
- ❌ Duplicate the tool definition in HTML + JS + prose
- ❌ Convert `Y/N` in 12 places
- ❌ `alert()` as the only feedback — use badges + inline errors + `aria-live`

### Minimal engine sketch

```js
// 1. Parse
const TOOLS = [...document.querySelectorAll('section[data-tool]')]
  .map(s => ({ ...parseComment(s), id: s.dataset.tool, order: +s.dataset.chainOrder, section: s, fields: parseFields(s) }))
  .sort((a,b) => a.order - b.order);

// 2. Coerce (one place)
function coerce(f, raw){
  if(f.type === 'bool') return raw === 'Y' || raw === 'true';
  if(f.type === 'number') return raw === '' ? null : +raw;
  return String(raw ?? '').trim();
}

// 3. Validate via registry
const VALIDATORS = {
  ISBN13: (data) => { /* return [errors] */ },
  REGION_MISMATCH: (data, state) => { /* return [errors] */ },
};

// 4. STOP via parser
function evalStop(rule, data){
  return rule.split(/\s+AND\s+/i).every(cl => {
    const m = cl.match(/^(\w+)\s*=\s*(true|false|[\w-]+)$/);
    return data[m[1]] === (m[2] === 'true' ? true : m[2] === 'false' ? false : m[2]);
  });
}

// 5. Generic runner (works for every tool)
function runTool(toolId){
  const tool = TOOL_BY_ID[toolId];
  const data = collect(tool); // uses coerce()
  const errors = tool.validate.flatMap(code => VALIDATORS[code]?.(data, state) ?? []);
  Object.assign(currentItem, data);
  state.tool_calls.push({tool: toolId, input: data, errors, at: today()});
  if(evalStop(tool.stop, data)) state.stopped = `${toolId}: ${tool.stop}`;
  if(tool.block && errors.length) state.stopped = `${toolId} blocked`;
  renderExport();
}
```

Add a tool = add one `<section>`. No JS edit.

---

## 6. Validators — pattern

Validators are **named, reusable, pure functions**. Tools reference them by code.

```js
const VALIDATORS = {
  // Return [] if OK, [error strings] if not. Prefix with WARNING: for non-blocking.
  REQUIRED: (data, state, tool) => { /* missing required fields */ },
  ISBN13: (data) => { /* checksum */ },
  REGION_MISMATCH: (data, state) => { /* buy_region vs profile region */ },
  SCALPER: (data) => data.price > 3 * data.official_price ? [`SCALPER: ${data.price} > 3x official`] : [],
  BOOTLEG: (data) => BLOCKLIST.includes(data.seller?.toLowerCase()) ? ['BOOTLEG'] : [],
};
```

- One validator = one rule. Reuse across tools.
- `WARNING:` prefix = warn, don't block. Everything else = block if `BLOCK-IF-INVALID: true`.
- Never put domain logic in the runner — put it in a validator.

---

## 7. Lookups — pattern

Lookups are **pure functions of item fields** → read-only search URLs.

```js
const LOOKUPS = {
  imdb:  t => ({label: 'IMDb search', url: `https://www.imdb.com/find/?q=${esc(t.title)}`}),
  worldcat: t => ({label: 'WorldCat', url: t.oclc ? `.../${esc(t.oclc)}` : `...?q=${esc(t.title)}`}),
  kanopy: t => ({label: 'Kanopy search', url: `https://www.kanopy.com/search/${esc(t.title)}`}),
};
```

- Tool's `LOOKUP:` decides which links appear.
- Links re-render on `input` — they always match the current form values.
- **Read-only only.** Never auto-click Play / Borrow / Buy / Submit. Link, don't act.

---

## 8. Batch + overrides + presets — optional layers

Add these only if you need multi-item work. Each is one layer on top of the generic engine.

### Batch

- One table, one row = one item / edition.
- `data-bind="field"` on inputs = two-way sync: batch row ↔ tool form.
- `Run Tool for ALL` = loop `runToolForTitle(tool, i)` with same `batch_id`.
- `Run Full Chain for ALL` = loop chain, skip STOPPED / BLOCKED items per-item.
- Export: JSON `items[]`, CSV one row per item, SELF-CHECK per item.

### Overrides (per-item exceptions)

- `item.overrides = { tool_id: { field: value } }`
- Batch runner priority: **override → form → item field**
- Blank override = fall back to form.
- Bulk fill sets an override for ALL items, then tweak exceptions per row.

| Layer | Wins? |
| --- | --- |
| Form values | Lowest |
| Preset overrides | Middle |
| Per-row override | Highest |

### Presets

- Presets are **data**, not code: `<script id="preset-spec" type="application/json">`
- Shape: `{id, label, desc, profile, overrides, skip_tools, require_tools, note}`
- Apply preset → sets Profile + overrides for ALL items.
- Custom presets → saved in `localStorage`, shown as `★`.
- Batch chain respects `skip_tools` (skipped) and `require_tools` (forced).

### Preset sharing

- Export: Copy JSON / Download `preset-<id>.json`
- Share link: `#preset=<base64url(JSON)>` — open link → validate → save as custom preset
- Import: Paste JSON / Paste link → validate → save
- Validation: `id` + `label` required, `overrides` keys must be valid tool ids, `profile` keys must be valid profile fields, `skip_tools` / `require_tools` must be valid tool ids.

---

## 9. Export / SELF-CHECK — pattern

`export_save` is always the last tool. It must:

```js
function doExport(){
  const checks = [];
  for(const item of state.items){
    checks.push([`${item.name}: Director + Year`, !!(item.director && item.year)]);
    checks.push([`${item.name}: Validator before Result`, !(item.result === 'Bought' && !called('validate_buy', item.id))]);
    // ... one check per rule that matters
  }
  const fail = checks.filter(c => !c[1]);
  selfcheck.textContent = (fail.length ? 'SELF-CHECK: FAIL\n' : 'SELF-CHECK: Pass\n')
    + checks.map(c => (c[1] ? '✓ ' : '✗ ') + c[0]).join('\n');
}
```

- SELF-CHECK is **derived from state**, not hand-written.
- JSON is the record. CSV is a view of JSON. Prose is explanation.

---

## 10. Checklist — before you ship a new HTML tool library

- [ ] Every tool is one `<section data-tool>` with one `<!-- TOOL: -->` comment
- [ ] `TOOL:` matches `data-tool`, `INPUT`/`OUTPUT` match `name="..."` fields
- [ ] `VALIDATE:` codes all exist in `VALIDATORS`, `LOOKUP:` keys all exist in `LOOKUPS`
- [ ] `STOP:` is `key=value AND ...` only, no `OR`, no prose
- [ ] `NEXT:` points to a real tool or `(end)`
- [ ] `DO-NOT:` covers every dangerous action (Play / Borrow / Buy / Submit / Delete)
- [ ] `EXAMPLE:` + `TEST:` with real values, including one disambiguation test
- [ ] Head instructions ≤ 10 lines, chain + stop rules + “never guess” + “JSON is record”
- [ ] No hardcoded tool names in JS — add a tool by adding a section
- [ ] `coerce()` is the only place Y/N → bool happens
- [ ] `export_save` exists, SELF-CHECK is derived, JSON + CSV export work
- [ ] Tested: happy path, one STOP path, one BLOCK path, one disambiguation test

---

## 11. Example — minimal 3-tool library (copy this)

```html
<!DOCTYPE html>
<html lang="en">
<head><meta charset="UTF-8"><title>Minimal Tool Library</title>
<!--
LLM-TOOL-LIBRARY-INSTRUCTIONS:
1. Tool library, not a form. Call tools in chain order.
2. Each <section data-tool> is one tool. Read its <!-- TOOL: --> comment.
3. Chain: identify -> check -> export_save
4. STOP if check found=true -> export_save.
5. Never guess. Use null / NOT_FOUND.
6. JSON in export_save is record. Before Done, output JSON + SELF-CHECK.
-->
</head>
<body>
<section class="tool" data-tool="identify" data-chain-order="1">
  <!--
  TOOL: identify
  INPUT: name, year
  OUTPUT: name, year, error
  NEXT: check
  EXAMPLE: identify("Helvetica") -> {name:"Helvetica", year:2007}
  -->
  <input name="name" data-type="text" value="Helvetica">
  <input name="year" data-type="number" type="number" value="2007">
  <button data-run>Run</button>
</section>

<section class="tool" data-tool="check" data-chain-order="2">
  <!--
  TOOL: check
  INPUT: found
  OUTPUT: found
  STOP: found=true
  DO-NOT: Do NOT click through. Read only.
  NEXT: export_save
  -->
  <select name="found" data-type="bool"><option value="N">N</option><option value="Y">Y</option></select>
  <button data-run>Run</button>
</section>

<section class="tool" data-tool="export_save" data-chain-order="3">
  <!--
  TOOL: export_save
  INPUT: result
  OUTPUT: json, self_check
  NEXT: (end)
  -->
  <select name="result"><option>Done</option><option>Not Found</option></select>
  <pre id="selfcheck"></pre>
  <pre id="jsonOut"></pre>
  <button data-run>Export</button>
</section>
<script>
  /* Generic engine: parse DOM -> run any tool -> export JSON. See §5. */
</script>
</body>
</html>
```

---

## 12. When NOT to use this pattern

- You need a real backend, auth, or server-side validation — HTML tools are client-side helpers, not a backend.
- You need to *act* (buy, borrow, submit, delete) automatically — this pattern is **read + record**, not auto-act. Link, don't act.
- Your tool list changes every run — this pattern is for stable, reusable tool libraries.

---

## Files in this repo

```
/index.html                         # Example: Title Research Tools v4.6 (this pattern, fully built)
/README-HTML-TOOLS-FOR-LLMS.md     # This file — generalized pattern
/README.md                          # Title Research Tools — specific README
/CHANGELOG.md                       # v4.0 → v4.6 history
/presets/preset-*.json             # Example presets
```

## License / Use

Pattern is free to reuse. No data leaves the browser except links you click and share links you send.

```
