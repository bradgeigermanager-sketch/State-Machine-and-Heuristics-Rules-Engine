Perfect — this is the right way to think about it. Don't pick *one* format. Build a **hub** that can losslessly (or near-losslessly) translate to any **spoke**.

Here's the comparison first, then the hub that makes translation possible.

## 1. The 5 formats, compared

|  | **brAIn** | **Synapse** | **Link** | **second-brain** | **DreamFly / `.mind`** |
| --- | --- | --- | --- | --- | --- |
| **Core idea** | Shared brain in one file, modeled on neuroscience | Personal memory OS with typed, versioned facts | Plain markdown wiki = memory, human-approved | Obsidian vault as agent memory | A person as a portable `.mind` file |
| **Storage** | Single SQLite `agent.brain` in `~/.brain` | SQLite WAL, `~/.synapse/synapse.db`, binary Float32 vectors | Plain Markdown files in `raw/` + `wiki/` | Plain Markdown in Obsidian vault | Structured `.mind` container |
| **Memory types** | 5 types: working, episodic, semantic, procedural, contact | 3 types: episodic / semantic / procedural via `memory_write` | Preferences, decisions, facts, project context as reviewable memories | Procedural, semantic, episodic split across folders | Cognition, memory, values, linguistic personality |
| **Time model** | Decay + promotion via "sleep cycle" consolidation | Bi-temporal: `validFrom` / `validUntil`, `asOf` recall, supersession preserves history | Review-gated, git-diffable, stale-check vs repo | Daily notes = episodic timeline | Versioned snapshot of a person |
| **Retrieval** | Embeddings + semantic similarity | Hybrid: 0.40 vector + 0.20 keyword + importance + confidence + recency - decay - conflict, + 2-hop spreading activation | Deterministic, no LLM in memory layer; compact query packets | Wikilinks + search | Load whole file into LLM context / fine-tune |
| **Human control** | Daemon auto-processes | Feedback: helpful / stale / wrong, audit trail | **Strongest:** nothing durable without approval; rules enforced before tool calls | Human edits markdown directly | Human authors / curates `.mind` |
| **Superpower** | Cross-agent portability | Correctness over time: what was true *then* vs *now* | Inspectability + provable locality | Simplest, most hackable | Portability of *identity*, not just facts |
| **Weakness** | Opaque SQLite, small / new project | Complex, code-heavy | No auto-consolidation, no decay | No decay, conflict, or confidence | No standard schema yet, mostly vision |

**Key insight:** They all disagree on *storage*, but they agree on *semantics*. Every one of them is storing some version of:

> **Who / What + What happened / What is true / How to act + When + How sure + Where it came from**

That's your hub.

## 2. The Hub: Canonical Memory Unit (CMU)

Don't translate format-to-format (that’s N² converters). Translate **format → hub → format**. That’s N converters.

Define one unit that can hold *any* of them without losing meaning:

```yaml
# Canonical Memory Unit - the hub
id: cmu_2026-12-29_001
type: semantic | episodic | procedural | working | contact | belief | value
# ^ brAIn has 5, Synapse has 3, Link/second-brain imply 3, DreamFly adds belief/value
#   -> hub is a superset, spokes just ignore fields they don't use

subject: "me"              # who this is about
predicate: "prefers"        # optional, for graph spokes
object: "TypeScript over Python for tooling"
content: |
  I prefer TypeScript for tooling because...
  Reasoning trace: 1. ... 2. ... Conclusion: ...

provenance:
  source: "conversation 2026-12-29" | "journal" | "email"
  source_id: "..."
  author: "me" | "agent" | "other: Sarah"

temporal:
  occurred_at: 2026-12-29T14:00:00Z
  valid_from: 2026-12-29
  valid_until: null          # Synapse needs this, others ignore it
  created_at: 2026-12-29T14:05:00Z

epistemics:
  confidence: 0.8            # 0-1
  status: active | superseded | disputed | archived
  supersedes: cmu_2026-01-01_042  # for Synapse / brAIn

relations:
    - { to: cmu_..., edge: supports | contradicts | part_of | related_to | supersedes }
    - { to: "person:Sarah", edge: involves }

tags: [work, coding, preference]
importance: 0.7
decay: { rate: 0.02, last_accessed_at: ... }  # brAIn / PINCH need this
```

This is your **interlingua**. If a spoke can't represent a field, you don't delete it — you **stash it in the hub** and restore it on round-trip.

## 3. How each spoke maps to the hub

