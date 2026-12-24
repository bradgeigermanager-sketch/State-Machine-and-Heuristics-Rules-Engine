Let's do **v4.3** with both:

### What's new

**1. Multi-title batch table**
- Add / remove titles (up to 10+), each row = one edition (`title-1a` DVD, `title-1b` Blu-ray)
- One click runs the *same tool* across *all* titles with the *same* `batch_id`
- Batch status per title: `idle / done / blocked / stopped`
- Batch export: JSON has `titles[]`, CSV has one row per title
- Re-check re-runs only Kanopy / Library / Rent-Buy for all titles

**2. Live lookup links — generated from parsed fields**
- No hardcoded URLs. JS reads the current title's parsed fields (`title_original`, `director`, `year`, `isbn13`, `oclc`) and builds search links
- Links appear inside each tool that needs them (e.g. `identify_title` → IMDb / TMDB, `get_identifiers` → WorldCat / Open Library, `check_kanopy` → Kanopy search, etc.)
- Links update live as you type — they come from the DOM, not from JS constants
- All open in a new tab, read-only — never auto-press Play / Borrow

Copy to `index.html`:

```html
<!DOCTYPE html>
<html lang="en" data-form-version="4.3">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Tool Library v4.3 — Title Research Tools</title>
<style>
  :root{--line:#111;--ok:#0a7a42;--warn:#b00020;--mut:#555;--bg:#f6f6f6;--hl:#fff3cd}
  body{font-family:system-ui,Arial,sans-serif;max-width:1080px;margin:0 auto;padding:16px;line-height:1.5}
  h1{font-size:22px} h2{font-size:17px;margin:0 0 6px}
  .tool{border:1px solid var(--line);border-radius:10px;padding:14px;margin:14px 0;scroll-margin-top:70px}
  .tool.done{border-color:var(--ok)} .tool.blocked{border-color:var(--warn);background:#fff5f5}
  .tool.next{outline:3px solid #111;outline-offset:2px;background:#f0f8ff}
  .tool.stopped{opacity:.6}
  .badge{display:inline-block;background:#111;color:#fff;font-size:11px;padding:2px 8px;border-radius:20px;margin-left:6px}
  .badge.output{background:var(--ok)} .badge.input{background:#7a0a0a} .badge.status{background:var(--mut)}
  label{display:block;margin:8px 0 4px;font-weight:600;font-size:13px}
  input,select,textarea{width:100%;padding:8px;border:1px solid #999;border-radius:6px;box-sizing:border-box;font-size:14px}
  .row{display:flex;gap:10px;flex-wrap:wrap}.row>div{flex:1;min-width:150px}
  .help{font-size:12px;color:var(--mut)}
  .comment{font-size:12px;color:#333;background:var(--hl);border:1px solid #ffca2a;padding:8px;border-radius:6px;margin:8px 0;white-space:pre-wrap;font-family:ui-monospace,monospace}
  .example{background:#e8f5e9;border:1px solid #a5d6a7;padding:10px;border-radius:6px;margin:10px 0;font-size:13px}
  .actions{display:flex;gap:10px;flex-wrap:wrap;margin-top:10px;align-items:center}
  button{padding:10px 14px;border-radius:6px;cursor:pointer}
  .primary{background:#111;color:#fff} .danger{background:var(--warn);color:#fff}
  pre{white-space:pre-wrap;background:#fff;border:1px solid #ddd;padding:10px;border-radius:6px;font-size:12px;overflow:auto}
  #chainBar{position:sticky;top:0;background:#111;color:#fff;padding:10px 12px;border-radius:8px;font-size:13px;z-index:10;display:flex;gap:12px;flex-wrap:wrap;align-items:center}
  #chainBar button{background:#fff;color:#111;border:0}
  .tool-errors{font-size:13px;color:var(--warn);white-space:pre-wrap;margin-top:8px}
  .tool-result{font-size:13px;color:var(--ok);white-space:pre-wrap;margin-top:6px}
  /* Batch table */
  table{width:100%;border-collapse:collapse;font-size:13px;margin-top:10px}
  th,td{border:1px solid #ccc;padding:6px;text-align:left;vertical-align:top}
  th{background:#eee} td input,td select{padding:6px;font-size:13px}
  tr.active{outline:2px solid #111;background:#f0f8ff}
  tr.blocked td{border-color:var(--warn)}
  .pill{display:inline-block;padding:2px 8px;border-radius:20px;font-size:11px;background:#eee}
  .pill.done{background:#d4edda} .pill.blocked{background:#f8d7da} .pill.stopped{background:#fff3cd}
  /* Lookup links */
  .lookups{display:flex;gap:8px;flex-wrap:wrap;margin-top:10px}
  .lookups a{display:inline-block;padding:6px 10px;border:1px solid #111;border-radius:20px;font-size:12px;text-decoration:none;color:#111;background:#fff}
  .lookups a:hover{background:#111;color:#fff}
  .lookups small{width:100%;color:var(--mut);font-size:11px}
  @media print{#chainBar,.actions,.no-print{display:none}}
</style>
<!--
LLM INSTRUCTIONS: Same as v4.2. Tools are <section data-tool>. Read <!-- TOOL: --> comment for INPUT/OUTPUT/VALIDATE/STOP/NEXT/LOOKUP.
Chain: identify_title -> get_identifiers -> check_kanopy -> check_hoopla -> check_local_streaming -> check_library_holdings -> request_ill -> check_rent_buy -> validate_buy -> check_ppr -> suggest_alternative -> export_save
Batch: titles[] share one batch_id. Run same tool for all titles = one batch run, not N separate logins.
Lookup: LOOKUP: in comment lists which external searches this tool may use. JS builds URLs from current title fields. Read-only only.
-->
</head>
<body>
<h1>Tool Library v4.3 — Title Research Tools</h1>
<p class="help">Human: add titles in Batch table, select one to edit, run tools. “Run for all titles” runs the same tool across the batch. LLM: call tools in chain, finish with export_save + SELF-CHECK.</p>

<div id="chainBar" aria-live="polite">
  <strong id="chainStatus">Ready — start at Tool 1</strong>
  <button onclick="goToNext()">Go to next tool →</button>
  <button onclick="runTool('export_save')">Export / Save</button>
  <span id="batchInfo"></span>
</div>

<!-- PROFILE -->
<section class="tool" id="profileBox">
  <h2>Profile <span class="badge">Fill once</span></h2>
  <div class="row">
    <div><label for="p_city">City</label><input id="p_city" data-profile-field="city" value="Sheridan, WY, USA"></div>
    <div><label for="p_library">Library</label><input id="p_library" data-profile-field="library" value="Sheridan County Public Library"></div>
    <div><label for="p_currency">Currency</label><input id="p_currency" data-profile-field="currency" value="USD"></div>
  </div>
  <div class="row">
    <div><label for="p_dvd">DVD Region</label><input id="p_dvd" data-profile-field="dvd_region" value="1"></div>
    <div><label for="p_bd">Blu-ray Region</label><input id="p_bd" data-profile-field="bluray_region" value="A"></div>
    <div><label for="p_tv">TV System</label><input id="p_tv" data-profile-field="tv_system" value="NTSC"></div>
    <div><label for="p_device">Device</label><input id="p_device" data-profile-field="device" value="Laptop, DVD, Blu-ray"></div>
  </div>
  <div class="row">
    <div><label for="p_use">Use</label><select id="p_use" data-profile-field="use"><option>Personal</option><option>Classroom</option><option>Public</option></select></div>
    <div><label for="p_goal">Goal</label><select id="p_goal" data-profile-field="goal"><option>Watch once</option><option selected>Own</option><option>Teach</option></select></div>
    <div><label for="p_needby">Need by</label><input type="date" id="p_needby" data-profile-field="need_by_date" value="2026-12-30"></div>
    <div><label for="p_batch">Batch ID</label><input id="p_batch" data-profile-field="batch_id" value="batch-2026-12-24-kanopy"></div>
  </div>
  <div class="actions"><button class="primary" onclick="saveProfile()">Save Profile</button><span id="profileStatus" class="help"></span></div>
</section>

<!-- BATCH TABLE — NEW -->
<section class="tool" id="batchBox">
  <h2>Batch — Titles <span class="badge" id="batchCount">1 title</span></h2>
  <p class="help">One row = one edition. DVD = <code>title-1a</code>, Blu-ray = <code>title-1b</code>. Click a row to edit it in the tools below. “Run for all” uses the same <code>batch_id</code> for every title.</p>
  <div class="actions">
    <button class="primary" onclick="addTitle()">+ Add Title</button>
    <button onclick="addTitle('Blu-ray')">+ Add Blu-ray Edition of Selected</button>
    <button onclick="duplicateTitle()">Duplicate Selected</button>
    <button class="danger" onclick="removeSelected()">Remove Selected</button>
    <button onclick="clearBatchResults()">Clear Results (keep titles)</button>
  </div>
  <div style="overflow:auto">
    <table id="batchTable">
      <thead><tr><th>✓</th><th>ID</th><th>Title</th><th>Director</th><th>Year</th><th>Runtime</th><th>Format</th><th>ISBN-13</th><th>OCLC</th><th>Result</th><th>Status</th><th>Where</th></tr></thead>
      <tbody id="batchBody"></tbody>
    </table>
  </div>
  <div class="actions">
    <label style="flex:1">Batch action: <select id="batchToolSelect"></select></label>
    <button class="primary" onclick="runBatchTool()">Run Selected Tool for ALL Titles →</button>
    <button onclick="runBatchChain()">Run Full Chain for ALL Titles</button>
  </div>
  <div id="batchLog" class="help" style="white-space:pre-wrap;margin-top:8px"></div>
</section>

<!-- TOOL 1 -->
<section class="tool" data-tool="identify_title" data-chain-order="1">
  <h2>Tool 1: identify_title <span class="badge">INPUT → OUTPUT</span> <span class="badge status" id="st-identify_title">idle</span></h2>
  <div class="comment"><!--
TOOL: identify_title
INPUT: title_original, title_local, director, year, runtime_min, version, language_audio
OUTPUT: director, year, runtime_min, version, language_audio, error
VALIDATE: REQUIRED
LOOKUP: imdb, tmdb, worldcat
NEXT: get_identifiers
EXAMPLE: Helvetica -> {director:"Gary Hustwit", year:2007, runtime_min:80}
--></div>
  <div class="row">
    <div><label>Title (original)</label><input name="title_original" data-type="text" data-bind="title_original" value="Helvetica"></div>
    <div><label>Title (local)</label><input name="title_local" data-type="text" data-bind="title_local" value="Helvetica"></div>
    <div><label>Director</label><input name="director" data-type="text" data-bind="director" value="Gary Hustwit"></div>
    <div><label>Year</label><input name="year" data-type="number" type="number" data-bind="year" value="2007"></div>
    <div><label>Runtime (min)</label><input name="runtime_min" data-type="number" type="number" data-bind="runtime_min" value="80"></div>
    <div><label>Version</label><input name="version" data-type="text" data-bind="version" value="Theatrical"></div>
    <div><label>Language audio</label><input name="language_audio" data-type="text" data-bind="language_audio" value="English"></div>
  </div>
  <label>Error</label><input name="error" data-type="text" placeholder="e.g. MISMATCH: IMDb 2007 vs WorldCat 2008">
  <div class="lookups" data-lookups></div>
  <div class="actions"><button class="primary" data-run>Run Tool 1</button><button onclick="runBatchTool('identify_title')">Run Tool 1 for ALL Titles</button></div>
  <div class="tool-errors" id="err-identify_title"></div><div class="tool-result" id="out-identify_title"></div>
</section>

<!-- TOOL 2 -->
<section class="tool" data-tool="get_identifiers" data-chain-order="2">
  <h2>Tool 2: get_identifiers <span class="badge">INPUT → OUTPUT</span> <span class="badge status" id="st-get_identifiers">idle</span></h2>
  <div class="comment"><!--
TOOL: get_identifiers
INPUT: format, isbn13, oclc, upc
OUTPUT: isbn13, oclc, upc, error
VALIDATE: ISBN13, OCLC, DIFFERENT_PACK
LOOKUP: worldcat, openlibrary, isbnsearch, publisher
DO-NOT: Do NOT mix DVD ISBN with Blu-ray ISBN. One Tool Call = One Edition.
NEXT: check_kanopy
--></div>
  <div class="row">
    <div><label>Format</label><select name="format" data-type="text" data-bind="format"><option>DVD</option><option>Blu-ray</option><option>DVD-R</option></select></div>
    <div><label>ISBN-13</label><input name="isbn13" data-type="text" data-bind="isbn13" value="978-1-68143-838-2"></div>
    <div><label>OCLC #</label><input name="oclc" data-type="text" data-bind="oclc" value="86087398"></div>
    <div><label>UPC</label><input name="upc" data-type="text" data-bind="upc" value="7-15515-25931-6"></div>
  </div>
  <label>Error</label><input name="error" data-type="text">
  <div class="lookups" data-lookups></div>
  <div class="actions"><button class="primary" data-run>Run Tool 2</button><button onclick="runBatchTool('get_identifiers')">Run Tool 2 for ALL Titles</button></div>
  <div class="tool-errors" id="err-get_identifiers"></div><div class="tool-result" id="out-get_identifiers"></div>
</section>

<!-- TOOL 3 -->
<section class="tool" data-tool="check_kanopy" data-chain-order="3">
  <h2>Tool 3: check_kanopy <span class="badge">INPUT → OUTPUT</span> <span class="badge status" id="st-check_kanopy">idle</span></h2>
  <div class="comment"><!--
TOOL: check_kanopy
INPUT: found, language_match, tickets_left, url
OUTPUT: found, language_match, tickets_left, url
STOP: found=true AND language_match=true
LOOKUP: kanopy
DO-NOT: Do NOT press Play. Play uses ticket. Read page only.
NEXT: check_hoopla
--></div>
  <div class="row">
    <div><label>Found?</label><select name="found" data-type="bool"><option value="N">N</option><option value="Y">Y</option></select></div>
    <div><label>Language Match?</label><select name="language_match" data-type="bool"><option value="N">N</option><option value="Y">Y</option></select></div>
    <div><label>Tickets Left</label><input name="tickets_left" data-type="text" value="10"></div>
    <div><label>URL</label><input name="url" data-type="url" value="https://www.kanopy.com/"></div>
  </div>
  <div class="lookups" data-lookups></div>
  <div class="actions"><button class="primary" data-run>Run Tool 3</button><button onclick="runBatchTool('check_kanopy')">Run Tool 3 for ALL Titles (1 batch)</button></div>
  <div class="tool-errors" id="err-check_kanopy"></div><div class="tool-result" id="out-check_kanopy"></div>
</section>

<!-- TOOL 4 -->
<section class="tool" data-tool="check_hoopla" data-chain-order="4">
  <h2>Tool 4: check_hoopla <span class="badge">INPUT → OUTPUT</span> <span class="badge status" id="st-check_hoopla">idle</span></h2>
  <div class="comment"><!--
TOOL: check_hoopla
INPUT: found, language_match, borrows_left, url
OUTPUT: found, language_match, borrows_left, url
STOP: found=true AND language_match=true
LOOKUP: hoopla
DO-NOT: Do NOT press Borrow. Borrow uses credit. Movie = 3 days.
NEXT: check_local_streaming
--></div>
  <div class="row">
    <div><label>Found?</label><select name="found" data-type="bool"><option value="N">N</option><option value="Y">Y</option></select></div>
    <div><label>Language Match?</label><select name="language_match" data-type="bool"><option value="N">N</option><option value="Y">Y</option></select></div>
    <div><label>Borrows Left</label><input name="borrows_left" data-type="text" value="10"></div>
    <div><label>URL</label><input name="url" data-type="url" value="https://www.hoopladigital.com/"></div>
  </div>
  <div class="lookups" data-lookups></div>
  <div class="actions"><button class="primary" data-run>Run Tool 4</button><button onclick="runBatchTool('check_hoopla')">Run Tool 4 for ALL Titles</button></div>
  <div class="tool-errors" id="err-check_hoopla"></div><div class="tool-result" id="out-check_hoopla"></div>
</section>

<!-- TOOL 5 -->
<section class="tool" data-tool="check_local_streaming" data-chain-order="5">
  <h2>Tool 5: check_local_streaming <span class="badge">INPUT → OUTPUT</span> <span class="badge status" id="st-check_local_streaming">idle</span></h2>
  <div class="comment"><!--
TOOL: check_local_streaming
INPUT: found, found_where, language_match, url
OUTPUT: found, found_where, language_match, url, error
VALIDATE: ARCHIVE_PERSONAL_ONLY, IPLAYER_UK_ONLY
LOOKUP: archive, justwatch, reelgood
DO-NOT: Archive.org = Personal only. BBC iPlayer = UK only, do NOT use VPN.
NEXT: check_library_holdings
--></div>
  <div class="row">
    <div><label>Found?</label><select name="found" data-type="bool"><option value="N">N</option><option value="Y">Y</option></select></div>
    <div><label>Where?</label><select name="found_where" data-type="text"><option>NOT_FOUND</option><option>Local</option><option>Broadcaster</option><option>Archive</option><option>iPlayer</option></select></div>
    <div><label>Language Match?</label><select name="language_match" data-type="bool"><option value="N">N</option><option value="Y">Y</option></select></div>
    <div><label>URL</label><input name="url" data-type="url"></div>
  </div>
  <label>Error</label><input name="error" data-type="text">
  <div class="lookups" data-lookups></div>
  <div class="actions"><button class="primary" data-run>Run Tool 5</button><button onclick="runBatchTool('check_local_streaming')">Run Tool 5 for ALL Titles</button></div>
  <div class="tool-errors" id="err-check_local_streaming"></div><div class="tool-result" id="out-check_local_streaming"></div>
</section>

<!-- TOOL 6 -->
<section class="tool" data-tool="check_library_holdings" data-chain-order="6">
  <h2>Tool 6: check_library_holdings <span class="badge">INPUT → OUTPUT</span> <span class="badge status" id="st-check_library_holdings">idle</span></h2>
  <div class="comment"><!--
TOOL: check_library_holdings
INPUT: public_found, public_branch, national_found, university_found, call_number
OUTPUT: public_found, public_branch, national_found, university_found, call_number
STOP: public_found=true
LOOKUP: worldcat, library_catalog
DO-NOT: Do NOT confuse Call # (shelf) with OCLC (identity).
NEXT: request_ill
--></div>
  <div class="row">
    <div><label>Public Found?</label><select name="public_found" data-type="bool"><option value="N">N</option><option value="Y">Y</option></select></div>
    <div><label>Public Branch</label><input name="public_branch" data-type="text"></div>
    <div><label>National Found?</label><select name="national_found" data-type="text"><option>N</option><option>Y, Reference</option><option>Y, Lending</option></select></div>
    <div><label>University Found?</label><select name="university_found" data-type="bool"><option value="N">N</option><option value="Y">Y</option></select></div>
    <div><label>Call #</label><input name="call_number" data-type="text"></div>
  </div>
  <div class="lookups" data-lookups></div>
  <div class="actions"><button class="primary" data-run>Run Tool 6</button><button onclick="runBatchTool('check_library_holdings')">Run Tool 6 for ALL Titles</button></div>
  <div class="tool-errors" id="err-check_library_holdings"></div><div class="tool-result" id="out-check_library_holdings"></div>
</section>

<!-- TOOL 7 -->
<section class="tool" data-tool="request_ill" data-chain-order="7">
  <h2>Tool 7: request_ill <span class="badge">INPUT → OUTPUT</span> <span class="badge status" id="st-request_ill">idle</span></h2>
  <div class="comment"><!--
TOOL: request_ill
INPUT: ill_cost, ill_time, ill_loan, ill_submitted_date, ill_email_text
OUTPUT: ill_cost, ill_time, ill_loan, ill_submitted_date, ill_email_text
VALIDATE: ILL_TOO_SLOW
LOOKUP: worldcat
NEXT: check_rent_buy
--></div>
  <div class="row">
    <div><label>ILL Cost</label><input name="ill_cost" data-type="text" value="$0"></div>
    <div><label>ILL Time</label><input name="ill_time" data-type="text" value="3-10 days"></div>
    <div><label>ILL Loan</label><input name="ill_loan" data-type="text" value="2-3 weeks"></div>
    <div><label>Submitted Date</label><input type="date" name="ill_submitted_date" data-type="text" value="2026-12-24"></div>
  </div>
  <label>ILL Email Text</label><textarea name="ill_email_text" rows="3"></textarea>
  <div class="lookups" data-lookups></div>
  <div class="actions"><button class="primary" data-run>Generate ILL Email</button><button onclick="copyText('ill_email_text')">Copy Email</button><button onclick="runBatchTool('request_ill')">Generate for ALL Titles</button></div>
  <div class="tool-errors" id="err-request_ill"></div><div class="tool-result" id="out-request_ill"></div>
</section>

<!-- TOOL 8 -->
<section class="tool" data-tool="check_rent_buy" data-chain-order="8">
  <h2>Tool 8: check_rent_buy <span class="badge">INPUT → OUTPUT</span> <span class="badge status" id="st-check_rent_buy">idle</span></h2>
  <div class="comment"><!--
TOOL: check_rent_buy
INPUT: rent_price, rent_language_match, buy_digital_price, free_ads_found, free_ads_service, youtube_official_found, youtube_channel
OUTPUT: rent_price, rent_language_match, buy_digital_price, free_ads_found, free_ads_service, youtube_official_found, youtube_channel
VALIDATE: RENT_LANGUAGE
LOOKUP: justwatch, reelgood, youtube_official
DO-NOT: Do NOT use random YouTube "FULL MOVIE". Only official channels.
NEXT: validate_buy
--></div>
  <div class="row">
    <div><label>Rent Price</label><input name="rent_price" data-type="number" type="number" step="0.01" value="3.99"></div>
    <div><label>Rent Language Match?</label><select name="rent_language_match" data-type="bool"><option value="Y">Y</option><option value="N">N</option></select></div>
    <div><label>Buy Digital Price</label><input name="buy_digital_price" data-type="number" type="number" step="0.01" value="9.99"></div>
    <div><label>Free Ads Found?</label><select name="free_ads_found" data-type="bool"><option value="N">N</option><option value="Y">Y</option></select></div>
    <div><label>Free Service</label><input name="free_ads_service" data-type="text"></div>
    <div><label>YouTube Official?</label><select name="youtube_official_found" data-type="bool"><option value="N">N</option><option value="Y">Y</option></select></div>
    <div><label>YouTube Channel</label><input name="youtube_channel" data-type="text"></div>
  </div>
  <div class="lookups" data-lookups></div>
  <div class="actions"><button class="primary" data-run>Run Tool 8</button><button onclick="runBatchTool('check_rent_buy')">Run Tool 8 for ALL Titles</button></div>
  <div class="tool-errors" id="err-check_rent_buy"></div><div class="tool-result" id="out-check_rent_buy"></div>
</section>

<!-- TOOL 9 -->
<section class="tool" data-tool="validate_buy" data-chain-order="9" style="border:2px solid #b00020">
  <h2>Tool 9: validate_buy <span class="badge">VALIDATOR — MUST PASS BEFORE BUY</span> <span class="badge status" id="st-validate_buy">idle</span></h2>
  <div class="comment"><!--
TOOL: validate_buy
INPUT: buy_region, buy_tv_system, seller, price, official_price, home_educational, return_days
OUTPUT: valid, total_price, errors, warnings
VALIDATE: REGION_MISMATCH, TV_MISMATCH, BOOTLEG, SCALPER, EDUCATIONAL_NOT_HOME, DIFFERENT_PACK, NO_PLAYER, NO_RETURN
BLOCK-IF-INVALID: true
LOOKUP: retailer, publisher, isbnsearch
NEXT: check_ppr
--></div>
  <div class="row">
    <div><label>Buy Region</label><input name="buy_region" data-type="text" value="1"></div>
    <div><label>Buy TV</label><input name="buy_tv_system" data-type="text" value="NTSC"></div>
    <div><label>Seller</label><input name="seller" data-type="text" value="Official site — Linotype Film"></div>
    <div><label>Price</label><input name="price" data-type="number" type="number" step="0.01" value="16.95"></div>
    <div><label>Official Price</label><input name="official_price" data-type="number" type="number" step="0.01" value="16.95"></div>
    <div><label>Home / Educational</label><select name="home_educational" data-type="text"><option>Home</option><option>Educational</option></select></div>
    <div><label>Return Days</label><input name="return_days" data-type="number" type="number" value="30"></div>
  </div>
  <div class="row">
    <div><label>Valid? (Y/N)</label><input name="valid" data-type="bool" readonly></div>
    <div><label>Total Price</label><input name="total_price" data-type="number" readonly></div>
    <div><label>Errors / Warnings</label><input name="errors" data-type="text" readonly></div>
  </div>
  <div class="lookups" data-lookups></div>
  <div class="actions"><button class="primary" data-run>Run Tool 9 — Validate Before Buy</button><button onclick="runBatchTool('validate_buy')">Validate ALL Titles</button></div>
  <div class="tool-errors" id="err-validate_buy"></div><div class="tool-result" id="out-validate_buy"></div>
</section>

<!-- TOOL 10 -->
<section class="tool" data-tool="check_ppr" data-chain-order="10">
  <h2>Tool 10: check_ppr <span class="badge">INPUT → OUTPUT</span> <span class="badge status" id="st-check_ppr">idle</span></h2>
  <div class="comment"><!--
TOOL: check_ppr
INPUT: ppr_needed, ppr_price, ppr_source, ppr_allowed
OUTPUT: ppr_needed, ppr_price, ppr_source, ppr_allowed, error
VALIDATE: PPR_REQUIRED
LOOKUP: swank, criterion_ppr, kino_ppr
NEXT: suggest_alternative
--></div>
  <div class="row">
    <div><label>PPR Needed?</label><select name="ppr_needed" data-type="bool"><option value="N">N</option><option value="Y">Y</option></select></div>
    <div><label>PPR Price</label><input name="ppr_price" data-type="number" type="number" step="0.01"></div>
    <div><label>PPR Source</label><input name="ppr_source" data-type="text"></div>
    <div><label>PPR Allowed?</label><select name="ppr_allowed" data-type="bool"><option value="N">N</option><option value="Y">Y</option></select></div>
  </div>
  <label>Error</label><input name="error" data-type="text">
  <div class="lookups" data-lookups></div>
  <div class="actions"><button class="primary" data-run>Run Tool 10</button><button onclick="runBatchTool('check_ppr')">Run Tool 10 for ALL Titles</button></div>
  <div class="tool-errors" id="err-check_ppr"></div><div class="tool-result" id="out-check_ppr"></div>
</section>

<!-- TOOL 11 -->
<section class="tool" data-tool="suggest_alternative" data-chain-order="11">
  <h2>Tool 11: suggest_alternative <span class="badge">INPUT → OUTPUT</span> <span class="badge status" id="st-suggest_alternative">idle</span></h2>
  <div class="comment"><!--
TOOL: suggest_alternative
INPUT: topic, alt1_title, alt1_director, alt1_where, alt2_title, alt2_director, alt2_where
OUTPUT: alternatives, error
LOOKUP: tmdb, kanopy, hoopla
DO-NOT: Do NOT suggest same film, different edition.
NEXT: export_save
--></div>
  <div class="row">
    <div><label>Topic</label><input name="topic" data-type="text" value="Typography / Design"></div>
    <div><label>Alt 1 Title</label><input name="alt1_title" data-type="text" value="Objectified"></div>
    <div><label>Alt 1 Director</label><input name="alt1_director" data-type="text" value="Gary Hustwit"></div>
    <div><label>Alt 1 Where</label><input name="alt1_where" data-type="text" value="Kanopy"></div>
    <div><label>Alt 2 Title</label><input name="alt2_title" data-type="text" value="Urbanized"></div>
    <div><label>Alt 2 Director</label><input name="alt2_director" data-type="text" value="Gary Hustwit"></div>
    <div><label>Alt 2 Where</label><input name="alt2_where" data-type="text" value="Hoopla"></div>
  </div>
  <label>Error</label><input name="error" data-type="text">
  <div class="lookups" data-lookups></div>
  <div class="actions"><button class="primary" data-run>Run Tool 11</button><button onclick="runBatchTool('suggest_alternative')">Run Tool 11 for ALL Titles</button></div>
  <div class="tool-errors" id="err-suggest_alternative"></div><div class="tool-result" id="out-suggest_alternative"></div>
</section>

<!-- TOOL 12 -->
<section class="tool" data-tool="export_save" data-chain-order="12" style="border:2px solid #111;background:#f6f6f6">
  <h2>Tool 12: export_save <span class="badge">SAVE / EXPORT / IMPORT / RE-CHECK</span> <span class="badge status" id="st-export_save">idle</span></h2>
  <div class="comment"><!--
TOOL: export_save
INPUT: result, action, format, titles_count
OUTPUT: json, csv, self_check
VALIDATE: EXPORT_COMPLETE
DO-NOT: Do NOT output prose only. Always output JSON.
NEXT: (end)
CSV HEADER: Title,Director,Year,Runtime,Version,Language,ISBN13,OCLC,Result,Price,Total,Where Found,Checked Date,Re-check Date,Notes
--></div>
  <div class="row">
    <div><label>Result (for selected title)</label><select name="result" data-type="text" data-bind="result"><option>Hold/Borrow</option><option>Stream Free</option><option>Rent</option><option selected>Bought</option><option>Don't Buy</option><option>ILL Requested</option><option>Not Found</option></select></div>
    <div><label>Action</label><select name="action" data-type="text"><option selected>save</option><option>export</option><option>import</option><option>recheck</option></select></div>
    <div><label>Format</label><select name="format" data-type="text"><option selected>json</option><option>csv</option><option>pdf</option></select></div>
    <div><label>Titles Count</label><input name="titles_count" data-type="number" type="number" value="1" readonly></div>
  </div>
  <label>SELF-CHECK</label><pre id="selfcheck">Not run yet.</pre>
  <label>JSON (single source of truth)</label><pre id="jsonOut">{}</pre>
  <label>CSV preview</label><pre id="csvOut"></pre>
  <div class="actions">
    <button class="primary" data-run>Run Tool 12 — Save / Export</button>
    <button onclick="copyText('jsonOut')">Copy JSON</button>
    <button onclick="downloadJSON()">Download JSON</button>
    <button onclick="downloadCSV()">Download CSV</button>
    <button onclick="window.print()">Print / PDF</button>
    <button onclick="startRecheck()">Re-check ALL (Kanopy / Library / Rent-Buy only)</button>
  </div>
  <label for="importBox">Import JSON</label><textarea id="importBox" rows="4" placeholder='{"version":"4.3",...}'></textarea>
  <div class="actions"><button onclick="importJSON()">Import JSON</button><button class="danger" onclick="resetAll()">Reset All</button></div>
  <div class="tool-errors" id="err-export_save"></div><div class="tool-result" id="out-export_save"></div>
</section>

<script>
/* v4.3 — Generic engine + Batch + Lookups. DOM is the spec. */
const $=id=>document.getElementById(id);
const today=()=>new Date().toISOString().slice(0,10);
const in30=()=>new Date(Date.now()+30*864e5).toISOString().slice(0,10);
const KEY='tool-library-4-3';
const esc=s=>encodeURIComponent(String(s??'').trim());

/* ---------- Parse DOM ---------- */
function collectProfile(){const p={};document.querySelectorAll('[data-profile-field]').forEach(el=>p[el.dataset.profileField]=el.value.trim());return p;}
function parseComment(sec){
  const w=document.createTreeWalker(sec,NodeFilter.SHOW_COMMENT);let n,txt='';
  while(n=w.nextNode()){if(n.data.includes('TOOL:')){txt=n.data;break;}}
  const get=k=>{const m=txt.match(new RegExp(k+':\\s*(.+)','i'));return m?m[1].trim():'';};
  const list=s=>s.split(',').map(x=>x.trim()).filter(Boolean);
  return {raw:txt,input:list(get('INPUT')),output:list(get('OUTPUT')),validate:list(get('VALIDATE')),stop:get('STOP'),next:get('NEXT'),lookup:list(get('LOOKUP')),block:/BLOCK-IF-INVALID:\s*true/i.test(txt)};
}
function parseFields(sec){return [...sec.querySelectorAll('input[name],select[name],textarea[name]')].map(el=>({el,key:el.name,type:el.dataset.type||el.type||'text',bind:el.dataset.bind||null}));}
const TOOLS=[...document.querySelectorAll('section[data-tool]:not(#profileBox):not(#batchBox)')]
  .map(s=>({...parseComment(s),id:s.dataset.tool,order:+s.dataset.chainOrder||99,section:s,fields:parseFields(s)}))
  .sort((a,b)=>a.order-b.order);
const TOOL_BY_ID=Object.fromEntries(TOOLS.map(t=>[t.id,t]));

/* ---------- Lookup builders — pure functions of title fields ---------- */
const LOOKUPS={
  imdb:      t=>({label:'IMDb search', url:`https://www.imdb.com/find/?q=${esc(t.title_original)}&s=tt`}),
  tmdb:      t=>({label:'TMDB search', url:`https://www.themoviedb.org/search?query=${esc(t.title_original)}`}),
  worldcat:  t=>({label:'WorldCat', url: t.oclc ? `https://search.worldcat.org/title/${esc(t.oclc)}` : `https://search.worldcat.org/search?q=${esc(t.title_original+' '+t.director)}`}),
  openlibrary:t=>({label:'Open Library', url:`https://openlibrary.org/search?q=${esc(t.title_original)}`}),
  isbnsearch:t=>({label:'ISBN Search', url: t.isbn13 ? `https://isbnsearch.org/isbn/${esc(t.isbn13)}` : `https://isbnsearch.org/search?s=${esc(t.title_original)}`}),
  kanopy:    t=>({label:'Kanopy search', url:`https://www.kanopy.com/search/${esc(t.title_original)}`}),
  hoopla:    t=>({label:'Hoopla search', url:`https://www.hoopladigital.com/search?query=${esc(t.title_original)}`}),
  archive:   t=>({label:'Archive.org', url:`https://archive.org/advancedsearch.php?q=${esc('title:('+t.title_original+')')}&output=json`}),
  justwatch: t=>({label:'JustWatch', url:`https://www.justwatch.com/us/search?q=${esc(t.title_original)}`}),
  reelgood:  t=>({label:'Reelgood', url:`https://reelgood.com/search?q=${esc(t.title_original)}`}),
  youtube_official:t=>({label:'YouTube search', url:`https://www.youtube.com/results?search_query=${esc(t.title_original+' official')}`}),
  library_catalog:t=>({label:'WorldCat (library)', url:`https://search.worldcat.org/search?q=${esc(t.title_original+' '+t.director)}`}),
  retailer:  t=>({label:'Retailer / Publisher search', url:`https://www.google.com/search?q=${esc(t.title_original+' '+t.isbn13+' buy')}`}),
  publisher: t=>({label:'Publisher search', url:`https://www.google.com/search?q=${esc(t.title_original+' publisher '+t.isbn13)}`}),
  swank:     t=>({label:'Swank', url:`https://www.swank.com/search?query=${esc(t.title_original)}`}),
  criterion_ppr:t=>({label:'Criterion PPR', url:`https://www.criterion.com/search?q=${esc(t.title_original)}`}),
  kino_ppr:  t=>({label:'Kino Lorber PPR', url:`https://www.kinolorber.com/search?q=${esc(t.title_original)}`}),
};
function renderLookups(){
  const t=currentTitle();
  for(const tool of TOOLS){
    const box=tool.section.querySelector('[data-lookups]'); if(!box) continue;
    if(!tool.lookup.length){ box.innerHTML=''; continue; }
    box.innerHTML = tool.lookup.map(k=>{
      const L=LOOKUPS[k]; if(!L) return '';
      const {label,url}=L(t);
      return `<a href="${url}" target="_blank" rel="noopener" title="Read-only search — do NOT press Play / Borrow to preview">${label} ↗</a>`;
    }).join('') + `<small>Read-only links for “${t.title_original||'—'}” — generated from the form fields above. Do NOT press Play on Kanopy / Borrow on Hoopla.</small>`;
  }
}

