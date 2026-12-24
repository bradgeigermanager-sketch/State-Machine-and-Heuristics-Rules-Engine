### 

- **Export preset** — Copy JSON / Download `.json` for the selected preset
- **Import preset** — Paste JSON → validates it → saves as custom preset
- **Share link** — Encodes the preset into the URL `#preset=...` — open the link and the preset is already there
- **Preset validation** — rejects bad JSON, missing `id`/`label`, unknown tool names in `overrides`, invalid `profile` keys
- **Repo-friendly** — exported JSON is the same shape as the `<script id="preset-spec">` block, so you can paste it straight into the HTML file

### 1. Add sharing UI to the Presets section

Add this inside `#presetBox`, after the existing buttons:

```html
<!-- v4.6: Preset sharing -->
<div style="border-top:1px solid #ddd;margin-top:14px;padding-top:12px">
  <h3 style="margin:0 0 6px;font-size:15px">Share this preset</h3>
  <p class="help">Export the selected preset as JSON, or make a share link. Anyone opening the link gets the preset pre-loaded.</p>

  <div class="actions">
    <button class="primary" onclick="exportPresetJSON()">Export Selected Preset — Copy JSON</button>
    <button onclick="downloadPresetJSON()">Download Preset .json</button>
    <button onclick="makeShareLink()">Make Share Link</button>
    <button onclick="copyShareLink()">Copy Share Link</button>
  </div>

  <label for="shareLinkOut">Share link</label>
  <input id="shareLinkOut" readonly placeholder="Click “Make Share Link” — link appears here">

  <label for="presetImportBox">Import preset JSON (paste, then Import)</label>
  <textarea id="presetImportBox" rows="5" placeholder='{"id":"my-preset","label":"My Preset","profile":{...},"overrides":{...}}'></textarea>
  <div class="actions">
    <button class="primary" onclick="importPresetJSON()">Import Preset JSON</button>
    <button onclick="importPresetFromLink()">Import from Share Link in box above</button>
    <button onclick="clearPresetImport()">Clear</button>
  </div>
  <div id="presetShareLog" class="help" style="white-space:pre-wrap"></div>

  <details style="margin-top:10px">
    <summary>Preset JSON format (for repo / LLM)</summary>
    <pre id="presetFormatHelp">{
  "id": "my-preset",
  "label": "My Preset",
  "desc": "What this preset is for.",
  "profile": {"use":"Personal","goal":"Own","dvd_region":"1","bluray_region":"A","tv_system":"NTSC"},
  "overrides": {
    "check_kanopy": {"found": false, "language_match": false},
    "check_hoopla": {"found": false, "language_match": false},
    "check_library_holdings": {"public_found": false}
  },
  "skip_tools": ["validate_buy"],
  "require_tools": ["check_ppr"],
  "note": "Optional note."
}</pre>
  </details>
</div>
```

Add this CSS:

```css
/* v4.6 sharing */
#shareLinkOut{background:#f6f6f6;font-size:12px}
#presetImportBox{font-family:ui-monospace,monospace;font-size:12px}
```

### 2. Add the sharing engine JS

Append this inside your existing `<script>`, after the v4.5 preset code:

