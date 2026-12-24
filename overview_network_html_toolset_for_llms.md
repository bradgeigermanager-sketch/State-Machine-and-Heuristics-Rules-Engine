
###

- **Override columns in the batch table:** Kanopy Found?, Kanopy Lang?, Hoopla Found?, Hoopla Lang?, Library Public?, Rent Price, Buy Price, Buy Region, Validate?
- **Per-title storage:** `title.overrides = { check_kanopy: {found, language_match}, ... }` — saved in JSON, survives reload
- **Batch runner priority:** `override → form → title field` — if a row has an override, batch uses it; if not, it falls back to the form like before
- **Bulk fill:** “Set all Kanopy = N” / “Set all Library = N” — one click, then tweak the exceptions
- **Status still per-title:** STOP / BLOCKED only affects that row, other rows keep going
- **CSV + JSON include overrides**, SELF-CHECK validates each title's overrides

### 1. Replace the Batch section

Replace your old `#batchBox` section with this:

```html
<!-- BATCH TABLE — v4.4: per-title overrides -->
<section class="tool" id="batchBox">
  <h2>Batch — Titles <span class="badge" id="batchCount">1 title</span></h2>
  <p class="help">
    One row = one edition. <b>Overrides</b> are per-title. Batch-run uses <b>override → form → title field</b>.
    Leave an override blank to fall back to the tool form. Click a row to edit it in the tools below.
  </p>

  <div class="actions">
    <button class="primary" onclick="addTitle()">+ Add Title</button>
    <button onclick="addTitle('Blu-ray')">+ Add Blu-ray Edition of Selected</button>
    <button onclick="duplicateTitle()">Duplicate Selected</button>
    <button class="danger" onclick="removeSelected()">Remove Selected</button>
    <button onclick="clearBatchResults()">Clear Results (keep titles)</button>
  </div>

  <!-- Bulk fill: set an override for ALL rows, then tweak exceptions -->
  <div class="actions" style="background:#f6f6f6;padding:10px;border-radius:8px">
    <strong>Bulk fill overrides:</strong>
    <label>Kanopy Found? <select id="bulk_kanopy"><option value="">—</option><option value="false">N</option><option value="true">Y</option></select></label>
    <label>Hoopla Found? <select id="bulk_hoopla"><option value="">—</option><option value="false">N</option><option value="true">Y</option></select></label>
    <label>Library Public? <select id="bulk_library"><option value="">—</option><option value="false">N</option><option value="true">Y</option></select></label>
    <label>Buy Region <input id="bulk_region" placeholder="e.g. 1" style="width:80px"></label>
    <label>Buy Price <input id="bulk_price" type="number" step="0.01" placeholder="e.g. 16.95" style="width:100px"></label>
    <button class="primary" onclick="bulkFillOverrides()">Apply to ALL Titles</button>
    <button onclick="clearAllOverrides()">Clear ALL Overrides</button>
  </div>

  <div style="overflow:auto">
    <table id="batchTable">
      <thead>
        <tr>
          <th>✓</th><th>ID</th><th>Title</th><th>Director</th><th>Year</th><th>Format</th><th>ISBN-13</th><th>OCLC</th>
          <th title="check_kanopy override">Kanopy<br>Found? / Lang?</th>
          <th title="check_hoopla override">Hoopla<br>Found? / Lang?</th>
          <th title="check_library_holdings override">Library<br>Public?</th>
          <th title="check_rent_buy override">Rent<br>Price</th>
          <th title="validate_buy override">Buy<br>Price / Region</th>
          <th>Result</th><th>Status</th><th>Where</th>
        </tr>
      </thead>
      <tbody id="batchBody"></tbody>
    </table>
  </div>

  <div class="actions">
    <label style="flex:1">Batch action: <select id="batchToolSelect"></select></label>
    <button class="primary" onclick="runBatchTool()">Run Selected Tool for ALL Titles →</button>
    <button onclick="runBatchChain()">Run Full Chain for ALL Titles</button>
  </div>
  <div id="batchLog" class="help" style="white-space:pre-wrap;margin-top:8px"></div>

  <details class="no-print" style="margin-top:10px">
    <summary>How overrides work (for LLM)</summary>
    <pre>
- title.overrides = { check_kanopy:{found, language_match}, check_hoopla:{...},
    check_library_holdings:{public_found}, check_rent_buy:{rent_price},
    validate_buy:{price, buy_region, seller} }
- Batch runner: for each title, start with form data, then Object.assign(override) on top.
- Single-title Run uses the form only (selected title) — overrides are batch-only.
- Blank override = no override = use form value.
- STOP / BLOCKED is per-title: stopped titles are skipped in runBatchChain().
    </pre>
  </details>
</section>
```

