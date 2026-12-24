
###  Adds

- **Built-in presets** (stored as data, not hardcoded JS per preset)
    - `Sheridan — Own (default)` — your normal flow: Kanopy/Hoopla/Library = N, Goal = Own, Buy Region 1 / NTSC
    - `Sheridan — Watch Once` — Rent-first, skip Buy validation
    - `Classroom / Teach` — PPR required, Archive = blocked, Goal = Teach
    - `Public Screening` — PPR required, no Archive, no Rent
    - `Library Only — No Buy` — Library/ILL only, Buy blocked
    - `Free Streaming Only` — Kanopy/Hoopla/Local only, stop on first hit
- **Custom presets:** save your current overrides + profile as a named preset, stored in browser
- **Preset preview:** shows exactly what it will set *before* you apply it
- **One-click apply:** sets profile (Use/Goal/Region/TV) + per-title overrides for *all* titles in the batch
- **Presets are in the DOM** — LLM can read them from a `<script type="application/json">` block, JS just interprets them

### 1. Add the presets spec (LLM-readable, JS-parsed)

Put this right before your `<script>` tag:

```html
<script id="preset-spec" type="application/json">
{
  "presets": [
    {
      "id": "sheridan-own",
      "label": "Sheridan — Own (default)",
      "desc": "Your normal flow. Check free → library → ILL → validate buy. Region 1 / NTSC.",
      "profile": {"use":"Personal","goal":"Own","dvd_region":"1","bluray_region":"A","tv_system":"NTSC","city":"Sheridan, WY, USA"},
      "overrides": {
        "check_kanopy": {"found": false, "language_match": false},
        "check_hoopla": {"found": false, "language_match": false},
        "check_library_holdings": {"public_found": false}
      },
      "skip_tools": [],
      "note": "Leave overrides blank in real use — these N values are just starting points. Change the exceptions per row."
    },
    {
      "id": "watch-once",
      "label": "Watch Once — Rent First",
      "desc": "Don't buy. Rent / free only. Skip validate_buy unless you change Goal to Own.",
      "profile": {"use":"Personal","goal":"Watch once"},
      "overrides": {
        "check_kanopy": {"found": false, "language_match": false},
        "check_hoopla": {"found": false, "language_match": false},
        "check_library_holdings": {"public_found": false}
      },
      "skip_tools": ["validate_buy"],
      "note": "If Rent found, STOP at check_rent_buy → export_save."
    },
    {
      "id": "classroom-teach",
      "label": "Classroom / Teach",
      "desc": "PPR required. Archive.org blocked. Goal = Teach.",
      "profile": {"use":"Classroom","goal":"Teach"},
      "overrides": {
        "check_kanopy": {"found": false, "language_match": false},
        "check_hoopla": {"found": false, "language_match": false},
        "check_local_streaming": {"found": false, "found_where": "NOT_FOUND"},
        "check_library_holdings": {"public_found": false}
      },
      "skip_tools": [],
      "require_tools": ["check_ppr"],
      "note": "If Use=Classroom, check_ppr MUST run. Do NOT show Archive.org file in class."
    },
    {
      "id": "public-screening",
      "label": "Public Screening",
      "desc": "PPR required. No Archive, no Rent. Buy or PPR only.",
      "profile": {"use":"Public","goal":"Teach"},
      "overrides": {
        "check_kanopy": {"found": false, "language_match": false},
        "check_hoopla": {"found": false, "language_match": false},
        "check_local_streaming": {"found": false, "found_where": "NOT_FOUND"},
        "check_library_holdings": {"public_found": false}
      },
      "skip_tools": ["check_rent_buy"],
      "require_tools": ["check_ppr"],
      "note": "Public use needs PPR or a licensed screening copy. Rent does not grant PPR."
    },
    {
      "id": "library-only",
      "label": "Library Only — No Buy",
      "desc": "Library / ILL only. Never call validate_buy.",
      "profile": {"use":"Personal","goal":"Watch once"},
      "overrides": {
        "check_kanopy": {"found": false, "language_match": false},
        "check_hoopla": {"found": false, "language_match": false}
      },
      "skip_tools": ["check_rent_buy", "validate_buy", "check_ppr"],
      "note": "If library not found → request_ill → export_save with Result=ILL Requested."
    },
    {
      "id": "free-only",
      "label": "Free Streaming Only",
      "desc": "Kanopy / Hoopla / Local only. Stop on first hit. No library, no ILL, no buy.",
      "profile": {"use":"Personal","goal":"Watch once"},
      "overrides": {},
      "skip_tools": ["check_library_holdings", "request_ill", "check_rent_buy", "validate_buy", "check_ppr", "suggest_alternative"],
      "note": "If nothing free → export_save with Result=Not Found."
    }
  ]
}
</script>
```

### 2. Add the Presets UI

Add this section right **above** the Batch section:

