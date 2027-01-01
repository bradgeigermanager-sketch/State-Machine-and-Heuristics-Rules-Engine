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