Add this CSS (or append to your existing `<style>`):

```css
/* v4.4 overrides */
#batchTable td.override{background:#fffbe6}
#batchTable select.override, #batchTable input.override{border:1px dashed #999;background:#fffbe6}
#batchTable td.override label{font-size:11px;font-weight:400;margin:0}
#batchTable .ov-row{display:flex;gap:4px;align-items:center}
#batchTable .ov-row select, #batchTable .ov-row input{flex:1;min-width:52px}
```

### 2. Replace `renderBatch()` + add override helpers

Replace your old `renderBatch()` with this version:

```js
/* ---------- v4.4: Batch + per-title overrides ---------- */

// Shape: title.overrides = { check_kanopy:{found,language_match}, ... }
function getOverrides(t){ return t.overrides || (t.overrides = {}); }

function ynSelect(tool, key, value, titleIdx){
  // value: true / false / null (null = blank = fall back to form)
  const v = value == null ? '' : String(value);
  return `<select class="override" onchange="setOverride(${titleIdx},'${tool}','${key}',this.value===''?null:this.value==='true')">
    <option value="" ${v===''?'selected':''}>— form</option>
    <option value="false" ${v==='false'?'selected':''}>N</option>
    <option value="true" ${v==='true'?'selected':''}>Y</option>
  </select>`;
}
function numInput(tool, key, value, titleIdx, placeholder){
  return `<input class="override" type="number" step="0.01" placeholder="${placeholder||''}" value="${value??''}" onchange="setOverride(${titleIdx},'${tool}','${key}',this.value==='' ? null : +this.value)">`;
}
function textInput(tool, key, value, titleIdx, placeholder){
  return `<input class="override" placeholder="${placeholder||''}" value="${value??''}" onchange="setOverride(${titleIdx},'${tool}','${key}',this.value==='' ? null : this.value)">`;
}

function setOverride(i, tool, key, value){
  const t = state.titles[i];
  const o = getOverrides(t);
  if(!o[tool]) o[tool] = {};
  if(value == null) delete o[tool][key];
  else o[tool][key] = value;
  // Clean up empty override groups
  if(Object.keys(o[tool]).length === 0) delete o[tool];
  persist(); renderBatch(); renderExport();
  // Keep form in sync if this is the selected title
  if(i === selectedIdx) syncFormFromTitle();
}

function bulkFillOverrides(){
  const k = $('bulk_kanopy').value;
  const h = $('bulk_hoopla').value;
  const l = $('bulk_library').value;
  const region = $('bulk_region').value.trim();
  const price = $('bulk_price').value.trim();
  state.titles.forEach((t,i)=>{
    const o = getOverrides(t);
    if(k !== '') (o.check_kanopy ??= {}).found = (k === 'true');
    if(h !== '') (o.check_hoopla ??= {}).found = (h === 'true');
    if(l !== '') (o.check_library_holdings ??= {}).public_found = (l === 'true');
    if(region) (o.validate_buy ??= {}).buy_region = region;
    if(price) (o.validate_buy ??= {}).price = +price;
  });
  persist(); renderBatch(); renderExport();
  $('batchLog').textContent = `Bulk fill applied to ${state.titles.length} titles. Tweak exceptions per row.`;
}
function clearAllOverrides(){
  if(!confirm('Clear ALL per-title overrides?')) return;
  state.titles.forEach(t => delete t.overrides);
  persist(); renderBatch(); renderExport();
}

function renderBatch(){
  const body = $('batchBody'); body.innerHTML = '';
  state.titles.forEach((t,i)=>{
    const o = getOverrides(t);
    const kan = o.check_kanopy || {};
    const hoo = o.check_hoopla || {};
    const lib = o.check_library_holdings || {};
    const rent = o.check_rent_buy || {};
    const buy = o.validate_buy || {};

    const tr = document.createElement('tr');
    tr.className = (i===selectedIdx?'active ':'') + (t._status==='blocked'?'blocked':'');
    tr.innerHTML = `
      <td><input type="radio" name="sel" ${i===selectedIdx?'checked':''} onclick="selectTitle(${i})"></td>
      <td>${t.id||''}</td>
      <td><input value="${t.title_original||''}" onchange="editTitle(${i},'title_original',this.value)"></td>
      <td><input value="${t.director||''}" onchange="editTitle(${i},'director',this.value)"></td>
      <td><input type="number" value="${t.year||''}" onchange="editTitle(${i},'year',+this.value)"></td>
      <td><select onchange="editTitle(${i},'format',this.value)"><option ${t.format==='DVD'?'selected':''}>DVD</option><option ${t.format==='Blu-ray'?'selected':''}>Blu-ray</option><option ${t.format==='DVD-R'?'selected':''}>DVD-R</option></select></td>
      <td><input value="${t.isbn13||''}" onchange="editTitle(${i},'isbn13',this.value)"></td>
      <td><input value="${t.oclc||''}" onchange="editTitle(${i},'oclc',this.value)"></td>

      <td class="override"><div class="ov-row"><label>Found</label>${ynSelect('check_kanopy','found',kan.found,i)}</div><div class="ov-row"><label>Lang</label>${ynSelect('check_kanopy','language_match',kan.language_match,i)}</div></td>
      <td class="override"><div class="ov-row"><label>Found</label>${ynSelect('check_hoopla','found',hoo.found,i)}</div><div class="ov-row"><label>Lang</label>${ynSelect('check_hoopla','language_match',hoo.language_match,i)}</div></td>
      <td class="override"><div class="ov-row"><label>Public</label>${ynSelect('check_library_holdings','public_found',lib.public_found,i)}</div></td>
      <td class="override">${numInput('check_rent_buy','rent_price',rent.rent_price,i,'3.99')}</td>
      <td class="override"><div class="ov-row">${numInput('validate_buy','price',buy.price,i,'Price')}</div><div class="ov-row">${textInput('validate_buy','buy_region',buy.buy_region,i,'Region')}</div></td>

      <td><select onchange="editTitle(${i},'result',this.value)"><option>Hold/Borrow</option><option>Stream Free</option><option>Rent</option><option>Bought</option><option>Don't Buy</option><option>ILL Requested</option><option>Not Found</option></select></td>
      <td><span class="pill ${t._status||''}">${t._status||'idle'}</span></td>
      <td>${t._where||''}</td>`;
    tr.querySelector('td:nth-child(15) select').value = t.result || 'Bought';
    tr.addEventListener('click', e => { if(e.target.tagName!=='INPUT' && e.target.tagName!=='SELECT') selectTitle(i); });
    body.appendChild(tr);
  });
  $('batchCount').textContent = `${state.titles.length} title(s)`;
  $('batchInfo').textContent = state.batch_id ? `Batch: ${state.batch_id} · ${state.titles.length} title(s) · Selected: ${currentTitle().title_original||''}` : '';
  const sel = $('batchToolSelect');
  if(sel && !sel.options.length) sel.innerHTML = TOOLS.map(t=>`<option value="${t.id}">${t.id}</option>`).join('');
  const cnt = TOOL_BY_ID['export_save']?.fields.find(f=>f.key==='titles_count'); if(cnt) cnt.el.value = state.titles.length;
}
```