```html
<!-- PRESETS — v4.5 -->
<section class="tool" id="presetBox">
  <h2>Presets <span class="badge" id="activePresetBadge">No preset</span></h2>
  <p class="help">Pick a preset → preview what it will set → Apply. It sets Profile + overrides for <b>all</b> titles. Then tweak exceptions per row in the Batch table.</p>

  <div class="row">
    <div>
      <label for="presetSelect">Built-in / saved preset</label>
      <select id="presetSelect"></select>
    </div>
    <div>
      <label for="presetName">Save current setup as custom preset</label>
      <input id="presetName" placeholder="e.g. Sheridan — Helvetica batch">
    </div>
  </div>

  <div class="actions">
    <button class="primary" onclick="applyPreset()">Apply Preset to ALL Titles</button>
    <button onclick="saveCustomPreset()">Save Current as Custom Preset</button>
    <button onclick="deleteCustomPreset()">Delete Selected Custom Preset</button>
    <button onclick="clearPreset()">Clear Preset (keep titles)</button>
  </div>

  <label>Preset preview — what will be set</label>
  <pre id="presetPreview" aria-live="polite">Select a preset to preview.</pre>
  <div id="presetLog" class="help" style="white-space:pre-wrap"></div>
</section>
```

Add this CSS:

```css
/* v4.5 presets */
#presetPreview{background:#f6f6f6;border:1px solid #ddd;padding:10px;border-radius:6px;font-size:12px;white-space:pre-wrap}
#presetBox .preset-active{outline:2px solid #111}
```

### 3. Add the preset engine JS

Append this inside your existing `<script>`, after the batch code:

```js
/* ---------- v4.5: Presets — parsed from #preset-spec + localStorage ---------- */
const PRESET_KEY = 'tool-library-presets-4-5';
function loadPresetSpec(){
  try{ return JSON.parse(document.getElementById('preset-spec').textContent); }
  catch(e){ return {presets:[]}; }
}
function loadCustomPresets(){
  try{ return JSON.parse(localStorage.getItem(PRESET_KEY)) || []; }
  catch{ return []; }
}
function allPresets(){
  return [...loadPresetSpec().presets, ...loadCustomPresets().map(p=>({...p, _custom:true}))];
}
function renderPresetSelect(){
  const sel = $('presetSelect'); if(!sel) return;
  const presets = allPresets();
  sel.innerHTML = presets.map(p =>
    `<option value="${p.id}">${p._custom ? '★ ' : ''}${p.label}${p._custom ? ' (custom)' : ''}</option>`
  ).join('');
  renderPresetPreview();
}
function getSelectedPreset(){
  return allPresets().find(p => p.id === $('presetSelect').value);
}
function renderPresetPreview(){
  const p = getSelectedPreset(); if(!p){ $('presetPreview').textContent='No preset.'; return; }
  const lines = [];
  lines.push(`${p.label}${p._custom?' (custom)':''}`);
  lines.push(p.desc||'');
  lines.push('');
  lines.push('Profile to set:');
  lines.push(JSON.stringify(p.profile||{}, null, 2));
  lines.push('');
  lines.push('Overrides to set for ALL titles:');
  lines.push(JSON.stringify(p.overrides||{}, null, 2));
  if(p.skip_tools?.length) lines.push(`\nSkip tools in batch chain: ${p.skip_tools.join(', ')}`);
  if(p.require_tools?.length) lines.push(`Require tools: ${p.require_tools.join(', ')}`);
  if(p.note) lines.push(`\nNote: ${p.note}`);
  $('presetPreview').textContent = lines.join('\n');
}

function applyPreset(){
  const p = getSelectedPreset(); if(!p) return alert('No preset selected.');
  if(!confirm(`Apply preset "${p.label}"?\n\nThis sets Profile + overrides for ALL ${state.titles.length} title(s). You can still tweak per-row exceptions after.`)) return;

  // 1. Profile — from preset, written back into the form fields
  if(p.profile){
    state.profile = {...state.profile, ...p.profile};
    document.querySelectorAll('[data-profile-field]').forEach(el=>{
      if(p.profile[el.dataset.profileField] != null) el.value = p.profile[el.dataset.profileField];
    });
    state.batch_id = state.profile.batch_id || state.batch_id;
  }

  // 2. Overrides — for ALL titles, deep-merge (preset wins, existing per-row tweaks kept unless preset sets same key)
  state.titles.forEach(t=>{
    t.overrides = t.overrides || {};
    for(const [tool, fields] of Object.entries(p.overrides||{})){
      t.overrides[tool] = {...(t.overrides[tool]||{}), ...structuredClone(fields)};
    }
    // Reset status so batch chain re-runs cleanly
    t._status = 'idle'; delete t._where;
  });

  // 3. Remember active preset + skip list for batch chain
  state.active_preset = p.id;
  state.preset_skip_tools = p.skip_tools || [];
  state.preset_require_tools = p.require_tools || [];

  $('activePresetBadge').textContent = `Active: ${p.label}`;
  $('presetLog').textContent = `Applied "${p.label}" to ${state.titles.length} title(s).\n` +
    `Profile: ${JSON.stringify(p.profile||{})}\n` +
    `Overrides: ${JSON.stringify(p.overrides||{})}\n` +
    (p.skip_tools?.length ? `Skipped in batch chain: ${p.skip_tools.join(', ')}\n` : '') +
    `Now tweak exceptions per row, then Run Full Chain.`;
  persist(); renderBatch(); syncFormFromTitle(); renderExport();
}

function saveCustomPreset(){
  const name = $('presetName').value.trim();
  if(!name) return alert('Enter a name for the custom preset first.');
  // Capture current profile + current selected title's overrides as the template
  const custom = {
    id: 'custom-' + Date.now(),
    label: name,
    desc: `Saved from current setup on ${today()}.`,
    profile: {...collectProfile()},
    overrides: structuredClone(currentTitle().overrides || {}),
    skip_tools: [...(state.preset_skip_tools||[])],
    require_tools: [...(state.preset_require_tools||[])],
    note: 'Custom preset — saved in this browser.',
    _custom: true
  };
  const list = loadCustomPresets();
  list.push(custom);
  localStorage.setItem(PRESET_KEY, JSON.stringify(list));
  $('presetSelect').value = custom.id;
  renderPresetSelect();
  $('presetSelect').value = custom.id;
  renderPresetPreview();
  $('presetLog').textContent = `Saved custom preset "${name}". It will appear with ★ in the list.`;
}
function deleteCustomPreset(){
  const p = getSelectedPreset(); if(!p) return;
  if(!p._custom) return alert('Built-in presets cannot be deleted. Save a custom copy if you want to edit it.');
  if(!confirm(`Delete custom preset "${p.label}"?`)) return;
  const list = loadCustomPresets().filter(x => x.id !== p.id);
  localStorage.setItem(PRESET_KEY, JSON.stringify(list));
  renderPresetSelect();
  $('presetLog').textContent = `Deleted "${p.label}".`;
}
function clearPreset(){
  state.active_preset = null; state.preset_skip_tools = []; state.preset_require_tools = [];
  state.titles.forEach(t => delete t.overrides);
  $('activePresetBadge').textContent = 'No preset';
  $('presetLog').textContent = 'Preset cleared. Overrides cleared for all titles. Titles kept.';
  persist(); renderBatch(); renderExport();
}

// Make batch chain respect preset skip / require lists
const _origRunBatchChain = runBatchChain;
runBatchChain = function(){
  const skip = new Set(state.preset_skip_tools || []);
  const chain = TOOLS.filter(t => t.id !== 'export_save' && !skip.has(t.id)).map(t => t.id);
  const requireList = state.preset_require_tools || [];
  for(const id of chain){
    state.titles.forEach((t,i)=>{ if(t._status!=='stopped' && t._status!=='blocked') runToolForTitle(id, i, {useOverrides:true}); });
  }
  // Force required tools even if STOP would have skipped them (e.g. PPR for Classroom)
  for(const id of requireList){
    if(skip.has(id)) continue;
    state.titles.forEach((t,i)=>{ if(t._status!=='blocked') runToolForTitle(id, i, {useOverrides:true}); });
  }
  runBatchTool('export_save');
  $('batchLog').textContent += `\n\nPreset: ${state.active_preset||'none'} · Skipped: ${[...skip].join(', ')||'none'} · Required: ${requireList.join(', ')||'none'}`;
};

// Wire preset select + init
$('presetSelect')?.addEventListener('change', renderPresetPreview);
renderPresetSelect();
if(state.active_preset) $('activePresetBadge').textContent = `Active: ${state.active_preset}`;
```