### brAIn → Hub
- `working` → `type: working`
- `episodic` → `type: episodic` + `temporal.occurred_at`
- `semantic` → `type: semantic`
- `procedural` → `type: procedural` + `content` as if-then rule
- `contact` → `type: contact` + `subject: person:X`
- Consolidation / decay → `epistemics.confidence` + `decay.rate`
- **Loss on export:** brAIn's emergent skills and daemon state. Keep those as `procedural` + a `meta: brain_daemon_state` attachment in hub.

### Synapse → Hub
- This is the *easiest* mapping, because Synapse already thinks this way.
- `memory_write(type, content, entityKey)` → `type`, `content`, `subject+predicate+object` from `entityKey`
- `validFrom / validUntil` → `temporal.valid_from / valid_until`
- Trust qualifier → `epistemics.status + confidence`
- `supersedes` edge → `epistemics.supersedes`
- **Loss on export:** Synapse's retrieval score formula and 2-hop activation. Those are *retrieval* logic, not memory. Don't try to export them — re-implement retrieval per spoke.

### Link → Hub
- One markdown file → one or more CMUs. Parse frontmatter for metadata, body for `content`.
- `raw/` → `provenance.source = raw`, `status = unreviewed`
- `wiki/` page → `type: semantic`, `subject` = page title
- Reviewed memory → `status: active`, `provenance.author = me`
- Rule memory (`deny write: migrations/**`) → `type: procedural` + `content` as rule
- **Loss on export:** Link's approval workflow and receipts. In hub, store as `provenance.approved_by`, `provenance.approved_at`.

### second-brain → Hub
- `90_Daily/` → `type: episodic`
- `10_Research/`, `people/` → `type: semantic`
- `CLAUDE.md`, `99_Templates/` → `type: procedural`
- Wikilinks `[[Sarah]]` → `relations: [{to: person:Sarah, edge: involves}]`
- **Loss on export:** Folder structure itself. In hub, store as `tags: [folder:90_Daily]` so you can rebuild the vault exactly.

### DreamFly `.mind` → Hub
- `values` → `type: value`
- `beliefs` → `type: belief` + `content` = belief + evidence + reasoning trace
- `linguistic personality` → `type: procedural` + a special `style` block: voice, sentence length, argument style, failure modes
- `memory` → split into episodic / semantic as above
- **Loss on export:** Fine-tuning weights. The hub is *text*, not weights. That's intentional — text is the portable layer.

## 4. Hub → Spoke: What you emit

| Target | Emit this from hub |
| --- | --- |
| **brAIn** | Insert rows into SQLite `agent.brain`, set `type` to its 5 types, map `belief/value` → `semantic`, `style` → `procedural` |
| **Synapse** | Call `memory_write` with `type`, `content`, `entityKey = subject.predicate`. If `valid_until` is set, create superseding CMU. |
| **Link** | One `.md` file per CMU (or per entity). Frontmatter = hub metadata. Body = content. Put unreviewed in `raw/`, reviewed in `wiki/`. |
| **second-brain** | Route by `type` to folder: episodic → `90_Daily/`, semantic → `10_Research/`, procedural → `CLAUDE.md` / templates. Rebuild wikilinks from `relations`. |
| **DreamFly** | Bundle all CMUs for one person into one `.mind` JSON/YAML. Group by `type`: beliefs, values, style, episodic, semantic, procedural. |

## 5. The 3 rules that make translation actually work

**1. Hub is superset, spokes are views**
Never design hub to fit the *smallest* spoke. If Synapse doesn't have `style`, that's fine — hub keeps it, Synapse just ignores it on import and gets it back on export.

**2. Never delete on supersession**
Synapse gets this right: new value supersedes old, but old stays with `validUntil` stamped. Do this in hub for *all* spokes. Link's git history does this implicitly; brAIn's decay does it probabilistically. Hub makes it explicit.

**3. Separate memory from retrieval**
Vector scores, spreading activation, decay curves, approval workflows — those are *spoke behavior*. Hub stores only: content, time, confidence, relations, provenance. Retrieval is re-derived per spoke.

## 6. Minimal converter you can build this week

```python
# pseudocode - 3 functions per spoke, not N x N
def to_hub(spoke_data, spoke_name) -> list[CMU]: ...
def from_hub(cmus, spoke_name) -> spoke_data: ...

# Then:
# Link -> Hub -> Synapse
cmus = to_hub(link_files, "link")
synapse_db = from_hub(cmus, "synapse")

# Synapse -> Hub -> .mind
cmus = to_hub(synapse_db, "synapse")
mind_file = from_hub(cmus, "dreamfly")
```

Start with just **Link ↔ Hub ↔ Synapse**, because Link is the most human-readable (markdown) and Synapse is the most temporally correct (bi-temporal). If those two round-trip cleanly, brAIn, second-brain, and DreamFly are just new emitters.