### 3. Make the batch runner actually use overrides

In `runToolForTitle()`, replace the data-collection part with this:

```js
function runToolForTitle(toolId, titleIdx, opts = {}){
  const tool = TOOL_BY_ID[toolId]; if(!tool) return {errs:['Unknown tool']};
  const prev = selectedIdx; selectedIdx = titleIdx; syncFormFromTitle();
  const t = state.titles[titleIdx];

  // 1. Start with form data (for the selected title)
  const data = collect(tool);

  // 2. Bound fields come from the title record (title/director/year/isbn/oclc/format)
  for(const f of tool.fields){ if(f.bind && t[f.bind] != null) data[f.bind] = t[f.bind]; }

  // 3. v4.4 — Per-title overrides WIN over form data (batch only)
  //    If opts.useOverrides === false, this is a single-title run → skip overrides.
  if(opts.useOverrides !== false){
    const ov = (t.overrides || {})[toolId] || {};
    for(const [k,v] of Object.entries(ov)){
      if(v != null) data[k] = v;
    }
    if(Object.keys(ov).length) data._override_used = true;
  }

  // ... rest of runToolForTitle unchanged: validators, valid/total_price,
  //     suggest_alternative, request_ill, Object.assign(t,data), etc.
  // Make sure to keep: state.tool_calls.push({..., overrides_used: !!data._override_used})
}
```