/* ---------- State + selection ---------- */
let state; try{state=JSON.parse(localStorage.getItem(KEY))||null;}catch{state=null;}
state = state || {version:'4.3',profile:collectProfile(),titles:[{id:'title-1a',title_original:'Helvetica',title_local:'Helvetica',director:'Gary Hustwit',year:2007,runtime_min:80,version:'Theatrical',language_audio:'English',format:'DVD',isbn13:'978-1-68143-838-2',oclc:'86087398',upc:'7-15515-25931-6',result:'Bought',checked_date:today(),recheck_date:in30()}],tool_calls:[],stopped:null,batch_id:''};
let selectedIdx=0;
function currentTitle(){ return state.titles[selectedIdx]||state.titles[0]||{}; }
function persist(){ try{localStorage.setItem(KEY,JSON.stringify(state));}catch{} }

/* ---------- Two-way binding: batch table <-> tool forms ---------- */
function syncFormFromTitle(){
  const t=currentTitle();
  for(const tool of TOOLS){
    for(const f of tool.fields){
      if(!f.bind) continue;
      const v=t[f.bind]; if(v==null) continue;
      f.el.value = f.type==='bool' ? (v?'Y':'N') : v;
    }
  }
  // Tool-12 result is per-selected-title
  const r=TOOL_BY_ID['export_save']?.fields.find(f=>f.key==='result'); if(r&&t.result) r.el.value=t.result;
  renderLookups();
}
function syncTitleFromForm(){
  const t=currentTitle();
  for(const tool of TOOLS){
    for(const f of tool.fields){
      if(!f.bind) continue;
      t[f.bind]=coerce(f,f.el.value);
    }
  }
  const r=TOOL_BY_ID['export_save']?.fields.find(f=>f.key==='result'); if(r) t.result=r.el.value;
}

