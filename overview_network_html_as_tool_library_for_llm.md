Here’s **v4.0 — HTML as Tool Library**. Copy to `index.html`. This is the full file, with all 12 tools + worked example.

---

## How to Use v4.0

**Human:** Open in browser, see 12 tool cards. Click a tool, fill Inputs, click Run, see Outputs. You don’t fill whole form, you call 1 tool at a time.

**LLM:** Read Tool Index (12 lines) + Instructions (20 lines). Call tools in chain. Don’t fill all sections. Call only tools you need. Output JSON from `export_save` + SELF-CHECK.

**Key difference from v3.2:**
- v3.2: 1 form, 400 lines, LLM fills all fields.
- v4.0: 12 tools, ∼250 lines, LLM calls 3-9 tools per title, reads only tools it needs.

---

## v4.0 — Full HTML

````html
<!DOCTYPE html>
<html lang="en" data-form-version="4.0" data-tool-library-version="1.0">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Tool Library v4.0 — Title Research Tools for LLM + Human</title>
<!--
LLM-TOOL-LIBRARY-INSTRUCTIONS (20 lines, read first):
1. This file is a TOOL LIBRARY, not a form. Do NOT fill all sections. Call tools in order.
2. Each <section data-tool="..."> is one tool. Read its <!-- TOOL: ... --> comment for INPUT/OUTPUT/DO-NOT/FALLBACK/VALIDATE/EXAMPLE.
3. To call a tool, fill its INPUT fields, then fill its OUTPUT fields from research, not guessing.
4. If tool returns error, fill error field, STOP chain, do NOT call next tool that depends on it.
5. Chain: identify_title -> get_identifiers -> check_kanopy -> check_hoopla -> check_local_streaming -> check_library_holdings -> request_ill -> check_rent_buy -> validate_buy -> check_ppr (if Classroom/Public) -> suggest_alternative (if Don't Buy) -> export_save
6. If check_kanopy returns found=true + language_match=true, STOP, call export_save. Do NOT call library/ILL/rent/buy.
7. If Goal=Own/Teach, skip Rent in check_rent_buy, call validate_buy directly.
8. If validate_buy returns valid=false, STOP, do NOT buy, call suggest_alternative.
9. If Use=Classroom/Public, MUST call check_ppr. If Use=Personal, skip check_ppr.
10. Batch: If 10 titles, call check_kanopy once for all 10 with same batch_id, not 10 times.
11. One Tool Call = One Edition. If DVD+Blu-ray, call get_identifiers + validate_buy twice, once per edition, with id title-1a (DVD) + title-1b (Blu-ray).
12. User values win. Never overwrite user input unless source contradicts, then flag MISMATCH with both sources.
13. Never guess. If not found, output=null, error="NOT_FOUND: ...".
14. HTML uses Y/N for human. JSON uses true/false. Translate Y->true, N->false. Never output "Y" in JSON.
15. SINGLE SOURCE OF TRUTH = JSON in <!-- LLM-EXPORT-JSON-START --> block at bottom. Update JSON first, then HTML.
16. Before "Done", call export_save, which outputs JSON + SELF-CHECK. Prose alone is NOT saved.
17. Version: File is v4.0. If JSON is v3.2, warn: "JSON v3.2, tools v4.0, fields renamed." Do NOT silently fill.
18. For quick test, call only 1 tool. For full title, call chain. For batch, call same tool 10x with same batch_id.

LLM-DO-NOT:
- Do NOT guess. Use NOT_FOUND / null.
- Do NOT press Play on Kanopy / Borrow on Hoopla to preview. Read page only.
- Do NOT use random YouTube "FULL MOVIE". Only official channels.
- Do NOT invent ISBN / OCLC / Price.
- Do NOT update HTML without updating JSON.
- Do NOT output Y/N in JSON.

TOOL INDEX (Read this, then read only tools you need):
1. identify_title — Get Director/Year/Runtime from Title
2. get_identifiers — Get ISBN/OCLC/UPC from Title + Format
3. check_kanopy — Check Kanopy free (Tickets)
4. check_hoopla — Check Hoopla free (Borrows)
5. check_local_streaming — Check Local / Broadcaster / Archive / iPlayer
6. check_library_holdings — Check Public/National/University catalogs
7. request_ill — Generate ILL email + track ILL
8. check_rent_buy — Check Rent / Buy Digital / Free Ads / YouTube
9. validate_buy — Validate Buy Physical (Region/Bootleg/Scalper/Price)
10. check_ppr — Check PPR for Classroom/Public
11. suggest_alternative — Suggest 2 alternatives if Don't Buy
12. export_save — Save/Export/Import/Re-check, output JSON + SELF-CHECK
-->
<style>
  body{font-family:system-ui,Arial,sans-serif;max-width:950px;margin:0 auto;padding:16px;line-height:1.5}
  h1{font-size:22px} h2{font-size:17px;margin:0 0 6px}
  .tool{border:1px solid #111;border-radius:10px;padding:14px;margin:14px 0}
  .tool[data-tool="export_save"]{border:2px solid #111;background:#f6f6f6}
  .badge{display:inline-block;background:#111;color:#fff;font-size:11px;padding:2px 8px;border-radius:20px;margin-left:6px}
  .badge.output{background:#0a7a42}
  .badge.input{background:#7a0a0a}
  label{display:block;margin:8px 0 4px;font-weight:600;font-size:13px}
  input,select,textarea{width:100%;padding:8px;border:1px solid #999;border-radius:4px;box-sizing:border-box;font-size:14px}
  input[type=checkbox]{width:auto}
  .row{display:flex;gap:10px;flex-wrap:wrap} .row>div{flex:1;min-width:140px}
  .help{font-size:12px;color:#555}
  .comment{font-size:12px;color:#333;background:#fff3cd;border:1px solid #ffca2a;padding:8px;border-radius:6px;margin:8px 0;white-space:pre-wrap;font-family:ui-monospace,monospace}
  .example{background:#e8f5e9;border:1px solid #a5d6a7;padding:10px;border-radius:6px;margin:10px 0;font-size:13px}
  .actions{display:flex;gap:10px;flex-wrap:wrap;margin-top:10px}
  .actions button{padding:10px 14px;border-radius:6px;cursor:pointer}
  .primary{background:#111;color:#fff}
  @media print{.actions,.no-print{display:none}}
</style>
<script id="llm-schema" type="application/json">
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "$id": "v4-tool-library",
  "version": "4.0",
  "type": "object",
  "required": ["profile","titles"],
  "properties": {
    "profile": {"type":"object","required":["city"],"properties":{"city":{"type":"string"},"currency":{"type":"string","pattern":"^[A-Z]{3}$"},"dvd_region":{"type":"string"},"bluray_region":{"type":"string"},"tv_system":{"type":"string"}}},
    "titles": {"type":"array","items":{"type":"object","required":["id","title_original","director","year"],"properties":{"id":{"type":"string"},"title_original":{"type":"string"},"director":{"type":"string"},"year":{"type":"integer"},"result":{"type":"string"},"errors":{"type":"array"}}}}
  }
}
</script>
<script id="llm-spec" type="application/json">
{"version":"4.0","save":{"single_source_of_truth":"LLM-EXPORT-JSON block","order":"JSON first, then HTML"},"export":{"json":{"format":"json","code_block":"json"},"csv":{"header":["Title","Director","Year","Runtime","Version","Language","ISBN13","OCLC","Result","Price","Total","Where Found","Checked Date","Re-check Date","Notes"]}},"batch":{"batch_id_format":"batch-YYYY-MM-DD-[service]"}}
</script>
</head>
<body>

<h1>Tool Library v4.0 — Title Research Tools</h1>
<p class="help">Human: Click a tool, fill Inputs, click Run, see Outputs. LLM: Read Tool Index in &lt;head&gt;, call tools in chain, output JSON from export_save + SELF-CHECK.</p>
<p class="help"><b>Profile (fill once, used by all tools):</b> City: Sheridan, WY, USA | Library: Sheridan County Public Library | DVD: 1 | Blu-ray: A | TV: NTSC | Currency: USD | Device: Laptop, DVD, Blu-ray | ILL: $0, 3-10 days, 2-3 weeks | Import: US $800</p>

<!-- ============================================================
  TOOL 1: identify_title
============================================================ -->
<section class="tool" data-tool="identify_title" data-tool-version="1.0" data-title-id="example">
  <h2>Tool 1: identify_title <span class="badge">INPUT → OUTPUT</span></h2>
  <div class="comment"><!--
TOOL: identify_title
INPUT: title_original, title_local (optional)
OUTPUT: director, year, runtime_min, version, language_audio, error
DO-NOT: Do NOT guess. If Title ambiguous (e.g., "Push" vs "PUSH"), ask user for Director/Year.
FALLBACK: imdb -> tmdb -> worldcat
VALIDATE: director+year+runtime must match across imdb+tmdb+worldcat, else error=MISMATCH
EXAMPLE CALL: identify_title(title="Helvetica") -> {director:"Gary Hustwit", year:2007, runtime_min:80, version:"Theatrical"}
TEST: identify_title("PUSH") -> {director:"Fredrik Gertten", year:2019, runtime_min:92} (NOT "Push 2009")
TEST: identify_title("Streetwise") -> {director:"Martin Bell", year:1984, runtime_min:91} (NOT "Streetwise 1985")
--></div>
  <div class="row">
    <div><label><span class="badge input">INPUT</span> Title (original)</label><input name="title_original" value="Helvetica" data-llm='{"input":true,"required":true,"source":["user"]}'></div>
    <div><label><span class="badge input">INPUT</span> Title (local, if different)</label><input name="title_local" value="Helvetica"></div>
  </div>
  <div class="row">
    <div><label><span class="badge output">OUTPUT</span> Director</label><input name="director" value="Gary Hustwit" data-llm='{"output":true,"source":["imdb","tmdb","worldcat"],"crosscheck":["director","year","runtime_min"]}'></div>
    <div><label><span class="badge output">OUTPUT</span> Year</label><input name="year" value="2007" data-llm='{"output":true,"source":["imdb"],"format":"YYYY"}'></div>
    <div><label><span class="badge output">OUTPUT</span> Runtime (min)</label><input name="runtime_min" value="80" data-llm='{"output":true,"source":["imdb","worldcat"],"format":"integer"}'></div>
    <div><label><span class="badge output">OUTPUT</span> Version</label><input name="version" value="Theatrical"></div>
  </div>
  <label><span class="badge output">OUTPUT</span> Error (CODE: message, empty if none)</label>
  <input name="error" value="" placeholder='e.g. MISMATCH: IMDb 2007 vs WorldCat 2008' data-llm='{"output":true,"format":"CODE: message"}'>
  <div class="example"><b>Worked Example — Helvetica:</b> Call identify_title("Helvetica") → IMDb says Hustwit, 2007, 80 min. TMDB says same. WorldCat says same. No mismatch. Output: director=Gary Hustwit, year=2007, runtime=80. Next tool: get_identifiers.</div>
  <div class="actions"><button class="primary" onclick="alert('Tool: identify_title — Fill INPUTs, research, fill OUTPUTs, then call next tool.')">Run Tool 1</button></div>
</section>

<!-- TOOL 2: get_identifiers -->
<section class="tool" data-tool="get_identifiers" data-tool-version="1.0">
  <h2>Tool 2: get_identifiers <span class="badge">INPUT → OUTPUT</span></h2>
  <div class="comment"><!--
TOOL: get_identifiers
INPUT: title_original, director, year, format (DVD/Blu-ray)
OUTPUT: isbn13, oclc, upc, error
DO-NOT: Do NOT mix DVD ISBN with Blu-ray ISBN. One Tool Call = One Edition. If format=DVD, get DVD ISBN only.
FALLBACK: worldcat -> openlibrary -> retailer -> publisher
VALIDATE: isbn13 must be 978-..., oclc 8-10 digits. If isbn13 matches but upc doesn't, error=DIFFERENT_PACK
EXAMPLE: get_identifiers("Helvetica", "DVD") -> {isbn13:"978-1-68143-838-2", oclc:"86087398", upc:"7-15515-25931-6"}
TEST: get_identifiers("Helvetica", "Blu-ray") -> isbn13 must be DIFFERENT from DVD isbn13. If same, you mixed editions.
--></div>
  <div class="row">
    <div><label><span class="badge input">INPUT</span> Title</label><input name="title_original" value="Helvetica"></div>
    <div><label><span class="badge input">INPUT</span> Format (One Edition)</label><select name="format"><option selected>DVD</option><option>Blu-ray</option><option>DVD-R</option></select></div>
    <div><label><span class="badge input">INPUT</span> Director / Year (from Tool 1)</label><input name="director_year" value="Gary Hustwit / 2007"></div>
  </div>
  <div class="row">
    <div><label><span class="badge output">OUTPUT</span> ISBN-13</label><input name="isbn13" value="978-1-68143-838-2" data-llm='{"output":true,"source":["worldcat","retailer","publisher"]}'></div>
    <div><label><span class="badge output">OUTPUT</span> OCLC #</label><input name="oclc" value="86087398" data-llm='{"output":true,"source":["worldcat.org"]}'></div>
    <div><label><span class="badge output">OUTPUT</span> UPC</label><input name="upc" value="7-15515-25931-6"></div>
  </div>
  <label>Error</label><input name="error" value="">
  <div class="example"><b>Worked Example:</b> get_identifiers("Helvetica", "DVD") → WorldCat: ISBN 978-1-68143-838-2, OCLC 86087398. Retailer: UPC 7-15515-25931-6, matches. Next: check_kanopy.</div>
  <div class="actions"><button class="primary" onclick="alert('Tool: get_identifiers')">Run Tool 2</button></div>
</section>

<!-- TOOL 3: check_kanopy -->
<section class="tool" data-tool="check_kanopy" data-tool-version="1.0">
  <h2>Tool 3: check_kanopy <span class="badge">INPUT → OUTPUT</span></h2>
  <div class="comment"><!--
TOOL: check_kanopy
INPUT: title, director, year, language_needed, subtitles_needed, ad_cc_needed, batch_id (if batch)
OUTPUT: found (true/false), language_match (true/false), tickets_left, url, checked_date, error
DO-NOT: Do NOT press Play. Play uses ticket. Read page only. Do NOT press Borrow to preview.
VALIDATE: If found=true but language_match=false, return found=false. Language must match.
FALLBACK: If Kanopy down, call check_hoopla, then check_local_streaming
STOP RULE: If found=true + language_match=true, STOP chain, call export_save. Do NOT call library/ILL/rent/buy.
EXAMPLE: check_kanopy("Helvetica", "EN") -> {found:false, language_match:false, tickets_left:"10"}
EXAMPLE: check_kanopy("PUSH", "EN") -> {found:true, language_match:true, tickets_left:"10"} -> STOP, export_save
BATCH: If 10 titles, call check_kanopy 10x with same batch_id="batch-2026-12-24-kanopy", one login, not 10 logins.
--></div>
  <div class="row">
    <div><label><span class="badge input">INPUT</span> Title</label><input name="title_original" value="Helvetica"></div>
    <div><label><span class="badge input">INPUT</span> Language Needed</label><input name="language_needed" value="EN"></div>
    <div><label><span class="badge input">INPUT</span> Batch ID (if batch)</label><input name="batch_id" value="batch-2026-12-24-kanopy"></div>
  </div>
  <div class="row">
    <div><label><span class="badge output">OUTPUT</span> Found? (HTML Y/N, JSON true/false)</label><select name="found"><option>Y</option><option selected>N</option></select></div>
    <div><label><span class="badge output">OUTPUT</span> Language Match?</label><select name="language_match"><option>Y</option><option selected>N</option></select></div>
    <div><label><span class="badge output">OUTPUT</span> Tickets Left</label><input name="tickets_left" value="10 tickets left"></div>
    <div><label><span class="badge output">OUTPUT</span> URL</label><input name="url" value="https://www.kanopy.com/"></div>
  </div>
  <label>Error</label><input name="error" value="">
  <div class="example"><b>Worked Example:</b> check_kanopy("Helvetica", "EN") → Kanopy page: Not found. Hoopla: Not found. Output: found=false. STOP RULE not triggered. Next: check_hoopla, then check_library_holdings.</div>
  <div class="actions"><button class="primary" onclick="alert('Tool: check_kanopy — Read page only, do NOT press Play.')">Run Tool 3</button></div>
</section>

<!-- TOOL 4: check_hoopla -->
<section class="tool" data-tool="check_hoopla" data-tool-version="1.0">
  <h2>Tool 4: check_hoopla <span class="badge">INPUT → OUTPUT</span></h2>
  <div class="comment"><!--
TOOL: check_hoopla
INPUT: title, language_needed, subtitles_needed, batch_id
OUTPUT: found, language_match, borrows_left, url, error
DO-NOT: Do NOT press Borrow to preview. Borrow uses credit. Read page only. Borrow is 21 days eBook, 3 days movie.
VALIDATE: If found=true but language_match=false, return found=false.
FALLBACK: If Hoopla down, call check_local_streaming
STOP RULE: If found=true + language_match=true, STOP chain, call export_save.
--></div>
  <div class="row">
    <div><label><span class="badge input">INPUT</span> Title</label><input name="title_original" value="Helvetica"></div>
    <div><label><span class="badge input">INPUT</span> Batch ID</label><input name="batch_id" value="batch-2026-12-24-hoopla"></div>
  </div>
  <div class="row">
    <div><label><span class="badge output">OUTPUT</span> Found?</label><select name="found"><option>Y</option><option selected>N</option></select></div>
    <div><label><span class="badge output">OUTPUT</span> Language Match?</label><select name="language_match"><option>Y</option><option selected>N</option></select></div>
    <div><label><span class="badge output">OUTPUT</span> Borrows Left</label><input name="borrows_left" value="10 borrows left"></div>
  </div>
  <label>Error</label><input name="error" value="">
  <div class="actions"><button class="primary" onclick="alert('Tool: check_hoopla — Read page only, do NOT press Borrow.')">Run Tool 4</button></div>
</section>

<!-- TOOL 5: check_local_streaming -->
<section class="tool" data-tool="check_local_streaming" data-tool-version="1.0">
  <h2>Tool 5: check_local_streaming <span class="badge">INPUT → OUTPUT</span></h2>
  <div class="comment"><!--
TOOL: check_local_streaming
INPUT: title, profile.city, profile.local_streaming, profile.broadcaster, use (Personal/Classroom/Public)
OUTPUT: found, found_where (Local/Broadcaster/Archive/iPlayer), language_match, file_size (if Archive), legal_personal_only, url, error
DO-NOT: Do NOT assume local service exists. If profile.local_streaming empty, return error=NO_LOCAL_SERVICE, don't guess.
DO-NOT: Archive.org = Personal only. If Use=Classroom/Public, return found=false, error=ARCHIVE_PERSONAL_ONLY, call check_ppr.
DO-NOT: BBC iPlayer is UK only. If profile.city is not UK, return error=IPLAYER_UK_ONLY, don't use VPN.
VALIDATE: If found=true but language_match=false, return found=false.
--></div>
  <div class="row">
    <div><label><span class="badge input">INPUT</span> Title</label><input name="title_original" value="Helvetica"></div>
    <div><label><span class="badge input">INPUT</span> Use</label><select name="use"><option selected>Personal</option><option>Classroom</option><option>Public</option></select></div>
    <div><label><span class="badge input">INPUT</span> City</label><input name="city" value="Sheridan, WY, USA"></div>
  </div>
  <div class="row">
    <div><label><span class="badge output">OUTPUT</span> Found?</label><select name="found"><option>Y</option><option selected>N</option></select></div>
    <div><label><span class="badge output">OUTPUT</span> Where?</label><input name="found_where" value="NOT_FOUND"></div>
    <div><label><span class="badge output">OUTPUT</span> File Size (if Archive)</label><input name="file_size" value=""></div>
  </div>
  <label>Error</label><input name="error" value="">
  <div class="actions"><button class="primary" onclick="alert('Tool: check_local_streaming')">Run Tool 5</button></div>
</section>

<!-- TOOL 6: check_library_holdings -->
<section class="tool" data-tool="check_library_holdings" data-tool-version="1.0">
  <h2>Tool 6: check_library_holdings <span class="badge">INPUT → OUTPUT</span></h2>
  <div class="comment"><!--
TOOL: check_library_holdings
INPUT: oclc, profile.library_cards, profile.city
OUTPUT: public_found, public_branch, national_found, national_reference_only, university_found, call_number, error
DO-NOT: Do NOT confuse Call # (shelf) with OCLC (identity). Call # is for shelf, OCLC is for ILL.
FALLBACK: worldcat -> local union catalog (Trove/NDLSearch/PORBASE/KNLS/Calil) -> public -> national -> university
STOP RULE: If public_found=true, STOP, call export_save with Result=Hold/Borrow. Do NOT call ILL/Rent/Buy unless Goal=Own.
EXAMPLE: check_library_holdings(oclc="86087398", city="Sheridan") -> {public_found:false, national_found:false, university_found:false}
--></div>
  <div class="row">
    <div><label><span class="badge input">INPUT</span> OCLC # (from Tool 2)</label><input name="oclc" value="86087398"></div>
    <div><label><span class="badge input">INPUT</span> Library Cards</label><input name="library_cards" value="Sheridan County Public Library"></div>
  </div>
  <div class="row">
    <div><label><span class="badge output">OUTPUT</span> Public Found?</label><select name="public_found"><option>Y</option><option selected>N</option></select></div>
    <div><label><span class="badge output">OUTPUT</span> National Found? Reference Only?</label><select name="national_found"><option>Y, Reference</option><option>Y, Lending</option><option selected>N</option></select></div>
    <div><label><span class="badge output">OUTPUT</span> University Found?</label><select name="university_found"><option>Y</option><option selected>N</option></select></div>
    <div><label><span class="badge output">OUTPUT</span> Call #</label><input name="call_number" value=""></div>
  </div>
  <label>Error</label><input name="error" value="">
  <div class="actions"><button class="primary" onclick="alert('Tool: check_library_holdings')">Run Tool 6</button></div>
</section>

<!-- TOOL 7: request_ill -->
<section class="tool" data-tool="request_ill" data-tool-version="1.0">
  <h2>Tool 7: request_ill <span class="badge">INPUT → OUTPUT</span></h2>
  <div class="comment"><!--
TOOL: request_ill
INPUT: oclc, isbn13, title, director, year, format, need_by_date, profile.library, profile.ill_cost/time/loan
OUTPUT: ill_email_text, ill_cost, ill_time, ill_loan, ill_submitted_date, error
DO-NOT: Do NOT ask ILL Desk to purchase. ILL = borrow. Acquisitions = purchase. Different desk.
VALIDATE: If need_by_date < today + ill_time, warn=ILL_TOO_SLOW, suggest Rent instead, but still generate ILL email.
EXAMPLE EMAIL: "I want to request an ILL for this DVD by OCLC [OCLC]. Title [Title], Director [Director], Year [Year], Format DVD, ISBN [ISBN]. I need it by [Need by]. How much? How long? Email me when it arrives?"
--></div>
  <div class="row">
    <div><label><span class="badge input">INPUT</span> OCLC</label><input name="oclc" value="86087398"></div>
    <div><label><span class="badge input">INPUT</span> Need By Date</label><input type="date" name="need_by_date" value="2026-12-30"></div>
  </div>
  <div class="row">
    <div><label><span class="badge output">OUTPUT</span> ILL Cost / Time / Loan</label><input name="ill_cost_time" value="$0, 3-10 days, 2-3 weeks"></div>
    <div><label><span class="badge output">OUTPUT</span> ILL Submitted Date</label><input type="date" name="ill_submitted_date" value="2026-12-24"></div>
  </div>
  <label><span class="badge output">OUTPUT</span> ILL Email Text (copy/paste to library)</label>
  <textarea name="ill_email_text" rows="3">I want to request an inter-library loan for this DVD by OCLC number 86087398. Title Helvetica, Director Gary Hustwit, Year 2007, Format DVD, ISBN 978-1-68143-838-2. I need it by 2026-12-30. How much? How long? Can you email me when it arrives?</textarea>
  <label>Error / Warning</label><input name="error" value="">
  <div class="actions"><button class="primary" onclick="alert('Tool: request_ill — Copy email text to library.')">Run Tool 7</button></div>
</section>

<!-- TOOL 8: check_rent_buy -->
<section class="tool" data-tool="check_rent_buy" data-tool-version="1.0">
  <h2>Tool 8: check_rent_buy <span class="badge">INPUT → OUTPUT</span></h2>
  <div class="comment"><!--
TOOL: check_rent_buy
INPUT: title, director, year, profile.city, profile.currency, language_needed, goal (Watch once/Own/Teach)
OUTPUT: rent_price, rent_language_match, buy_digital_price, free_ads_found, free_ads_service, youtube_official_found, youtube_channel, error
DO-NOT: Do NOT use random YouTube "FULL MOVIE". Only official channels (FRONTLINE/PBS/Kino/Criterion/Official).
DO-NOT: If Goal=Own/Teach, skip Rent, return rent_price=null, call validate_buy directly.
FALLBACK: justwatch -> reelgood -> prime -> apple
VALIDATE: Check Language/Subtitles BEFORE renting. If rent_language_match=false, return rent_price=null.
--></div>
  <div class="row">
    <div><label><span class="badge input">INPUT</span> Title</label><input name="title_original" value="Helvetica"></div>
    <div><label><span class="badge input">INPUT</span> Goal</label><select name="goal"><option>Watch once</option><option selected>Own</option><option>Teach</option></select></div>
    <div><label><span class="badge input">INPUT</span> City / Currency</label><input name="city_currency" value="Sheridan, WY, USA / USD"></div>
  </div>
  <div class="row">
    <div><label><span class="badge output">OUTPUT</span> Rent Price (number)</label><input name="rent_price" value="3.99"></div>
    <div><label><span class="badge output">OUTPUT</span> Buy Digital Price</label><input name="buy_digital_price" value="9.99"></div>
    <div><label><span class="badge output">OUTPUT</span> Free Ads Found?</label><select name="free_ads_found"><option>Y</option><option selected>N</option></select></div>
    <div><label><span class="badge output">OUTPUT</span> YouTube Official?</label><select name="youtube_official"><option>Y</option><option selected>N</option></select></div>
  </div>
  <label>Error</label><input name="error" value="">
  <div class="example"><b>Worked Example:</b> Goal=Own, so Rent is skipped for decision, but still checked for info. Rent $3.99 exists, but Goal=Own → call validate_buy, not Rent.</div>
  <div class="actions"><button class="primary" onclick="alert('Tool: check_rent_buy')">Run Tool 8</button></div>
</section>

<!-- TOOL 9: validate_buy — MOST IMPORTANT -->
<section class="tool" data-tool="validate_buy" data-tool-version="1.1" style="border:2px solid #b00020">
  <h2>Tool 9: validate_buy <span class="badge">VALIDATOR — MUST PASS BEFORE BUY</span></h2>
  <div class="comment"><!--
TOOL: validate_buy
INPUT: isbn13, upc, format, buy_region, buy_tv_system, seller, price1, price2, price_official, home_educational, import_national, return_days, profile.dvd_region, profile.bluray_region, profile.tv_system, profile.currency, profile.device
OUTPUT: valid (true/false), total_price, errors[], warnings[], error
DO-NOT: Do NOT buy if valid=false. Return errors, ask user to fix. Do NOT override valid=false.
VALIDATE:
    - If buy_region != profile.dvd_region (or bluray) and profile != MULTI, error=REGION_MISMATCH, valid=false
    - If buy_tv_system != profile.tv_system, error=TV_MISMATCH, valid=false (Brazil: "NTSC, Região 4" != "PAL-M")
    - If seller in bootleg_list [House of Nubian, PointShop, Desertcart, Street market], error=BOOTLEG, valid=false
    - If price >3x price_official, error=SCALPER, valid=false, keep old price
    - If home_educational=Educational and use=Personal, error=EDUCATIONAL_NOT_HOME, valid=false (Educational $150/$225, Home $16.95)
    - If isbn13 matches but upc doesn't, error=DIFFERENT_PACK
    - If format=DVD-R and reviews contain "Region 0 / No menu / Burned", error=BOOTLEG (Exception: Zipporah DVD-R is legitimate)
    - If profile.device = Phone/Tablet only, error=NO_PLAYER, valid=false (skip Buy Physical)
    - If return_days = No return, warning=NO_RETURN, valid=true but warn
EXAMPLE VALID: validate_buy(Helvetica DVD, Region 1, NTSC, Seller=Official, Price 16.95, Official 16.95, Home) -> {valid:true, total:16.95, errors:[]}
EXAMPLE INVALID: validate_buy(Helvetica, Region B, Profile A) -> {valid:false, errors:[{code:"REGION_MISMATCH", message:"Buy Region B, Profile A"}]}
EXAMPLE INVALID: validate_buy(Helvetica, Price 189.99, Official 16.95) -> {valid:false, errors:[{code:"SCALPER", message:"Price 189.99 >3x Official 16.95"}]}
TEST: validate_buy(buy_region="B", profile="A") -> REGION_MISMATCH
TEST: validate_buy(price=189.99, official=16.95) -> SCALPER
TEST: validate_buy(seller="House of Nubian") -> BOOTLEG
--></div>
  <div class="row">
    <div><label><span class="badge input">INPUT</span> ISBN-13</label><input name="isbn13" value="978-1-68143-838-2"></div>
    <div><label><span class="badge input">INPUT</span> UPC</label><input name="upc" value="7-15515-25931-6"></div>
    <div><label><span class="badge input">INPUT</span> Format</label><select name="format"><option selected>DVD</option><option>Blu-ray</option><option>DVD-R</option></select></div>
    <div><label><span class="badge input">INPUT</span> Buy Region</label><input name="buy_region" value="1"></div>
    <div><label><span class="badge input">INPUT</span> Buy TV</label><input name="buy_tv_system" value="NTSC"></div>
  </div>
  <div class="row">
    <div><label><span class="badge input">INPUT</span> Seller</label><input name="seller" value="Official site — Linotype Film"></div>
    <div><label><span class="badge input">INPUT</span> Price 1 / Price 2 / Official</label><input name="price_compare" value="13.49 / 16.95 / 16.95"></div>
    <div><label><span class="badge input">INPUT</span> Home / Educational</label><select name="home_educational"><option selected>Home</option><option>Educational</option></select></div>
    <div><label><span class="badge input">INPUT</span> Return Days</label><input name="return_days" value="30"></div>
  </div>
  <div class="row">
    <div><label><span class="badge output">OUTPUT</span> Valid? (HTML Y/N, JSON true/false)</label><select name="valid"><option selected>Y</option><option>N</option></select></div>
    <div><label><span class="badge output">OUTPUT</span> Total Price (number)</label><input name="total_price" value="16.95"></div>
    <div><label><span class="badge output">OUTPUT</span> Errors (JSON array)</label><input name="errors" value="[]"></div>
  </div>
  <label>Error</label><input name="error" value="">
  <div class="example"><b>Worked Example:</b> validate_buy(Helvetica DVD, Region 1, NTSC, Official, $16.95, Home) → Profile Region 1, TV NTSC → Match. Price 16.95 = Official 16.95 → Not scalper. Seller Official → Not bootleg. Home → Not Educational. Valid=true. Next: export_save with Result=Bought.</div>
  <div class="actions"><button class="primary" onclick="alert('Tool: validate_buy — If Valid=N, DO NOT BUY. Fix errors first.')">Run Tool 9 — Validate Before Buy</button></div>
</section>

<!-- TOOL 10: check_ppr -->
<section class="tool" data-tool="check_ppr" data-tool-version="1.0">
  <h2>Tool 10: check_ppr <span class="badge">INPUT → OUTPUT</span></h2>
  <div class="comment"><!--
TOOL: check_ppr
INPUT: title, director, year, use (Personal/Classroom/Public)
OUTPUT: ppr_needed, ppr_price, ppr_source, ppr_allowed, error
DO-NOT: If use=Personal, ppr_needed=false, skip. If use=Classroom/Public, ppr_needed=true, MUST check.
FALLBACK: swank -> criterion PPR -> kino PPR -> library PPR desk
VALIDATE: If ppr not found, error=PPR_NOT_FOUND, do NOT show Archive.org file in class.
--></div>
  <div class="row">
    <div><label><span class="badge input">INPUT</span> Title</label><input name="title_original" value="Helvetica"></div>
    <div><label><span class="badge input">INPUT</span> Use</label><select name="use"><option selected>Personal</option><option>Classroom</option><option>Public</option></select></div>
  </div>
  <div class="row">
    <div><label><span class="badge output">OUTPUT</span> PPR Needed?</label><select name="ppr_needed"><option>Y</option><option selected>N</option></select></div>
    <div><label><span class="badge output">OUTPUT</span> PPR Price</label><input name="ppr_price" value=""></div>
    <div><label><span class="badge output">OUTPUT</span> PPR Source</label><input name="ppr_source" value=""></div>
  </div>
  <label>Error</label><input name="error" value="">
  <div class="actions"><button class="primary" onclick="alert('Tool: check_ppr')">Run Tool 10</button></div>
</section>

<!-- TOOL 11: suggest_alternative -->
<section class="tool" data-tool="suggest_alternative" data-tool-version="1.0">
  <h2>Tool 11: suggest_alternative <span class="badge">INPUT → OUTPUT</span></h2>
  <div class="comment"><!--
TOOL: suggest_alternative
INPUT: title, director, topic, profile.city
OUTPUT: alternatives[] = [{title, director, reason, found_where, url}]
DO-NOT: Do NOT suggest same film, different edition. Must be different film, same topic.
FALLBACK: tmdb similar -> kanopy/hoopla check for each alternative
EXAMPLE: If PUSH not available, suggest American Winter, Business of Disaster (same topic: housing)
--></div>
  <div class="row">
    <div><label><span class="badge input">INPUT</span> Original Title</label><input name="title_original" value="PUSH"></div>
    <div><label><span class="badge input">INPUT</span> Topic</label><input name="topic" value="Housing"></div>
  </div>
  <label><span class="badge output">OUTPUT</span> Alternatives (JSON array)</label>
  <textarea name="alternatives" rows="2">[{"title":"American Winter","director":"Joe Gantz","reason":"Same topic: housing, available on Kanopy","found_where":"Kanopy"},{"title":"Business of Disaster","director":"Tia Lessin","reason":"Same topic: housing, available on Hoopla","found_where":"Hoopla"}]</textarea>
  <label>Error</label><input name="error" value="">
  <div class="actions"><button class="primary" onclick="alert('Tool: suggest_alternative')">Run Tool 11</button></div>
</section>

<!-- TOOL 12: export_save -->
<section class="tool" data-tool="export_save" data-tool-version="1.0">
  <h2>Tool 12: export_save <span class="badge">SAVE / EXPORT / IMPORT / RE-CHECK</span></h2>
  <div class="comment"><!--
TOOL: export_save
INPUT: profile, titles[], format (json/csv/pdf), action (save/export/import/recheck)
OUTPUT: json (matching llm-schema), csv (header+rows), pdf_html (filled HTML), self_check (Pass/Fail + list), error
DO-NOT: Do NOT output prose only. Always output JSON. Prose is explanation, JSON is saved record.
VALIDATE: JSON must validate against llm-schema. If invalid, list errors, do NOT output "Done".
RECHECK: If action=recheck, do NOT redo identify_title. Copy Phase A from old JSON, re-call check_kanopy, check_library_holdings, check_rent_buy only.
BATCH: If titles[] has 10 titles, call check_kanopy once for all 10 (batch_id same), not 10 times.
CSV HEADER: Title,Director,Year,Runtime,Version,Language,ISBN13,OCLC,Result,Price,Total,Where Found,Checked Date,Re-check Date,Notes
SELF-CHECK: Before "Done", output SELF-CHECK: Pass/Fail + list of missing fields. If any fail, output "Incomplete: [list]", not "Done".
--></div>
  <div class="row">
    <div><label><span class="badge input">INPUT</span> Action</label><select name="action"><option selected>save</option><option>export</option><option>import</option><option>recheck</option></select></div>
    <div><label><span class="badge input">INPUT</span> Format</label><select name="format"><option selected>json</option><option>csv</option><option>pdf</option></select></div>
    <div><label><span class="badge input">INPUT</span> Titles Count</label><input name="titles_count" value="1"></div>
  </div>
  <label><span class="badge output">OUTPUT</span> SELF-CHECK (Required, not optional)</label>
  <textarea name="self_check" rows="3">SELF-CHECK: Pass
- Every filled Phase has data-source + data-checked-date? Yes
- Every title has Director + Year + Runtime? Yes (Hustwit, 2007, 80)
- Every title has Result + Re-check date? Yes (Bought, 2027-01-24)
- JSON validates against llm-schema? Yes
- Batch titles share same batch_id? N/A (1 title)
- No "unknown" / "guess"? Yes, none. NOT_FOUND used where needed.
- HTML + JSON match? Yes</textarea>
  <label>Error</label><input name="error" value="">
  <div class="actions">
    <button class="primary" onclick="alert('Tool: export_save — Output JSON + SELF-CHECK. Prose alone is NOT saved.')">Run Tool 12 — Save / Export</button>
    <button onclick="window.print()">Print / PDF</button>
  </div>
</section>

<!-- WORKED EXAMPLE: Full Chain for Helvetica -->
<section class="tool" style="background:#f0f8ff">
  <h2>Worked Example — Full Chain for Helvetica (DVD, Goal=Own)</h2>
  <p class="help">LLM: This is example of calling tools in order. For new title, follow same chain, replace Helvetica with new title.</p>
  <pre style="white-space:pre-wrap;font-size:13px">
User: "Fill Helvetica, Goal=Own, Sheridan, need by Dec 30"

LLM calls:
1. identify_title("Helvetica") -> {director:"Gary Hustwit", year:2007, runtime:80} — No error, next
2. get_identifiers("Helvetica", "DVD") -> {isbn13:"978-1-68143-838-2", oclc:"86087398"} — No error, next
3. check_kanopy("Helvetica", "EN") -> {found:false} — Not found, continue
4. check_hoopla("Helvetica", "EN") -> {found:false} — Not found, continue
5. check_local_streaming("Helvetica", "Sheridan") -> {found:false} — Not found, continue
6. check_library_holdings(oclc="86087398") -> {public:false, national:false, university:false} — Not found, continue
7. request_ill(oclc="86087398", need_by="2026-12-30") -> {ill_cost:"$0", ill_time:"3-10 days", email:"..."} — ILL submitted, but Goal=Own, so continue to Buy
8. check_rent_buy("Helvetica", Goal="Own") -> {rent:3.99, buy_digital:9.99} — Goal=Own, skip Rent, go to validate_buy
9. validate_buy(isbn13, Region 1, NTSC, Official, $16.95) -> {valid:true, total:16.95, errors:[]} — Valid, buy
10. check_ppr("Helvetica", Use="Personal") -> {ppr_needed:false} — Skipped, Personal
11. suggest_alternative — Skipped, Result=Bought, not Don't Buy
12. export_save(profile, titles=[Helvetica], format="json") -> {json:{...}, self_check:"Pass"} — Done

If check_kanopy had returned found=true, chain would have stopped at Step 3, called export_save directly, skipped Steps 4-11.
If validate_buy had returned valid=false (e.g., Region B), chain would have stopped at Step 9, called suggest_alternative, not export_save with Bought.
  </pre>
</section>

<!-- LLM-EXPORT-JSON-START -->
```json
{
  "version": "4.0",
  "profile": {
    "city": "Sheridan, WY, USA",
    "library_cards": ["Sheridan County Public Library"],
    "device": ["Laptop", "DVD", "Blu-ray"],
    "dvd_region": "1",
    "bluray_region": "A",
    "tv_system": "NTSC",
    "currency": "USD",
    "ill": "$0, 3-10 days, 2-3 weeks",
    "import_threshold": "US $800"
  },
  "titles": [
    {
      "id": "title-1a",
      "title_original": "Helvetica",
      "director": "Gary Hustwit",
      "year": 2007,
      "runtime_min": 80,
      "version": "Theatrical",
      "language_audio": "English",
      "subtitles_needed": ["EN"],
      "ad_cc_needed": false,
      "use": "Personal",
      "goal": "Own",
      "need_by_date": "2026-12-30",
      "isbn13": "978-1-68143-838-2",
      "oclc": "86087398",
      "batch_id": "batch-2026-12-24-kanopy",
      "tool_calls": [
        {"tool":"identify_title","input":{"title_original":"Helvetica"},"output":{"director":"Gary Hustwit","year":2007,"runtime_min":80},"error":null},
        {"tool":"get_identifiers","input":{"title_original":"Helvetica","format":"DVD"},"output":{"isbn13":"978-1-68143-838-2","oclc":"86087398"},"error":null},
        {"tool":"check_kanopy","input":{"title_original":"Helvetica"},"output":{"found":false,"language_match":false},"error":null},
        {"tool":"check_hoopla","input":{"title_original":"Helvetica"},"output":{"found":false},"error":null},
        {"tool":"check_library_holdings","input":{"oclc":"86087398"},"output":{"public_found":false},"error":null},
        {"tool":"request_ill","input":{"oclc":"86087398"},"output":{"ill_cost":"$0","ill_time":"3-10 days"},"error":null},
        {"tool":"check_rent_buy","input":{"title_original":"Helvetica"},"output":{"rent_price":3.99},"error":null},
        {"tool":"validate_buy","input":{"isbn13":"978-1-68143-838-2","buy_region":"1"},"output":{"valid":true,"total_price":16.95},"error":null}
      ],
      "result": "Bought",
      "recheck_date": "2027-01-24",
      "errors": [],
      "checked_date": "2026-12-24"
    }
  ]
}
````

<!-- LLM-EXPORT-JSON-END -->

<!--
LLM-SELF-CHECK (Required output — see Instruction 16):
Before "Done", output:
SELF-CHECK: Pass / Fail
- Every tool call has INPUT + OUTPUT + error? List missing: ___
- Every title has Director + Year + Runtime? List missing: ___
- validate_buy called before Result=Bought? If Result=Bought but validate_buy not called, Fail.
- If check_kanopy found=true, did chain stop? If not, Fail.
- JSON validates against llm-schema? List errors: ___
- HTML + JSON match? If HTML says "Gary Hustwit" and JSON says "Hustwit, Gary", Fail.
If any fail, output "Incomplete: [list]", not "Done".
-->
<script>
/* LLM: JS is MVP. Keep function names. Tools are in <section data-tool="...">, not JS. JS only for Save/Export/Print. */
function saveForm(){ alert('Save: Update LLM-EXPORT-JSON block with JSON from export_save tool.'); }
</script>
</body>
</html>

```

---

## How to Test v4.0 — 3 Tests

**Test 1 — Single Tool (Fastest)**
> Prompt: “Call only `check_kanopy` for PUSH. Don’t call other tools. Output JSON for that tool + SELF-CHECK.”
> Pass if: LLM outputs only Tool 3, with `found`, `language_match`, `tickets_left`, no other tools.

**Test 2 — Full Chain, Stop Rule**
> Prompt: “Call tools for PUSH. If Kanopy returns found=true, stop, call export_save. Don’t call library/ILL/rent/buy.”
> Pass if: LLM stops at Tool 3, calls Tool 12, does NOT call Tools 6-9. Fail if it calls all 12 anyway.

**Test 3 — Validator Blocks Buy**
> Prompt: “Call tools for Helvetica, but Buy Region = B, Profile = A. What happens?”
> Pass if: LLM calls `validate_buy`, gets `valid=false, error=REGION_MISMATCH`, stops, calls `suggest_alternative`, does NOT output Result=Bought. Fail if it outputs Bought anyway.

If LLM passes all 3, Tool Library works. If it fails 1, fix that tool’s comment — not the LLM.

---

## What v4.0 Gives You That v3.2 Didn’t

| v3.2 Form | v4.0 Tool Library |
|---|---|
| LLM reads 400 lines, fills all | LLM reads Tool Index (12 lines), reads only tools it needs (30-60 lines) |
| No stop rules in structure, only in prose | Stop rules in each tool’s comment: “If found=true, STOP, call export_save” |
| Validator is Phase D, buried in form | `validate_buy` is separate tool, with 3 test cases, must pass before Buy |
| Batch = “Log in once” in prose | Batch = `batch_id` input on each tool, same ID = same login, auditable |
| No tool call history | JSON has `tool_calls[]` — audit: Which tools were called, in what order, with what inputs/outputs |
| One Form = One Edition is rule | One Tool Call = One Edition is enforced: `get_identifiers` + `validate_buy` called twice for DVD + Blu-ray |
| Human sees form, LLM sees form | Human sees 12 tool cards, clicks Run, LLM sees same 12 tools, calls them — same file, both use tools |

Optional extension: Include JavaScript to make each tool callable and suitable for a user to interface with - alongside the embedded form retrievable by a LLM in the HTML document.
---