And in `runBatchTool()`, make sure it passes `useOverrides: true`:

```js
function runBatchTool(toolId){
  const id = toolId || $('batchToolSelect').value; if(!id) return;
  state.profile = collectProfile();
  state.batch_id = state.profile.batch_id || `batch-${today()}-${id}`;
  syncTitleFromForm();
  const log = []; let stopped = [], blocked = [];
  state.titles.forEach((t,i)=>{
    const r = runToolForTitle(id, i, { useOverrides: true }); // <-- overrides on
    const ovMark = (t.overrides?.[id] && Object.keys(t.overrides[id]).length) ? ' [override]' : '';
    log.push(`${t.title_original||t.id}: ${r.errs.length ? 'BLOCKED '+r.errs.join('; ') : r.stop ? 'STOPPED (found)' : 'DONE'}${ovMark}`);
    if(r.stop) stopped.push(t.title_original||t.id);
    if(r.blocked) blocked.push(t.title_original||t.id);
  });
  // ... rest unchanged
}
```

And in single-title `runTool()`, explicitly *disable* overrides so the form is truth:

```js
function runTool(toolId){
  // ...
  const res = runToolForTitle(toolId, selectedIdx, { useOverrides: false });
  // ...
}
```

### 4. Include overrides in export

In `renderExport()`, add overrides to the CSV Notes column so they're visible outside JSON:

```js
// In renderExport(), change the Notes field:
const notes = [
  (t.errors||[]).join('; '),
  t.overrides ? `overrides=${JSON.stringify(t.overrides)}` : ''
].filter(Boolean).join(' | ');
```

JSON already includes `titles[].overrides` automatically because it serializes `state`.

### Try it

1. Add 3 titles: `Helvetica`, `PUSH`, `Streetwise`
2. **Bulk fill:** Kanopy Found? = `N`, Library Public? = `N` → **Apply to ALL**
3. Tweak one exception: Row 2 (`PUSH`) → Kanopy Found? = `Y`, Kanopy Lang? = `Y`
4. Click **Run Tool 3 for ALL Titles (1 batch)** → log should show:

```
   Helvetica: DONE
   PUSH: STOPPED (found) [override]
   Streetwise: DONE
```

5. Click **Run Tool 12** → JSON shows `PUSH` with `overrides.check_kanopy = {found:true, language_match:true}` and `_where: "kanopy"`, others with `_where: ""`
6. Click **Run Full Chain for ALL Titles** → `PUSH` should be skipped after Kanopy (STOP), others continue to Library / ILL / Buy