/* ---------- Coercion ---------- */
function coerce(f,raw){
  if(f.type==='bool'){ if(typeof raw==='string'){const v=raw.trim().toUpperCase(); if(v==='Y'||v==='TRUE')return true; if(v==='N'||v==='FALSE')return false;} return !!raw; }
  if(f.type==='number') return raw===''||raw==null?null:+raw;
  return typeof raw==='string'?raw.trim():raw;
}
function collect(tool){ const d={}; for(const f of tool.fields) d[f.key]=coerce(f,f.el.value); return d; }

/* ---------- Validators (keyed by VALIDATE:) ---------- */
const BOOTLEG=['house of nubian','pointshop','desertcart','street market'];
const VALIDATORS={
  REQUIRED:(d,s,tool)=>tool.fields.filter(f=>!['error','errors','warnings'].includes(f.key)&&f.el.hasAttribute('required')&&!d[f.key]).map(f=>'MISSING: '+f.key),
  ISBN13:d=>{ if(!d.isbn13) return []; const x=String(d.isbn13).replace(/[^0-9]/g,''); if(x.length!==13) return ['ISBN13_INVALID']; let sum=0; for(let i=0;i<12;i++) sum+=+x[i]*(i%2?3:1); return (10-(sum%10))%10===+x[12]?[]:['ISBN13_INVALID: checksum failed']; },
  OCLC:d=> d.oclc && !/^\d{8,10}$/.test(String(d.oclc)) ? ['OCLC_INVALID: must be 8-10 digits'] : [],
  DIFFERENT_PACK:()=>[],
  REGION_MISMATCH:(d,s)=>{ const want=d.format==='Blu-ray'?s.profile.bluray_region:s.profile.dvd_region; return d.buy_region && String(d.buy_region)!==String(want)?[`REGION_MISMATCH: buy ${d.buy_region} vs profile ${want}`]:[]; },
  TV_MISMATCH:(d,s)=> d.buy_tv_system && d.buy_tv_system!==s.profile.tv_system ? [`TV_MISMATCH: buy ${d.buy_tv_system} vs profile ${s.profile.tv_system}`] : [],
  BOOTLEG:d=> BOOTLEG.includes(String(d.seller||'').toLowerCase()) ? ['BOOTLEG: seller on blocklist'] : [],
  SCALPER:d=> d.official_price && d.price>3*d.official_price ? [`SCALPER: ${d.price} > 3x official ${d.official_price}`] : [],
  EDUCATIONAL_NOT_HOME:(d,s)=> d.home_educational==='Educational'&&s.profile.use==='Personal' ? ['EDUCATIONAL_NOT_HOME'] : [],
  NO_PLAYER:(d,s)=> /dvd|blu|laptop/.test((s.profile.device||'').toLowerCase())?[]:['NO_PLAYER'],
  NO_RETURN:d=> d.return_days===0 ? ['WARNING:NO_RETURN'] : [],
  ARCHIVE_PERSONAL_ONLY:(d,s)=> d.found_where==='Archive'&&s.profile.use!=='Personal' ? ['ARCHIVE_PERSONAL_ONLY'] : [],
  IPLAYER_UK_ONLY:(d,s)=> d.found_where==='iPlayer'&&!(s.profile.city||'').toLowerCase().includes('uk') ? ['IPLAYER_UK_ONLY'] : [],
  ILL_TOO_SLOW:(d,s)=> s.profile.need_by_date && s.profile.need_by_date<today() ? ['ILL_TOO_SLOW'] : [],
  RENT_LANGUAGE:d=> d.rent_language_match===false ? ['RENT_LANGUAGE_MISMATCH'] : [],
  PPR_REQUIRED:(d,s)=> (s.profile.use==='Classroom'||s.profile.use==='Public')&&!d.ppr_needed ? ['PPR_REQUIRED'] : [],
  EXPORT_COMPLETE:(d,s)=>{ const miss=[]; for(const t of s.titles){ if(!(t.director&&t.year&&t.runtime_min)) miss.push(`${t.title_original||t.id}: missing director/year/runtime`); if(t.result==='Bought'&&!s.tool_calls.some(c=>c.tool==='validate_buy'&&c.title_id===t.id)) miss.push(`${t.title_original||t.id}: validate_buy not called before Bought`); } return miss.map(m=>'EXPORT: '+m); },
};
function runValidators(tool,data,title){
  const errs=[],warns=[];
  for(const code of tool.validate){ const fn=VALIDATORS[code]; if(!fn) continue; for(const e of fn(data,state,tool,title)||[]){ if(String(e).startsWith('WARNING:')) warns.push(String(e).replace('WARNING:','')); else errs.push(e); } }
  return {errs,warns};
}
function evalStop(rule,data,state){
  if(!rule) return false;
  if(rule.trim()==='public_found=true' && state.profile.goal==='Own') return false;
  return rule.split(/\s+AND\s+/i).every(cl=>{ const m=cl.trim().match(/^([\w]+)\s*=\s*(true|false|[\w-]+)$/i); if(!m) return false; const exp=m[2]==='true'?true:m[2]==='false'?false:m[2]; return data[m[1]]===exp; });
}

