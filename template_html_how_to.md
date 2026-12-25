### How to use it for your next domain

**1. Rename the tools** — change `data-tool` + `TOOL:` + `NEXT:` + head chain. Example for a book triage library:

```
identify_item -> check_source -> validate_item -> export_save
  becomes
identify_book -> check_library -> validate_purchase -> export_save
```

**2. Edit 3 places only:**

| Place | What to change |
| --- | --- |
| Tool sections | `INPUT / OUTPUT / VALIDATE / STOP / LOOKUP / NEXT / DO-NOT / EXAMPLE / TEST` in the comment, plus the `name="..."` inputs |
| `VALIDATORS` | Replace `CHECK_A_FAILED / CHECK_B_FAILED / PRICE_TOO_HIGH` with your codes |
| `LOOKUPS` | Replace `search_web / search_catalog / source_site` with your URL builders |
| `doExport()` | Replace SELF-CHECK rules with your domain rules |

**3. Add a tool** — copy any `<section data-tool>`, change `data-tool` + `data-chain-order` + comment. No JS edit.

**4. Test it:**

1. Run Tool 1 → Tool 2 with Found = `Y` + Match = `Y` → should STOP and jump to export
2. Run Tool 3 with Price = `100`, Official = `10` → should BLOCK with `PRICE_TOO_HIGH`
3. Run Tool 4 → SELF-CHECK + JSON should show `valid`, `errors`, and all `tool_calls`
A second starter — e.g. `template-batch.html` — with the batch table + overrides + presets already wired in, so you don’t have to re-add them for the next multi-item domain.