```js
/* ---------- v4.6: Preset sharing — Export / Import / Share Link ---------- */

// Valid tool ids + profile keys, derived from the DOM (not hardcoded lists)
function validToolIds(){ return new Set(TOOLS.map(t=>t.id)); }
function validProfileKeys(){
  return new Set([...document.querySelectorAll('[data-profile-field]')].map(el=>el.dataset.profileField));
}

function validatePreset(p){
  const errs = [];
  if(!p || typeof p !== 'object') return ['Preset must be a JSON object.'];
  if(!p.id || typeof p.id !== 'string') errs.push('Missing "id" (string, e.g. "my-preset").');
  if(!p.label || typeof p.label !== 'string') errs.push('Missing "label" (string, e.g. "My Preset").');
  if(p.profile && typeof p.profile !== 'object') errs.push('"profile" must be an object.');
  if(p.profile){
    const valid = validProfileKeys();
    for(const k of Object.keys(p.profile)){
      if(!valid.has(k)) errs.push(`Unknown profile key: "${k}". Valid: ${[...valid].join(', ')}`);
    }
    // Light type check for known profile fields
    for(const k of ['use','goal','dvd_region','bluray_region','tv_system','city','currency']){
      if(p.profile[k] != null && typeof p.profile[k] !== 'string') errs.push(`profile.${k} must be a string.`);
    }
  }
  if(p.overrides && typeof p.overrides !== 'object') errs.push('"overrides" must be an object keyed by tool id.');
  if(p.overrides){
    const validTools = validToolIds();
    for(const [tool, fields] of Object.entries(p.overrides)){
      if(!validTools.has(tool)) errs.push(`Unknown tool in overrides: "${tool}". Valid: ${[...validTools].join(', ')}`);
      if(!fields || typeof fields !== 'object') errs.push(`overrides.${tool} must be an object.`);
    }
  }
  for(const key of ['skip_tools','require_tools']){
    if(p[key] != null){
      if(!Array.isArray(p[key])) errs.push(`"${key}" must be an array.`);
      else for(const t of p[key]) if(!validToolIds().has(t)) errs.push(`Unknown tool in ${key}: "${t}".`);
    }
  }
  return errs;
}

function cleanPreset(p){
  // Normalise: keep only known fields, add _custom flag for imported presets
  return {
    id: String(p.id).trim(),
    label: String(p.label).trim(),
    desc: p.desc || '',
    profile: p.profile || {},
    overrides: p.overrides || {},
    skip_tools: p.skip_tools || [],
    require_tools: p.require_tools || [],
    note: p.note || '',
    _custom: true
  };
}

function selectedPresetJSON(){
  const p = getSelectedPreset();
  if(!p) return null;
  const { _custom, ...rest } = p; // don't export internal flag
  return rest;
}

/* --- Export --- */
function exportPresetJSON(){
  const p = selectedPresetJSON();
  if(!p) return alert('No preset selected.');
  const json = JSON.stringify(p, null, 2);
  navigator.clipboard.writeText(json).then(
    ()=> $('presetShareLog').textContent = `Copied preset "${p.label}" JSON to clipboard.\n\nPaste it into the Import box, or into <script id="preset-spec"> in the HTML file.`,
    ()=> { $('presetImportBox').value = json; $('presetShareLog').textContent = 'Clipboard blocked — JSON placed in Import box below. Copy it from there.'; }
  );
}
function downloadPresetJSON(){
  const p = selectedPresetJSON(); if(!p) return alert('No preset selected.');
  const blob = new Blob([JSON.stringify(p, null, 2)], {type:'application/json'});
  const a = document.createElement('a');
  a.href = URL.createObjectURL(blob);
  a.download = `preset-${p.id}.json`;
  a.click();
  $('presetShareLog').textContent = `Downloaded preset-${p.id}.json`;
}

/* --- Share link: preset encoded in URL hash --- */
// Format: #preset=<base64url(JSON)>  — no server, no tracking, just the link
function encodePresetToHash(p){
  const json = JSON.stringify(p);
  // Unicode-safe base64url
  const b64 = btoa(unescape(encodeURIComponent(json)))
    .replace(/\+/g,'-').replace(/\//g,'_').replace(/=+$/,'');
  return `#preset=${b64}`;
}
function decodePresetFromHash(hash){
  const m = (hash||'').match(/#preset=([A-Za-z0-9_-]+)/);
  if(!m) return null;
  try{
    const json = decodeURIComponent(escape(atob(m[1].replace(/-/g,'+').replace(/_/g,'/'))));
    return JSON.parse(json);
  }catch(e){ return {__error: 'Could not decode preset from link: ' + e.message}; }
}
function makeShareLink(){
  const p = selectedPresetJSON(); if(!p) return alert('No preset selected.');
  const url = location.origin + location.pathname + encodePresetToHash(p);
  $('shareLinkOut').value = url;
  $('presetShareLog').textContent = `Share link made for "${p.label}".\n\nSend this link — opening it auto-loads the preset.\nLink length: ${url.length} chars.`;
  // Also update current URL without reloading, so Copy works immediately
  history.replaceState(null, '', encodePresetToHash(p));
}
function copyShareLink(){
  if(!$('shareLinkOut').value) makeShareLink();
  navigator.clipboard.writeText($('shareLinkOut').value).then(
    ()=> $('presetShareLog').textContent = 'Share link copied ✓',
    ()=> alert('Copy blocked — select the link in the box and copy manually.')
  );
}

/* --- Import --- */
function importPresetJSON(){
  const raw = $('presetImportBox').value.trim();
  if(!raw) return alert('Paste preset JSON into the Import box first.');
  let p;
  try{ p = JSON.parse(raw); }catch(e){ return alert('Invalid JSON: ' + e.message); }
  const errs = validatePreset(p);
  if(errs.length) return alert('Preset invalid:\n\n' + errs.join('\n'));
  const cleaned = cleanPreset(p);
  // If id already exists as custom, replace it; if built-in, force a new id
  const builtIn = new Set(loadPresetSpec().presets.map(x=>x.id));
  if(builtIn.has(cleaned.id)){
    cleaned.id = cleaned.id + '-' + Date.now();
    cleaned.label = cleaned.label + ' (imported)';
  }
  const list = loadCustomPresets().filter(x=>x.id !== cleaned.id);
  list.push(cleaned);
  localStorage.setItem(PRESET_KEY, JSON.stringify(list));
  renderPresetSelect();
  $('presetSelect').value = cleaned.id;
  renderPresetPreview();
  $('presetShareLog').textContent = `Imported preset "${cleaned.label}" ✓\n\nIt appears as ★ ${cleaned.label} in the list. Click “Apply Preset” to use it.`;
}
function importPresetFromLink(){
  // Accept either a full URL pasted into Share Link box, or just the #preset=... part
  const src = $('shareLinkOut').value.trim() || $('presetImportBox').value.trim();
  if(!src) return alert('Paste a share link into the Share Link box first.');
  const decoded = decodePresetFromHash(src.includes('#preset=') ? src.slice(src.indexOf('#preset=')) : src);
  if(!decoded) return alert('No #preset= found in that text.');
  if(decoded.__error) return alert(decoded.__error);
  $('presetImportBox').value = JSON.stringify(decoded, null, 2);
  importPresetJSON();
}
function clearPresetImport(){ $('presetImportBox').value=''; $('shareLinkOut').value=''; $('presetShareLog').textContent=''; }

/* --- Auto-load preset from URL on page open --- */
(function autoLoadPresetFromURL(){
  const decoded = decodePresetFromHash(location.hash);
  if(!decoded) return;
  if(decoded.__error){ console.warn(decoded.__error); return; }
  const errs = validatePreset(decoded);
  if(errs.length){ console.warn('Preset in link invalid:', errs); return; }
  const cleaned = cleanPreset(decoded);
  // Don't duplicate if already saved
  const list = loadCustomPresets();
  if(!list.some(x=>x.id===cleaned.id)){
    list.push(cleaned);
    localStorage.setItem(PRESET_KEY, JSON.stringify(list));
  }
  // Defer until preset select is rendered
  setTimeout(()=>{
    renderPresetSelect();
    $('presetSelect').value = cleaned.id;
    renderPresetPreview();
    $('presetShareLog').textContent = `Loaded preset "${cleaned.label}" from share link ✓\n\nClick “Apply Preset to ALL Titles” to use it.`;
    // Clean the hash after load so refresh doesn't re-import, but keep link copyable
    history.replaceState(null, '', location.pathname);
  }, 0);
})();
```

### How sharing works

| Action | What happens |
| --- | --- |
| **Export — Copy JSON** | Selected preset → clipboard as pretty JSON |
| **Download .json** | `preset-<id>.json` file — check it into your repo |
| **Make Share Link** | Preset → base64url → `#preset=...` appended to current page URL |
| **Open share link** | Page auto-decodes, validates, saves as `★` custom preset, selects it |
| **Import JSON** | Paste JSON → validate → save as custom preset |
| **Import from link** | Paste a share link → decode → import |

### Try it

1. Select **Sheridan — Own** → **Make Share Link** → **Copy Share Link**
2. Open that link in a new tab → preset should appear as `★ Sheridan — Own (imported)` / selected, with log “Loaded preset from share link ✓”
3. Select that preset → **Export — Copy JSON** → paste into a text file → that's your `preset-sheridan-own.json` for the repo
4. Paste that JSON into **Import preset JSON** → **Import** → it validates and saves as a custom preset
5. Try breaking it: delete `"label"` from the JSON → Import should reject with `Missing "label"`

### Repo pattern (recommended)

Keep presets as files, not just in-browser:

```
/presets/
  preset-sheridan-own.json
  preset-classroom-teach.json
  preset-public-screening.json
index.html  (with <script id="preset-spec"> for built-ins)
```

Anyone can then either:
- Open `index.html` and pick a built-in, **or**
- Import a `preset-*.json` file, **or**
- Open a `#preset=...` share link