/* ---------- Batch table ---------- */
function renderBatch(){
  const body=$('batchBody'); body.innerHTML='';
  state.titles.forEach((t,i)=>{
    const tr=document.createElement('tr');
    tr.className=(i===selectedIdx?'active ':'')+(t._status==='blocked'?'blocked':'');
    tr.innerHTML=`
      <td><input type="radio" name="sel" ${i===selectedIdx?'checked':''} onclick="selectTitle(${i})"></td>
      <td>${t.id||''}</td>
      <td><input value="${t.title_original||''}" onchange="editTitle(${i},'title_original',this.value)"></td>
      <td><input value="${t.director||''}" onchange="editTitle(${i},'director',this.value)"></td>
      <td><input type="number" value="${t.year||''}" onchange="editTitle(${i},'year',+this.value)"></td>
      <td><input type="number" value="${t.runtime_min||''}" onchange="editTitle(${i},'runtime_min',+this.value)"></td>
      <td><select onchange="editTitle(${i},'format',this.value)"><option ${t.format==='DVD'?'selected':''}>DVD</option><option ${t.format==='Blu-ray'?'selected':''}>Blu-ray</option><option ${t.format==='DVD-R'?'selected':''}>DVD-R</option></select></td>
      <td><input value="${t.isbn13||''}" onchange="editTitle(${i},'isbn13',this.value)"></td>
      <td><input value="${t.oclc||''}" onchange="editTitle(${i},'oclc',this.value)"></td>
      <td><select onchange="editTitle(${i},'result',this.value)"><option>Hold/Borrow</option><option>Stream Free</option><option>Rent</option><option>Bought</option><option>Don't Buy</option><option>ILL Requested</option><option>Not Found</option></select></td>
      <td><span class="pill ${t._status||''}">${t._status||'idle'}</span></td>
      <td>${t._where||''}</td>`;
    tr.querySelector('td:nth-child(10) select').value=t.result||'Bought';
    tr.addEventListener('click',e=>{ if(e.target.tagName!=='INPUT'&&e.target.tagName!=='SELECT') selectTitle(i); });
    body.appendChild(tr);
  });
  $('batchCount').textContent=`${state.titles.length} title(s)`;
  $('batchInfo').textContent=state.batch_id?`Batch: ${state.batch_id} · ${state.titles.length} title(s) · Selected: ${currentTitle().title_original||''}`:'';
  const sel=$('batchToolSelect');
  if(sel && !sel.options.length) sel.innerHTML=TOOLS.map(t=>`<option value="${t.id}">${t.id}</option>`).join('');
  const cnt=TOOL_BY_ID['export_save']?.fields.find(f=>f.key==='titles_count'); if(cnt) cnt.el.value=state.titles.length;
}
function editTitle(i,key,val){ state.titles[i][key]=val; if(i===selectedIdx) syncFormFromTitle(); persist(); renderBatch(); renderExport(); }
function selectTitle(i){ syncTitleFromForm(); selectedIdx=i; syncFormFromTitle(); renderBatch(); }
function addTitle(format){
  const n=state.titles.length+1;
  const base = format==='Blu-ray' ? {...currentTitle(),format:'Blu-ray',id:`title-${n}b`} : {title_original:'',director:'',year:'',runtime_min:'',format:'DVD',id:`title-${n}a`,result:'Bought',checked_date:today(),recheck_date:in30()};
  if(format==='Blu-ray'){ base.isbn13=''; base.oclc=base.oclc||''; base.result='Bought'; }
  state.titles.push(base); selectedIdx=state.titles.length-1; persist(); renderBatch(); syncFormFromTitle(); renderExport();
}
function duplicateTitle(){ const c=structuredClone(currentTitle()); c.id=`title-${state.titles.length+1}a`; c._status='idle'; state.titles.push(c); selectedIdx=state.titles.length-1; persist(); renderBatch(); syncFormFromTitle(); }
function removeSelected(){ if(state.titles.length<=1) return alert('Keep at least 1 title.'); state.titles.splice(selectedIdx,1); selectedIdx=Math.max(0,selectedIdx-1); persist(); renderBatch(); syncFormFromTitle(); renderExport(); }
function clearBatchResults(){ state.titles.forEach(t=>{ delete t._status; delete t._where; t.result='Bought'; }); state.tool_calls=[]; persist(); renderBatch(); renderExport(); }

