# SOP: ORIGINAL-UNIVERSE RECONSTRUCTION
**Classification:** ARCHIVIST / MILITARY ANALYST USE  
**Goal:** Estimate who was present originally, before any time travel, from ancestor-descendant records + DNA.  
**Principle:** [Consilience](https://en.wikipedia.org/wiki/Consilience) — “Evidence from independent, unrelated sources can [converge]” — plus [Triangulation](https://abstractopedia.org/primes/triangulation/concise/) — “Confirmation of a proposition using two or more independent measures.”

**Do NOT merge sources until P4. Do NOT trust a single tree.**

---

## P0 — WITNESS CATALOG
**Input:** All record collections.  
**Do:**
- [ ] List each collection as a separate **fond** — church, military, tax, land, family bible = separate Witness IDs: W1, W2, W3...
- [ ] For each fond, record: creator, date range, language, missing pages, handwriting changes, known copy history.
- [ ] Preserve [Original Order](https://en.wikipedia.org/wiki/Original_order) — “A group of records should be maintained in the same order as they were placed by the record's creator.” Do NOT re-sort alphabetically.
- [ ] Record [Provenance](https://libraryguides.unh.edu/special-collections-and-archives/how-are-archives-organized) — who created / held / copied it.

**Output:** `witness_catalog.csv` — `W-ID | creator | dates | gaps | notes`

**⛔ STOP IF:** You have only 1 fond for a whole population. You have 1 witness, not many. You cannot do stemma. Go find more fonds.

**Repo:** None — this is archival work.

---

## P1 — ENTITY RESOLUTION: Who is who?
**Input:** `witness_catalog.csv` + raw mentions.  
**Do:**
- [ ] Normalize: lowercase, strip titles, standardize spelling variants, parse dates to ISO, parse places to gazetteer.
- [ ] Block: Only compare records that *could* match — same 20-year birth window + same region + same parents’ first names.
- [ ] Score: Name + birth date + spouse + children + place + occupation. Rare surname match = high weight. Common first name = low weight.
- [ ] Cluster: Score > threshold → one **Person-Entity** `P-####`. Grey zone → human review.
- [ ] Flag: No childhood / no witnesses / no godparents / too-perfect matches → `LEGEND_CANDIDATE`.

**Output:** `person_entities.csv` — `P-ID | all mentions | confidence | legend_flag`

**⛔ STOP IF:** Merge rate > 95% perfect, or split rate > 10% uncertain. Your blocking / scoring is wrong. Re-tune.

**Repos:**
- Small / ML-assisted: [dedupeio/dedupe](https://github.com/dedupeio/dedupe) — “A python library for accurate and scalable fuzzy matching, record deduplication and entity-resolution.”
- Large / probabilistic: [Splink](https://github.com/moj-analytical-services/splink) — “A Python package for probabilistic record linkage (entity resolution) that allows you to deduplicate and link records from datasets that lack unique identifiers.”

**Pseudocode:**

```
for each mention m:
  m_norm = normalize(m)
  candidates = block(m_norm)  # same window + region + parents
  for c in candidates:
    score = weighted_match(m_norm, c)
    if score > HIGH: merge(m, c)
    elif score > LOW: human_review(m, c)
    else: separate
assign P-ID to each cluster
```

---

## P2 — PEDIGREE DAG + TIME-SLICES
**Input:** `person_entities.csv`  
**Do:**
- [ ] Link: `child → mother + father` using only P1-passed records.
- [ ] Build **pedigree DAG** — [Pedigrees are DAGs](https://pmc.ncbi.nlm.nih.gov/articles/PMC3311099/). One person can appear in multiple places = [Pedigree Collapse](https://en.wikipedia.org/wiki/Pedigree_collapse) — “A single individual may occupy multiple places in the binary tree.”
- [ ] For each living person, extract **Line-Set** = all ancestors + all descendants.
- [ ] Time-slice: For each T in [2026, 2000, 1900, 1850, 1800, 1750...], extract `Slice(T)` = everyone alive at T in that Line-Set.
- [ ] Closure check: For every person in Slice(T), are both parents in Slice(T-25) or earlier? For every couple, are all children in later slices? If not, mark `GAP`.

**Output:** `line_sets/` + `slices.csv` — `T | Line-ID | P-IDs alive`

**⛔ STOP IF:** A Slice has a person with no parents and no childhood, and you assumed complete records. That is not a gap. That is an insertion. Flag `INSERTION_CANDIDATE`, do not fill it in.

**Repos:**
- [Genopop/geneakit](https://github.com/Genopop/geneakit) — “A set of functions for pedigree analysis in Python, based on the functionality of GENLIB for R.”
- [Narasimhan-Lab/repare](https://github.com/Narasimhan-Lab/repare) — Pedigree reconstruction from pairwise kinship, fault-tolerant.
- [bourgeron-lab/pypedigree](https://github.com/bourgeron-lab/pypedigree) — Consistent pedigree visualisation across families.

**Pseudocode:**

```
dag = build_dag(person_entities)  # nodes=P-ID, edges=parent->child
for person in living:
  line_set[person] = ancestors(person) ∪ descendants(person)
for T in times:
  for line in line_sets:
    slice[T][line] = {p in line if alive(p, T)}
    check_parent_closure(slice[T][line])
    check_child_closure(slice[T][line])
```

---

## P3 — COLLATION: Variant Units
**Input:** `person_entities.csv` + `witness_catalog.csv`  
**Do:**
- [ ] Define **variant unit** = one fact that can vary: `U1 = Mara’s father`, `U2 = Mara’s birth year`, `U3 = Mara’s spouse`, `U4 = Tomas’s death place`.
- [ ] For each witness W, record its reading per unit. Ignore spelling variants. Keep substantive variants.
- [ ] Build **collation table**: rows = witnesses, columns = variant units, cells = readings.

**Output:** `collation.csv` — `W-ID | U1 | U2 | U3 | ...`

**⛔ STOP IF:** >50% of variants are spelling only. You defined units too narrowly. Redefine to substantive facts only.

**Repo:**
- [interedition/collatex](https://github.com/interedition/collatex) — “Software for Collating Textual Sources” / “to support the production of a critical apparatus or the stemmatical analysis of a text's genesis.” Feed person-facts as tokens, get variant table.

**Pseudocode:**

```
units = [father, birth_year, spouse, death_place, ...]
for W in witnesses:
  for U in units:
    collation[W][U] = reading(W, U)  # or NULL if W is silent
```

---

## P4 — STEMMA + RECENSION: Group, Contamination, Archetypes
**Input:** `collation.csv`  
**Do:**
- [ ] **Conjunctive errors:** Find distinctive, unlikely-to-repeat-twice errors shared by 2+ witnesses. Group them → same family / hyparchetype.
    - [Error — stemmatology](https://www.sglp.uzh.ch/static/MLS/stemmatology/Error_229150002.html): “Conjunctive errors indicate a common ancestor, that is they allow witnesses to be grouped together into families.”
- [ ] **Separative errors:** Find errors in W1 that W2 could not have corrected by guessing. Then W2 is independent of W1.
    - [Error, indicative](https://wiki.helsinki.fi/xwiki/bin/view/stemmatology/Error, indicative or significant/): Significant errors encompass both separative and conjunctive errors.
- [ ] **Build family stemmata:** For each family, tree → hyparchetype → archetype `ω_family`.
- [ ] **Contamination check:** Witness shares conjunctive errors with **TWO** families → mark `CONTAMINATED`. Do NOT force into one tree. Draw as network node with 2 parents.
    - [Contamination](https://en.wikipedia.org/wiki/Contamination_(textual_criticism)): “A manuscript... incorporates readings from multiple source texts, rather than following a single line of transmission.”
- [ ] **Group families into recensions:**
    - R1 = families with Diversion 1
    - R2 = families with Diversion 1 + 2
    - R3 = families with no diversion (control)
- [ ] **Reconstruct archetype per recension:** `ω_R1`, `ω_R2`, `ω_R3`.
- [ ] **Compare archetypes:**
    - `O = ω_R1 ∩ ω_R2 ∩ ω_R3` → likely Original
    - `D1 = ω_R1 \ O` → Diversion 1
    - `D2 = ω_R2 \ O` → Diversion 2

**Output:** `stemma.dot` + `archetype_comparison.csv` — `Unit | ω_R1 | ω_R2 | ω_R3 | Verdict (O / D1 / D2 / Conflict)`

**⛔ STOP IF:** You forced a contaminated witness into a tree. That corrupts the archetype. Remove it, rebuild as network.

**Repos:**
- [Jean-Baptiste-Camps/stemmatology](https://github.com/Jean-Baptiste-Camps/stemmatology) — “Stemmatology: an R package for the computer-assisted analysis of textual traditions.” `PCC.Stemma`: “Building the Stemma Codicum.”
- [jjmccollum/open-cbgm](https://github.com/jjmccollum/open-cbgm) — “Fast, compact, open-source, TEI-compliant C++ implementation of the Coherence-Based Genealogical Method (CBGM).” Best for open / contaminated recensions — no forced tree.
- [rbturnbull/stemmadot](https://github.com/rbturnbull/stemmadot) — “Visualization of STEMMA phylogenetic output.” STEMMA = phylogenetic tool for textual traditions with contamination.
- [stemmatic/stemma](https://github.com/stemmatic/stemma) — STEMMA engine behind stemmadot.

**Pseudocode:**

```
families = group_by_conjunctive_errors(collation)
for family in families:
  stemma[family] = build_tree(family)
  archetype[family] = reconstruct(stemma[family])
contaminated = find_witnesses_with_errors_from_2_families(collation)
mark_network(contaminated)  # do not force into tree
recensions = group_families_by_shared_diversions(families)
for R in recensions:
  omega[R] = intersect(archetypes in R)
O = intersect(omega.values())
```

---

## P5 — BIOLOGY CROSS-CHECK: Clock + Network + Ancestral
**Input:** DNA data + `archetype_comparison.csv`  
**Do:**
- [ ] Build [**Phylogenetic Network**](https://en.wikipedia.org/wiki/Phylogenetic_network) — “Employed when reticulation events such as hybridization, horizontal gene transfer, recombination... are believed to be involved.” Not just a tree.
- [ ] Build [**Consensus Tree**](https://algorithm.tamnd.com/consensus-tree/) — “Takes a set of phylogenetic trees on the same taxa and asks for one tree that summarizes them.” Majority-rule: keep clusters in >50% of trees.
- [ ] **Molecular Clock:** [Molecular Clock](https://en.wikipedia.org/wiki/Divergence_times) — “Uses the mutation rate... to deduce the time... when two or more life forms diverged.” Compare paper MRCA date vs. DNA MRCA date.
- [ ] **Ancestral Reconstruction:** [Ancestral Reconstruction](https://en.wikipedia.org/wiki/Ancestral_reconstruction) — “Extrapolation back in time from measured characteristics... to their common ancestors.” Reconstruct ancestor using *only* clean lines. Compare grafted lines to it.

**Output:** `bio_check.csv` — `Unit | Paper Archetype | DNA Archetype | Clock Date | Verdict (Agree / Disagree >100y / Conflict)`

**⛔ STOP IF:** Paper says MRCA 1800, DNA says MRCA 1400, and you ignore it. That is a hard contradiction. Audit that line before proceeding to P6.

**Repos:**
- [nholtgrefe/phylozoo](https://github.com/nholtgrefe/phylozoo) — “PhyloZoo is an open-source Python framework... for phylogenetic network analysis.”
- [neherlab/treetime](https://github.com/neherlab/treetime) — “Maximum likelihood inference of time stamped phylogenies and ancestral reconstruction.”
- [sculab/RASP](https://github.com/sculab/RASP) — “Reconstruct Ancestral State in Phylogenies.”
- [Zsailer/pyasr](https://github.com/Zsailer/pyasr/) — “Ancestral Sequence Reconstruction in Python.”
- [MaoYafei/TREEasy](https://github.com/MaoYafei/TREEasy) — Alignment → gene trees → species trees → networks.

---

## P6 — ORIGINAL ESTIMATE: Set Comparison + Final Verdict
**Input:** `slices.csv` + `archetype_comparison.csv` + `bio_check.csv`  
**Do:**
- [ ] For each T, compute:
    - `Verified(T) = Slice_A ∩ Slice_B ∩ ... ∩ Slice_N`
    - `Claimed(T) = Slice_A ∪ Slice_B ∪ ... ∪ Slice_N`
    - `Suspect(T) = Claimed(T) \ Verified(T)`
    - [Set Operations](https://openstax.org/apps/rex/portal/martinsville-isd-portal/books/contemporary-mathematics/pages/1-key-concepts): Intersection = in both, Union = in either, Difference = in A not B.
- [ ] For each T, compute: `O(T) = ω_R1(T) ∩ ω_R2(T) ∩ ω_R3(T)`
- [ ] Demographic check: Does O(T) grow/shrink plausibly? Use [Population Reconstruction](https://en.wikipedia.org/wiki/Population_reconstruction) — “Using records... the size and composition of families... is determined.”
- [ ] Write conclusion to [Genealogical Proof Standard](https://www.ancestoros.com/guides/genealogical-proof-standard): “Reasonably exhaustive research, complete and accurate source citations, thorough analysis and correlation, resolution of conflicting evidence, and a soundly reasoned, coherently written conclusion.”

**Output:** `original_estimate.csv` — `T | Verified(T) | Claimed(T) | Suspect(T) | O(T) | Confidence`

**Confidence scale:**
- **Original — High:** Verified = Claimed, paper = DNA, stemma independent, prosopography normal.
- **Likely Original:** Verified ≈ Claimed, 1 minor conflict resolved.
- **Audit:** Verified < Claimed, or paper ≠ DNA, or contamination present.
- **Likely Diverted:** Suspect set non-empty, graft / conflation detected, [Prosopography](https://en.wikipedia.org/wiki/Prosopographical) — “Collective biography” — shows social invisibility.

**⛔ STOP IF:** You claim “Original” with only one recension. You need at least 2 independent recensions + 1 control (R3) to claim O. Otherwise, verdict = Audit.

**Pseudocode:**

```
for T in times:
  Verified[T] = intersect(slices[T].values())
  Claimed[T] = union(slices[T].values())
  Suspect[T] = Claimed[T] - Verified[T]
  O[T] = intersect([omega_R1[T], omega_R2[T], omega_R3[T]])
  if Verified[T] == Claimed[T] and bio_check[T] == Agree:
    verdict[T] = "Original - High"
  elif Suspect[T]:
    verdict[T] = "Audit - Suspect: " + Suspect[T]
  else:
    verdict[T] = "Likely Original"
write_original_estimate(T, Verified, Claimed, Suspect, O, verdict)
```

---

## One-line summary to put on the wall

> **Original = Intersection of all independent recensions at each time-slice, after removing contaminated witnesses, where paper, DNA, and social embedding all agree.**


Here is the pure-relationship version. No `birth_time`. No dates. No labels. Only `Person`, `Edge`, and `Graph`. Everything is derived from structure alone.

```text
// ============================================================
// PURE RELATIONSHIP LOOP-PEELER
// No birth years. No labels. No timestamps.
// Input: Definitive parent -> child edges, all the way to species origin.
// Output: Original DAG + ordered list of travelers.
// ============================================================
// Core principle:
//  Normal pedigree = DAG (Directed Acyclic Graph)
//  Traveler = creates a directed cycle
//  Peeling = find cycles, find who closes them, cut them, repeat
// ============================================================

// ------------------------------------------------------------
// 1. DATA STRUCTURES - NO TIME FIELD
// ------------------------------------------------------------

struct Person {
    id: string
    // No birth_time. No death_time. No labels.
    // Identity is only the id. Relationships do all the work.
}

struct Edge {
    parent_id: string
    child_id: string
    // type is optional. "mother" / "father" is helpful but not required.
    // For pure structure, we only need parent -> child direction.
    type: string | None  // "mother", "father", or None
}

struct Graph {
    persons: dict[string, Person]      // id -> Person
    edges: list[Edge]
    parents: dict[string, list[string]]   // child_id -> [parent_ids]
    children: dict[string, list[string]] // parent_id -> [child_ids]

    function add_person(p: Person):
        if p.id not in persons:
            persons[p.id] = p
            parents[p.id] = []
            children[p.id] = []

    function add_edge(e: Edge):
        // Ensure nodes exist
        add_person(Person(e.parent_id))
        add_person(Person(e.child_id))
        // Avoid duplicate edges
        if e not in edges:
            edges.append(e)
            parents[e.child_id].append(e.parent_id)
            children[e.parent_id].append(e.child_id)

    function remove_edge(e: Edge):
        edges.remove(e)
        parents[e.child_id].remove(e.parent_id)
        children[e.parent_id].remove(e.child_id)

    function remove_person(id: string):
        // Remove all edges incident to this person, then person
        for e in list(edges):
            if e.parent_id == id or e.child_id == id:
                remove_edge(e)
        del persons[id]
        del parents[id]
        del children[id]

    function copy() -> Graph:
        // Deep copy
        new_g = Graph()
        for p in persons.values():
            new_g.add_person(Person(p.id))
        for e in edges:
            new_g.add_edge(Edge(e.parent_id, e.child_id, e.type))
        return new_g
}

struct LineOfDescent {
    descendant_id: string
    // Chain from descendant backward: [child, parent, grandparent, ... founder]
    // No dates. Only IDs in ancestor order.
    ancestor_chain: list[string]
}

struct TravelerRecord {
    traveler_id: string
    scc_size_at_peel: int
    scc_members: set[string]
    // The cycle-closing edges we cut
    cut_edges: list[Edge]
}

// ------------------------------------------------------------
// 2. BASIC GRAPH HELPERS - NO TIME
// ------------------------------------------------------------

function get_ancestors(G: Graph, start_id: string) -> set[string]:
    // All nodes reachable by following parent edges backward
    // In a DAG, this terminates. In a graph with cycles, visited prevents infinite loop.
    visited = set()
    stack = [start_id]
    while stack not empty:
        node_id = stack.pop()
        for parent_id in G.parents[node_id]:
            if parent_id not in visited:
                visited.add(parent_id)
                stack.append(parent_id)
    return visited

function get_descendants(G: Graph, start_id: string) -> set[string]:
    // All nodes reachable by following child edges forward
    visited = set()
    stack = [start_id]
    while stack not empty:
        node_id = stack.pop()
        for child_id in G.children[node_id]:
            if child_id not in visited:
                visited.add(child_id)
                stack.append(child_id)
    return visited

function induced_subgraph(G: Graph, node_ids: set[string]) -> Graph:
    sub = Graph()
    for nid in node_ids:
        sub.add_person(Person(nid))
    for e in G.edges:
        if e.parent_id in node_ids and e.child_id in node_ids:
            sub.add_edge(e)
    return sub

// ------------------------------------------------------------
// 3. CYCLE DETECTION - REPLACES TIME VIOLATION
// ------------------------------------------------------------
// In normal pedigree, there are NO directed cycles.
// A cycle means: A is ancestor of B AND B is ancestor of A.
// That is impossible without a traveler.

function find_strongly_connected_components(G: Graph) -> list[set[string]]:
    // Tarjan's algorithm. Returns list of SCCs.
    // Each SCC is a set of Person IDs.
    // SCC size 1 with no self-loop = normal.
    // SCC size > 1 = loop. Contains at least one traveler.
    // Implementation of Tarjan is standard, omitted for brevity.
    // You can use any library: networkx.strongly_connected_components, etc.
    return tarjan_scc(G)

function has_cycle(G: Graph) -> bool:
    sccs = find_strongly_connected_components(G)
    for scc in sccs:
        if len(scc) > 1:
            return True
        // Self-loop: person is their own parent, also a cycle
        node_id = list(scc)[0]
        if node_id in G.children[node_id]:
            return True
    return False

function find_all_big_sccs(G: Graph) -> list[set[string]]:
    sccs = find_strongly_connected_components(G)
    big = []
    for scc in sccs:
        if len(scc) > 1:
            big.append(scc)
    return big

// ------------------------------------------------------------
// 4. CONDENSATION - REPLACES BIRTH-TIME SORT
// ------------------------------------------------------------
// Collapse each SCC into a super-node.
// Result is ALWAYS a DAG, even with travelers.
// Topological order of condensed graph = partial order replacement for dates.

function condense(G: Graph) -> (Graph, dict[string, string]):
    // Returns condensed graph + mapping person_id -> super_node_id
    sccs = find_strongly_connected_components(G)
    person_to_super = {}
    condensed = Graph()

    for i, scc in enumerate(sccs):
        super_id = "SCC_" + str(i)
        condensed.add_person(Person(super_id))
        for person_id in scc:
            person_to_super[person_id] = super_id

    for e in G.edges:
        super_parent = person_to_super[e.parent_id]
        super_child = person_to_super[e.child_id]
        if super_parent != super_child:
            condensed.add_edge(Edge(super_parent, super_child))

    return condensed, person_to_super

function topological_sort(G: Graph) -> list[string]:
    // Kahn's algorithm. Works only if G is a DAG.
    // For condensed graph, it always works.
    // For original graph with cycles, it will fail - that failure is the signal.
    indegree = {}
    for pid in G.persons:
        indegree[pid] = len(G.parents[pid])

    queue = [pid for pid, deg in indegree.items() if deg == 0]
    result = []

    while queue not empty:
        node_id = queue.pop(0)  // deterministic: sort queue for stable order
        result.append(node_id)
        for child_id in G.children[node_id]:
            indegree[child_id] -= 1
            if indegree[child_id] == 0:
                queue.append(child_id)

    if len(result) != len(G.persons):
        // Graph has a cycle, topological sort impossible
        return None
    return result

// ------------------------------------------------------------
// 5. FIND TRAVELER INSIDE AN SCC - PURE STRUCTURE
// ------------------------------------------------------------
// Traveler = person whose removal breaks the SCC.
// Without T, the loop opens. Without anyone else, loop remains.

function find_travelers_in_scc(G: Graph, scc: set[string]) -> list[string]:
    candidates = []

    for T_id in sorted(scc):  // sorted for determinism
        G_minus_T = G.copy()
        G_minus_T.remove_person(T_id)

        // Recompute SCCs in the whole graph after removal
        // If the original SCC is now broken into size-1 pieces, T was key
        new_sccs = find_strongly_connected_components(G_minus_T)

        // Check: are all members of original SCC now in size-1 SCCs?
        // (excluding T, which is gone)
        still_looped = False
        for new_scc in new_sccs:
            if len(new_scc) > 1:
                // If new SCC still contains members of original SCC, loop remains
                if len(new_scc.intersection(scc)) > 1:
                    still_looped = True
                    break

        if not still_looped:
            candidates.append(T_id)

    return candidates

function best_cut_vertex(G: Graph, scc: set[string]) -> string:
    // Fallback for complex loops where one removal does not break SCC.
    // Pick person whose removal reduces the largest SCC size the most.
    best_id = None
    best_reduction = -1
    for T_id in sorted(scc):
        G_minus_T = G.copy()
        G_minus_T.remove_person(T_id)
        new_sccs = find_strongly_connected_components(G_minus_T)
        max_size = max([len(s) for s in new_sccs], default=0)
        reduction = len(scc) - max_size
        if reduction > best_reduction:
            best_reduction = reduction
            best_id = T_id
    return best_id

// ------------------------------------------------------------
// 6. CUT CYCLE-CLOSING EDGES - NO DATES NEEDED
// ------------------------------------------------------------
// How to know which edge closes the cycle without birth_time?
// Edge T -> Child closes a cycle IF Child is ALSO an ancestor of T.
// In a DAG, a child can never be an ancestor of its parent.
// So that edge must be the traveler edge.

function find_cycle_closing_edges(G: Graph, T_id: string) -> list[Edge]:
    ancestors_of_T = get_ancestors(G, T_id)
    closing = []
    for child_id in G.children[T_id]:
        if child_id in ancestors_of_T:
            // Child is both descendant and ancestor of T -> cycle
            // Find the edge(s) T -> child_id
            for e in G.edges:
                if e.parent_id == T_id and e.child_id == child_id:
                    closing.append(e)
    return closing

function is_cycle_closing_edge(G: Graph, e: Edge) -> bool:
    // Alternative check: does edge create a path back to its parent?
    // Edge parent -> child is cycle-closing if child can reach parent
    // via other edges.
    descendants_of_child = get_descendants(G, e.child_id)
    return e.parent_id in descendants_of_child

// ------------------------------------------------------------
// 7. MAIN PEELER - NO DATES
// ------------------------------------------------------------

function peel_all_loops_no_dates(G_full: Graph) -> (Graph, list[TravelerRecord]):
    G = G_full.copy()
    traveler_log = []

    while True:
        big_sccs = find_all_big_sccs(G)
        if big_sccs is empty:
            break  // No cycles left. G is now a DAG. This is Original Core.

        // --- DETERMINISTIC SELECTION: LARGEST SCC FIRST ---
        // Largest SCC = outermost loop, because it contains inner loops.
        // Tie-break by sorted member list for determinism.
        target_scc = max(big_sccs, key = lambda s: (len(s), sorted(s)))

        // --- FIND TRAVELER ---
        travelers = find_travelers_in_scc(G, target_scc)
        if travelers is empty:
            // Complex nested loop, need best cut vertex
            T_id = best_cut_vertex(G, target_scc)
        else:
            // If multiple travelers, pick smallest ID for determinism
            // Peel one at a time, loop will handle the rest
            T_id = sorted(travelers)[0]

        // --- RECORD LOOP ---
        closing_edges = find_cycle_closing_edges(G, T_id)

        record = TravelerRecord(
            traveler_id = T_id,
            scc_size_at_peel = len(target_scc),
            scc_members = target_scc,
            cut_edges = closing_edges
        )
        traveler_log.append(record)

        // --- CUT LOOP ---
        // Remove only the cycle-closing edges, not all edges from T.
        // T may have normal children in the future who are NOT ancestors of T.
        // Those edges stay.
        for e in closing_edges:
            G.remove_edge(e)
            external_id = "EXTERNAL_INPUT_" + T_id
            if external_id not in G.persons:
                G.add_person(Person(external_id))
            // External node is outside the timeline. It replaces T as parent
            // for that past child, preserving that a birth happened.
            G.add_edge(Edge(external_id, e.child_id, "external"))

        // Loop again. Next iteration finds next inner loop.

    original_core = G
    return original_core, traveler_log

// ------------------------------------------------------------
// 8. LINE OF DESCENT CLASSIFICATION - NO DATES
// ------------------------------------------------------------
// A line is a chain: [D, P1, P2, P3, ..., Founder]
// Normal line: all IDs distinct.
// Loop line: some ID repeats. First repeat = traveler.

function classify_line(line: LineOfDescent) -> string:
    seen = set()
    for person_id in line.ancestor_chain:
        if person_id in seen:
            return "LOOP_LINE"
        seen.add(person_id)
    return "NORMAL_LINE"

function find_loop_point_in_line(line: LineOfDescent) -> string | None:
    seen = set()
    for person_id in line.ancestor_chain:
        if person_id in seen:
            return person_id  // First repeated ID = traveler
        seen.add(person_id)
    return None

function sort_lines_by_loop(lines: list[LineOfDescent]) -> dict[string, list[LineOfDescent]]:
    // Group lines by which traveler they repeat at
    grouped = {}
    for line in lines:
        loop_point = find_loop_point_in_line(line)
        if loop_point is None:
            key = "NO_LOOP"
        else:
            key = loop_point
        if key not in grouped:
            grouped[key] = []
        grouped[key].append(line)
    return grouped

function count_lines_per_traveler(lines: list[LineOfDescent]) -> dict[string, int]:
    // How many independent lines repeat at each traveler?
    // High count = confirmed traveler. Low count = possible error or rare loop.
    counts = {}
    for line in lines:
        T_id = find_loop_point_in_line(line)
        if T_id is not None:
            counts[T_id] = counts.get(T_id, 0) + 1
    return counts

// ------------------------------------------------------------
// 9. VERIFIER - PURE STRUCTURE
// ------------------------------------------------------------

function verify_original(G_core: Graph) -> bool:
    // Check 1: No cycles
    if has_cycle(G_core):
        return False

    // Check 2: Topological sort exists
    topo = topological_sort(G_core)
    if topo is None:
        return False

    // Check 3: Every node has indegree <= 2 (pedigree definition)
    // Founders have indegree 0. Everyone else has 1 or 2 parents.
    // EXTERNAL_INPUT nodes have indegree 0 and are allowed.
    for pid in G_core.persons:
        if pid.startswith("EXTERNAL_INPUT_"):
            continue
        indeg = len(G_core.parents[pid])
        if indeg > 2:
            return False

    // Check 4: Founders are at start of topological order
    // Founders = nodes with indegree 0, excluding EXTERNAL_INPUT
    founders = [pid for pid in G_core.persons
                if len(G_core.parents[pid]) == 0 and not pid.startswith("EXTERNAL_INPUT_")]
    // All founders should appear before any non-founder in topo order
    // (not strictly required, but true for a valid pedigree DAG)
    // If this fails, graph is still a DAG but not a clean pedigree.

    return True

function find_species_origin(G_core: Graph) -> set[string]:
    // Founders = persons with no parents in Original Core
    // These are the dawn-of-species population.
    founders = set()
    for pid in G_core.persons:
        if len(G_core.parents[pid]) == 0:
            if not pid.startswith("EXTERNAL_INPUT_"):
                founders.add(pid)
    return founders

function trace_to_origin(G_core: Graph, person_id: string) -> list[string]:
    // Follow any parent path back to a founder.
    // In a DAG, this always terminates and never repeats.
    path = [person_id]
    current = person_id
    while G_core.parents[current] is not empty:
        // Pick first parent for determinism. Any parent works for existence proof.
        // To get full ancestry, branch to both parents.
        parent = sorted(G_core.parents[current])[0]
        // Safety: if we ever see a repeat, we have a cycle (should not happen in Original Core)
        if parent in path:
            raise Error("Cycle found in Original Core - peeling failed")
        path.append(parent)
        current = parent
    return path

// ------------------------------------------------------------
// 10. MAIN - ONE FUNCTION
// ------------------------------------------------------------

function mechanical_sorter_no_dates(compiled_lines: list[LineOfDescent]) -> Result:
    // Input: definitive lines, only relationships, no dates

    // 1. Build graph from lines
    G = Graph()
    for line in compiled_lines:
        // line.ancestor_chain = [child, parent, grandparent, ...]
        for i in range(len(line.ancestor_chain) - 1):
            child_id = line.ancestor_chain[i]
            parent_id = line.ancestor_chain[i+1]
            G.add_edge(Edge(parent_id, child_id))

    // 2. Classify lines by repeat detection (fast pre-check)
    line_counts = count_lines_per_traveler(compiled_lines)
    // line_counts = {T_id: number of lines that repeat at T}

    // 3. Peel all loops, largest SCC first, deterministically
    original_core, traveler_log = peel_all_loops_no_dates(G)

    // 4. Verify
    assert verify_original(original_core) == True

    // 5. Find species origin
    founders = find_species_origin(original_core)

    // 6. Reverse log to get chronological order of travelers
    // Peel order = outermost first (largest SCC)
    // Reverse = innermost first = earliest traveler first
    travelers_in_time_order = list(reversed(traveler_log))

    return {
        "original_core_graph": original_core,
        "traveler_log_peel_order": traveler_log,  // outermost -> innermost
        "traveler_log_time_order": travelers_in_time_order,  // earliest -> latest
        "num_loops_peeled": len(traveler_log),
        "line_counts_per_traveler": line_counts,
        "founders_species_origin": founders,
        "is_verified_dag": True
    }
```

### How to read it without dates

**To find a traveler:** Look for a person who appears twice in the same line of descent. Or, look for a person whose removal breaks a strongly connected component.

**To find the loop:** Find the SCC. The SCC is the loop. Its size is how many people are caught in it.

**To peel:** Remove only the edges where a child is also an ancestor of the parent. Those are the cycle-closing edges. Leave all other edges alone.

**To know you are done:** `has_cycle` returns False. `topological_sort` succeeds. Every line of descent has all distinct IDs.

**To get to species origin:** Pick any person in Original Core. Follow parent edges backward. You will never repeat. You will end at a founder. That founder is in the dawn-of-species population.

No birth years needed. The graph shape alone tells you the order, the loops, and the original.