### How it fits with v4.4 overrides

| Layer | Who wins? |
| --- | --- |
| 1. Form values | Lowest — default |
| 2. Preset overrides | Middle — applied to all titles |
| 3. Per-row override in batch table | Highest — your exception for that one title |

Example:

1. Apply **Sheridan — Own** → all titles get Kanopy = N, Hoopla = N, Library = N
2. Row 2 (`PUSH`) → change Kanopy Found? to `Y`, Lang? to `Y` in the table
3. **Run Full Chain for ALL Titles** → `PUSH` stops at Kanopy, others continue to Library / ILL / Buy
4. Apply **Classroom / Teach** → Use becomes `Classroom`, Goal becomes `Teach`, `check_ppr` becomes required, Archive blocked — without re-typing anything

### Try it

1. Add 2 titles → select **Sheridan — Own** → **Apply Preset to ALL Titles**
2. Check the Batch table — Kanopy / Hoopla / Library overrides are now `N` for both rows
3. Change one row's Kanopy to `Y` → **Run Full Chain** → that row stops, the other continues
4. Set Use = `Classroom`, Goal = `Teach`, tweak a Buy Price → **Save Current as Custom Preset** → name it `My Classroom Batch` → it appears as `★ My Classroom Batch`
5. Next batch: pick that preset → **Apply** → you're back in one click
EG — **preset sharing** (Export Preset as JSON / Import Preset JSON, so you can send a preset to someone else or keep it in the repo alongside the HTML)