/* ---------- Generic runner (single + batch) ---------- */
let currentToolId=TOOLS[0]?.id;
function setChain(msg,nextId){ $('chainStatus').textContent=msg; TOOLS.forEach(t=>t.section.classList.toggle('next',t.id===nextId)); if(nextId) currentToolId=nextId; }
function goToNext(){ TOOL_BY_ID[currentToolId]?.section.scrollIntoView({behavior:'smooth',block:'start'}); }
function mark(tool,errs){ const b=$('st-'+tool.id); if(b) b.textContent=errs.length?'BLOCKED':'DONE'; tool.section.classList.toggle('done',!errs.length); tool.section.classList.toggle('blocked',!!errs.length); $('err-'+tool.id).textContent=errs.length?errs.join('\n'):''; $('out-'+tool.id).textContent=errs.length?'':'OK — saved to state.'; }

function runToolForTitle(toolId, titleIdx, opts={}){
  const tool=TOOL_BY_ID[toolId]; if(!tool) return {errs:['Unknown tool']};
  const prev=selectedIdx; selectedIdx=titleIdx; syncFormFromTitle();
  const data=collect(tool);
  // In batch mode, per-title fields come from the title record, not the form,
  // for bound fields (title/director/year/isbn/oclc/format) — form is for the rest.
  const t=state.titles[titleIdx];
  for(const f of tool.fields){ if(f.bind && t[f.bind]!=null) data[f.bind]=t[f.bind]; }

  const {errs,warns}=runValidators(tool,data,t);
  if(tool.output.includes('valid')){ data.valid=errs.length===0; data.total_price=data.valid?(data.price??null):null; data.warnings=warns; }
  if(tool.output.includes('errors')) data.errors=errs;
  if(tool.id==='suggest_alternative') data.alternatives=[{title:data.alt1_title,director:data.alt1_director,found_where:data.alt1_where,reason:'Same topic: '+data.topic},{title:data.alt2_title,director:data.alt2_director,found_where:data.alt2_where,reason:'Same topic: '+data.topic}];
  if(tool.id==='request_ill' && !data.ill_email_text) data.ill_email_text=`I want to request an inter-library loan for this ${t.format||'DVD'} by OCLC ${t.oclc||''}. Title ${t.title_original||''}, Director ${t.director||''}, Year ${t.year||''}, Format ${t.format||'DVD'}, ISBN ${t.isbn13||''}. I need it by ${state.profile.need_by_date||''}. How much? How long? Can you email me when it arrives?`;
  if(tool.id==='export_save') data.result=t.result;

  Object.assign(t,data);
  t.checked_date=today(); t.recheck_date=in30(); t.batch_id=state.batch_id||state.profile.batch_id||'';
  t._status = errs.length?'blocked':(evalStop(tool.stop,data,state)?'stopped':'done');
  if(data.found && data.language_match) t._where=toolId.replace('check_','');
  else if(t.public_found) t._where='Library';
  state.tool_calls.push({tool:toolId,title_id:t.id,input:data,errors:errs,warnings:warns,at:today(),batch_id:t.batch_id});

  selectedIdx=prev; syncFormFromTitle();
  return {errs,warns,data,stop:evalStop(tool.stop,data,state),blocked:tool.block&&errs.length>0};
}
function runTool(toolId){
  state.profile=collectProfile(); state.batch_id=state.profile.batch_id||'';
  syncTitleFromForm();
  const res=runToolForTitle(toolId,selectedIdx);
  const tool=TOOL_BY_ID[toolId]; mark(tool,res.errs);
  if(toolId==='export_save') doExport();
  if(res.stop) setChain(`STOP RULE: ${toolId} — ${tool.stop} → export_save.`,'export_save');
  else if(res.blocked) setChain(`BLOCKED: ${toolId} — ${res.errs.join('; ')} → suggest_alternative.`,'suggest_alternative');
  else if(tool.next && TOOL_BY_ID[tool.next]) setChain(`✓ ${toolId} done → Next: ${tool.next}`,tool.next);
  persist(); renderBatch(); renderExport();
}
function runBatchTool(toolId){
  const id=toolId||$('batchToolSelect').value; if(!id) return;
  state.profile=collectProfile(); state.batch_id=state.profile.batch_id||`batch-${today()}-${id}`;
  syncTitleFromForm();
  const log=[]; let stopped=[],blocked=[];
  state.titles.forEach((t,i)=>{
    const r=runToolForTitle(id,i);
    log.push(`${t.title_original||t.id}: ${r.errs.length?'BLOCKED '+r.errs.join('; '):r.stop?'STOPPED (found)':'DONE'}`);
    if(r.stop) stopped.push(t.title_original||t.id);
    if(r.blocked) blocked.push(t.title_original||t.id);
  });
  const tool=TOOL_BY_ID[id];
  mark(tool, blocked.length?[`Blocked for: ${blocked.join(', ')}`]:[]);
  $('batchLog').textContent=`Batch run: ${id} · batch_id=${state.batch_id}\n`+log.join('\n');
  if(stopped.length) setChain(`STOP: ${id} found for ${stopped.join(', ')} → export_save.`,'export_save');
  else if(blocked.length) setChain(`BLOCKED: ${id} for ${blocked.join(', ')} → suggest_alternative.`,'suggest_alternative');
  else if(tool.next) setChain(`Batch ✓ ${id} for ${state.titles.length} titles → Next: ${tool.next}`,tool.next);
  if(id==='export_save') doExport();
  persist(); renderBatch(); renderExport();
}
function runBatchChain(){
  // Full chain for all titles, respecting STOP per title (skip remaining tools for stopped titles)
  const chain=TOOLS.filter(t=>t.id!=='export_save').map(t=>t.id);
  for(const id of chain){
    // Only run for titles not already stopped/blocked in this chain run
    state.titles.forEach((t,i)=>{ if(t._status!=='stopped' && t._status!=='blocked') runToolForTitle(id,i); });
  }
  runBatchTool('export_save');
  $('batchLog').textContent+=`\n\nFull chain run for ${state.titles.length} titles. Check JSON + SELF-CHECK.`;
}

/* ---------- Export / SELF-CHECK ---------- */
function doExport(){
  const checks=[];
  for(const t of state.titles){
    checks.push([`${t.title_original||t.id}: Director + Year + Runtime`, !!(t.director&&t.year&&t.runtime_min)]);
    checks.push([`${t.title_original||t.id}: ISBN-13 valid`, VALIDATORS.ISBN13(t).length===0]);
    checks.push([`${t.title_original||t.id}: OCLC present`, !!t.oclc]);
    checks.push([`${t.title_original||t.id}: Result set`, !!t.result]);
    checks.push([`${t.title_original||t.id}: validate_buy before Bought`, !(t.result==='Bought'&&!state.tool_calls.some(c=>c.tool==='validate_buy'&&c.title_id===t.id))]);
    checks.push([`${t.title_original||t.id}: PPR if Classroom/Public`, !(['Classroom','Public'].includes(state.profile.use)&&!state.tool_calls.some(c=>c.tool==='check_ppr'&&c.title_id===t.id))]);
  }
  const fail=checks.filter(c=>!c[1]).map(c=>c[0]);
  $('selfcheck').textContent=(fail.length?'SELF-CHECK: FAIL\n':'SELF-CHECK: Pass\n')+checks.map(c=>(c[1]?'✓ ':'✗ ')+c[0]).join('\n')+(fail.length?`\n\nIncomplete: ${fail.join(', ')}`:'');
  $('out-export_save').textContent=fail.length?('Incomplete: '+fail.join(', ')):'Saved ✓ — JSON is the record.';
}
function renderExport(){
  $('jsonOut').textContent=JSON.stringify(state,null,2);
  const h=['Title','Director','Year','Runtime','Version','Language','ISBN13','OCLC','Result','Price','Total','Where Found','Checked Date','Re-check Date','Notes'];
  const rows=state.titles.map(t=>[t.title_original,t.director,t.year,t.runtime_min,t.version,t.language_audio,t.isbn13,t.oclc,t.result,t.price??t.rent_price??'',t.total_price??'',t._where||'',t.checked_date,t.recheck_date,(t.errors||[]).join('; ')]);
  $('csvOut').textContent=h.join(',')+'\n'+rows.map(r=>r.map(v=>`"${String(v??'').replace(/"/g,'""')}"`).join(',')).join('\n');
}
function persist2(){persist();renderBatch();renderExport();}
function saveProfile(){ state.profile=collectProfile(); state.batch_id=state.profile.batch_id||''; persist(); $('profileStatus').textContent='Saved ✓ '+today(); renderBatch(); }
function copyText(id){ const el=$(id)||document.querySelector(`[name="${id}"]`); navigator.clipboard.writeText(el?.value||el?.textContent||'').then(()=>alert('Copied')); }
function dl(b,n){ const a=document.createElement('a'); a.href=URL.createObjectURL(b); a.download=n; a.click(); }
function downloadJSON(){ dl(new Blob([JSON.stringify(state,null,2)],{type:'application/json'}),'title-research.json'); }
function downloadCSV(){ dl(new Blob([$('csvOut').textContent],{type:'text/csv'}),'title-research.csv'); }
function importJSON(){ try{ const s=JSON.parse($('importBox').value); state=s; if(!state.titles?.length) state.titles=[{}]; selectedIdx=0; document.querySelectorAll('[data-profile-field]').forEach(el=>{ if(state.profile?.[el.dataset.profileField]!=null) el.value=state.profile[el.dataset.profileField]; }); persist(); renderBatch(); syncFormFromTitle(); renderExport(); alert('Imported ✓'); }catch(e){ alert('Invalid JSON: '+e.message); } }
function startRecheck(){ state.stopped=null; state.titles.forEach(t=>{t._status='idle';}); ['check_kanopy','check_library_holdings','check_rent_buy'].forEach(id=>runBatchTool(id)); setChain('Re-check done: Kanopy / Library / Rent-Buy re-run for all titles. identify_title + get_identifiers reused.','export_save'); }
function resetAll(){ if(confirm('Reset all?')){ localStorage.removeItem(KEY); location.reload(); } }

/* Wire buttons + live lookup refresh */
document.querySelectorAll('section[data-tool]').forEach(sec=>sec.querySelectorAll('[data-run]').forEach(b=>b.addEventListener('click',()=>runTool(sec.dataset.tool))));
document.querySelectorAll('input,select,textarea').forEach(el=>el.addEventListener('input',()=>{ syncTitleFromForm(); renderLookups(); }));

/* Init */
state.profile=collectProfile();
renderBatch(); syncFormFromTitle(); renderExport();
setChain('Ready — start at Tool 1: identify_title','identify_title');
</script>
</body>
</html>
```

### How the two features work together

**Batch:**
- Batch table is the title list. Tool forms edit the *selected* row (`data-bind` fields sync both ways).
- `runBatchTool('check_kanopy')` loops titles, but reuses the *same* form inputs for non-bound fields (Found? / Language?) — so you set Kanopy results once per title in the table flow, or run one-by-one if results differ.
- In practice: for Kanopy/Hoopla, you'll often run per-title because Found? differs. For `validate_buy`, `request_ill`, `export_save`, batch-run is the win.
- `runBatchChain()` respects STOP per title — if Kanopy finds Title 2, it skips Library/ILL/Buy for that title only.

**Lookups:**
- Each tool's `LOOKUP:` line in its comment decides which links appear.
- `LOOKUPS` builders are pure functions of the current title: `title_original`, `director`, `year`, `isbn13`, `oclc`.
- Type a new title in Tool 1 → links in *all* tools update instantly, because they re-render on `input`.
- Links are search pages only — no auto-play, no auto-borrow.

### Try it

1. Click **+ Add Title** → add `PUSH` / Fredrik Gertten / 2019 → select it
2. Click **Run Tool 1 for ALL Titles** → both titles get `identify_title` recorded with same `batch_id`
3. Click **Validate ALL Titles** in Tool 9 → both get `SCALPER` / `REGION_MISMATCH` checks
4. Click the **Kanopy search ↗** link in Tool 3 for the selected title — it searches exactly that title
5. Click **Run Tool 12** → JSON now has `titles[]` with 2 entries, CSV has 2 rows, SELF-CHECK checks *each* title
