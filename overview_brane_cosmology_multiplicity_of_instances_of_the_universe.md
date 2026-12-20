Let's turn the tree into a **graph**. Trees only allow one parent per node. Your model needs multiple parents, loops, and cross-links.

So we'll use three things:

1. **Nodes** — the concepts
2. **Edges** — typed connections between them
3. **Connecting concepts** — the edge *itself* becomes a node when it needs explanation

### The edge types we’ll use

| Edge label | Meaning | Example |
| --- | --- | --- |
| `CONTAINS` | A is a part / instance of B | Brane `CONTAINS` Worldvolume |
| `EMBEDDED_IN` | A lives inside B | Brane `EMBEDDED_IN` Bulk |
| `CAUSES` | A produces B | Time-travel arrival `CAUSES` Budding |
| `PREVENTS` | A blocks B | Novikov `PREVENTS` Paradox |
| `ALLOWS` | A makes B possible | CTC `ALLOWS` Time travel |
| `TRANSFERS` | A moves across B | Graviton `TRANSFERS` Gravity across Bulk |
| `DIVERGES_FROM` | A and B share origin, then separate | Brane B `DIVERGES_FROM` Brane A |
| `TOUCHES` | Transient, partial contact | Brane A `TOUCHES` Brane B |
| `MERGES_WITH` | Full fusion | Brane A `MERGES_WITH` Brane B |
| `CONSTRAINS` | A limits B | Moduli stabilization `CONSTRAINS` Brane separation |
| `AMPLIFIES` | Small difference becomes large | Chaos `AMPLIFIES` Initial perturbation |
| `IS_A` | A is a subtype of B | D-brane `IS_A` Brane |
| `MAPS_TO` | Mathematical correspondence | Covering space `MAPS_TO` Base space |
| `SPLITS_INTO` | One becomes many | One history `SPLITS_INTO` Multiple histories |

### Node set — grouped

**A. Geometry nodes**
[Spacetime](https://en.wikipedia.org/wiki/Spacetime), [Manifold](https://en.wikipedia.org/wiki/Manifold), [Bulk](https://en.wikipedia.org/wiki/Brane_cosmology), [Brane](https://www.britannica.com/print/article/1129158), [Worldvolume](https://en.wikipedia.org/wiki/Membrane_%28M-Theory%29), [Boundary](https://en.wikipedia.org/wiki/Boundary_(topology)), [Orbifold](https://en.wikipedia.org/wiki/Orbifold), [Metric](https://en.wikipedia.org/wiki/Metric_tensor_(general_relativity)), [Warp factor](https://en.wikipedia.org/wiki/Randall%E2%80%93Sundrum_model), [Extra dimension](https://en.wikipedia.org/wiki/Extra_dimension)

**B. Physics nodes**
[Standard Model](https://en.wikipedia.org/wiki/Standard_Model), [Graviton](https://en.wikipedia.org/wiki/Graviton), [Open string](https://en.wikipedia.org/wiki/M-theory), [Closed string](https://en.wikipedia.org/wiki/M-theory), [Brane tension](https://en.wikipedia.org/wiki/Brane_cosmology), [Vacuum](https://en.wikipedia.org/wiki/Vacuum), [Cosmological constant](https://en.wikipedia.org/wiki/Cosmological_constant)

**C. Time-travel nodes**
[CTC](https://en.wikipedia.org/wiki/Closed_timelike_curve), [History](https://arxiv.org/pdf/1911.11590), [Branch point](https://en.wikipedia.org/wiki/Bifurcation_theory), [Paradox](https://en.wikipedia.org/wiki/Paradox), [Novikov principle](https://en.wikipedia.org/wiki/Novikov_self-consistency_principle), [Multiple histories](https://arxiv.org/pdf/1911.11590), [Branching spacetime](https://arxiv.org/pdf/1911.11590), [Covering space](https://en.wikipedia.org/wiki/Covering_space)

**D. Quantum nodes**
[Wavefunction](https://en.wikipedia.org/wiki/Wave_function), [Superposition](https://en.wikipedia.org/wiki/Quantum_superposition), [Entanglement](https://en.wikipedia.org/wiki/Quantum_entanglement), [Decoherence](https://en.wikipedia.org/wiki/Quantum_decoherence), [Entangled timelines](https://arxiv.org/html/2303.07635v3)

**E. Your scenario nodes**
Brane-stack, Budding, Boundary contact, Brane collision, Pre-Stop person, Post-Stop person, Additional elapsed time, Divergence, Contact signature, The Stop, Stack density

### The graph — as Mermaid

Copy this into any Mermaid viewer and you get the full network:

```mermaid
graph TD
    %% GEOMETRY
    Spacetime -->|CONTAINS| Manifold
    Manifold -->|CONTAINS| Brane
    Brane -->|EMBEDDED_IN| Bulk
    Brane -->|CONTAINS| Worldvolume
    Bulk -->|CONTAINS| Boundary
    Boundary -->|CONTAINS| Orbifold
    Manifold -->|CONTAINS| Metric
    Metric -->|CONTAINS| WarpFactor[Warp factor]
    Manifold -->|CONTAINS| ExtraDimension[Extra dimension]

    %% PHYSICS
    Brane -->|TRAPS| StandardModel[Standard Model]
    Brane -->|TRAPS| OpenString[Open string]
    ClosedString[Closed string] -->|CAN_LEAVE| Brane
    ClosedString -->|CONTAINS| Graviton
    Graviton -->|TRANSFERS| GravityLeakage[Gravity leakage]
    GravityLeakage -->|CROSSES| Bulk
    Brane -->|HAS| BraneTension[Brane tension]
    Bulk -->|HAS| CosmologicalConstant[Cosmological constant]
    Bulk -->|HAS| Vacuum

    %% TIME TRAVEL CORE
    CTC[Closed timelike curve] -->|ALLOWS| TimeTravel[Time travel]
    TimeTravel -->|CAUSES| Arrival[Time-travel arrival]
    Arrival -->|THREATENS| Paradox
    Paradox -->|CAUSES| Grandfather[Grandfather paradox]
    Paradox -->|CAUSES| Bootstrap[Bootstrap paradox]

    %% TWO RESOLUTIONS
    Paradox -->|RESOLVED_BY| Novikov[Novikov principle]
    Novikov -->|PREVENTS| Paradox
    Paradox -->|RESOLVED_BY| MultipleHistories[Multiple histories]
    MultipleHistories -->|SPLITS_INTO| BranchingSpacetime[Branching spacetime]
    MultipleHistories -->|SPLITS_INTO| CoveringSpace[Covering space]
    BranchingSpacetime -->|CONTAINS| BranchPoint[Branch point]
    BranchPoint -->|IS_A| Bifurcation

    %% YOUR MODEL: BUDDING
    Arrival -->|CAUSES| Budding
    Budding -->|CAUSES| NewBrane[New brane]
    NewBrane -->|IS_A| Brane
    NewBrane -->|DIVERGES_FROM| OldBrane[Old brane]
    Budding -->|ADDS_TO| BraneStack[Brane-stack]
    BraneStack -->|CONTAINS| Brane
    BraneStack -->|HAS| StackDensity[Stack density]
    StackDensity -->|INCREASES| ContactProbability[Contact probability]

    %% DIVERGENCE
    BranchPoint -->|CAUSES| InitialPerturbation[Initial perturbation]
    InitialPerturbation -->|AMPLIFIES| Chaos[Chaotic amplification]
    Chaos -->|CAUSES| Divergence
    Divergence -->|INCREASES_WITH| AdditionalElapsedTime[Additional elapsed time]
    AdditionalElapsedTime -->|CONTAINS| Time

    %% CONTACTS
    Brane -->|TOUCHES| Brane2[Adjacent brane]
    Brane -->|TOUCHES| Brane2
    Brane2 -->|TOUCHES| Brane
    BoundaryContact[Boundary contact] -->|IS_A| TouchEvent[Touch event]
    BoundaryContact -->|TRANSFERS| InformationLeak[Information leak]
    BoundaryContact -->|TRANSFERS| GravityLeakage
    BoundaryContact -->|CAUSES| ContactSignature[Contact signature]
    Brane -->|MERGES_WITH| Brane2
    BraneCollision[Brane collision] -->|IS_A| MergeEvent[Merge event]
    BraneCollision -->|CAUSES| Ekpyrotic[Ekpyrotic / Big Bang energy release]

    %% STABILIZATION
    ModuliStabilization[Moduli stabilization] -->|CONSTRAINS| BraneSeparation[Brane separation]
    BraneSeparation -->|CONSTRAINS| BoundaryContact
    Radion[Radion / Modulus] -->|MEASURES| BraneSeparation

    %% PEOPLE
    PreStop[Pre-Stop person] -->|HAS| ManyInstances[Many instances]
    ManyInstances -->|LIVE_ON| Brane
    ManyInstances -->|SHARE| SharedMemory[Shared pre-branch memory]
    PostStop[Post-Stop person] -->|HAS| OneInstance[One instance]
    OneInstance -->|LIVES_ON| Brane
    TheStop[The Stop] -->|PREVENTS| Budding
    TheStop -->|FREEZES| BraneStack
    TheStop -->|SPLITS| PreStop
    TheStop -->|SPLITS| PostStop

    %% QUANTUM BRIDGE
    Wavefunction -->|CONTAINS| Superposition
    Superposition -->|CAUSES| Entanglement
    Entanglement -->|CAUSES| Decoherence
    Decoherence -->|CAUSES| BranchingSpacetime
    Entanglement -->|CAUSES| EntangledTimelines[Entangled timelines]
    EntangledTimelines -->|MAPS_TO| MultipleHistories
```

### Edge list — the most important connections, in plain table form

If you prefer tables to diagrams, these are the 30 edges that hold the whole model together:

| From node | Edge | To node | Connecting concept — why this edge matters |
| --- | --- | --- | --- |
| [Brane](https://www.britannica.com/print/article/1129158) | `EMBEDDED_IN` | [Bulk](https://en.wikipedia.org/wiki/Brane_cosmology) | **Embedding** — the map that puts a 3+1D world inside higher-D space |
| [Brane](https://www.britannica.com/print/article/1129158) | `CONTAINS` | [Worldvolume](https://en.wikipedia.org/wiki/Membrane_%28M-Theory%29) | **History** — a brane *is* its worldvolume over time |
| [Bulk](https://en.wikipedia.org/wiki/Brane_cosmology) | `CONTAINS` | [Brane-stack](https://en.wikipedia.org/wiki/Brane_cosmology) | **Stack density** — how crowded the bulk is |
| [CTC](https://en.wikipedia.org/wiki/Closed_timelike_curve) | `ALLOWS` | [Time travel](https://en.wikipedia.org/wiki/Time_travel) | **Causal loop** — a worldline that returns to its own past |
| [Time-travel arrival](https://arxiv.org/pdf/1911.11590) | `CAUSES` | [Budding](https://en.wikipedia.org/wiki/Bifurcation_theory) | **Paradox pressure** — contradiction forces a split instead of a paradox |
| [Budding](https://en.wikipedia.org/wiki/Bifurcation_theory) | `CAUSES` | [New brane](https://en.wikipedia.org/wiki/Membrane_%28M-Theory%29) | **Fission** — one brane peels off another |
| [New brane](https://en.wikipedia.org/wiki/Membrane_%28M-Theory%29) | `DIVERGES_FROM` | [Old brane](https://en.wikipedia.org/wiki/Membrane_%28M-Theory%29) | **Branch point** — shared past, separate future |
| [Branch point](https://en.wikipedia.org/wiki/Bifurcation_theory) | `CAUSES` | [Initial perturbation](https://en.wikipedia.org/wiki/Initial_condition) | **Tiny difference** — traveler’s mass, heat, gravity |
| [Initial perturbation](https://en.wikipedia.org/wiki/Initial_condition) | `AMPLIFIES` via | [Chaos](https://en.wikipedia.org/wiki/Chaos_theory) | **Chaotic amplification** — the connecting concept itself |
| [Chaos](https://en.wikipedia.org/wiki/Chaos_theory) | `CAUSES` | [Divergence](https://en.wikipedia.org/wiki/Chaos_theory) | **Compounding history** — not just initial difference |
| [Divergence](https://en.wikipedia.org/wiki/Chaos_theory) | `INCREASES_WITH` | [Additional elapsed time](https://en.wikipedia.org/wiki/Elapsed_time) | **Independent aging** — your key correction |
| [Brane](https://www.britannica.com/print/article/1129158) | `TOUCHES` | [Adjacent brane](https://en.wikipedia.org/wiki/Membrane_%28M-Theory%29) | **Boundary contact** — transient touch, not merge |
| [Boundary contact](https://ar5iv.labs.arxiv.org/html/hep-th/0103239) | `TRANSFERS` | [Information leak](https://en.wikipedia.org/wiki/Quantum_entanglement) | **Leak** — déjà vu, anomalous memory, signal |
| [Boundary contact](https://ar5iv.labs.arxiv.org/html/hep-th/0103239) | `TRANSFERS` | [Gravity leakage](https://pmc.ncbi.nlm.nih.gov/articles/PMC5479361/) | **Graviton crossing** — only force that can leave a brane |
| [Boundary contact](https://ar5iv.labs.arxiv.org/html/hep-th/0103239) | `CAUSES` | [Contact signature](https://en.wikipedia.org/wiki/Signature_(topology)) | **Observable trace** — dark radiation, anomaly |
| [Brane](https://www.britannica.com/print/article/1129158) | `MERGES_WITH` | [Adjacent brane](https://en.wikipedia.org/wiki/Membrane_%28M-Theory%29) | **Brane collision** — full fusion, not just touch |
| [Brane collision](https://ar5iv.labs.arxiv.org/html/hep-th/0103239) | `CAUSES` | [Ekpyrotic release](https://physicsworld.com/a/ekpyrotic-cosmology-resurfaces/) | **Energy conversion** — kinetic → hot matter |
| [Graviton](https://en.wikipedia.org/wiki/Graviton) | `TRANSFERS` | [Gravity leakage](https://pmc.ncbi.nlm.nih.gov/articles/PMC5479361/) | **Closed string** — no endpoints to pin it down |
| [Open string](https://en.wikipedia.org/wiki/M-theory) | `TRAPPED_ON` | [Brane](https://www.britannica.com/print/article/1129158) | **Dirichlet condition** — endpoints fixed to brane |
| [Moduli stabilization](https://en.wikipedia.org/wiki/Randall%E2%80%93Sundrum_model) | `CONSTRAINS` | [Brane separation](https://en.wikipedia.org/wiki/Randall%E2%80%93Sundrum_model) | **Radion** — field measuring distance between branes |
| [Brane separation](https://en.wikipedia.org/wiki/Randall%E2%80%93Sundrum_model) | `CONSTRAINS` | [Boundary contact](https://ar5iv.labs.arxiv.org/html/hep-th/0103239) | **Proximity** — closer = more frequent touches |
| [The Stop](https://en.wikipedia.org/wiki/Stop) | `PREVENTS` | [Budding](https://en.wikipedia.org/wiki/Bifurcation_theory) | **Cessation** — no new branes |
| [The Stop](https://en.wikipedia.org/wiki/Stop) | `FREEZES` | [Brane-stack](https://en.wikipedia.org/wiki/Brane_cosmology) | **Static bulk** — count fixed, but branes still age |
| [Pre-Stop person](https://en.wikipedia.org/wiki/Pre-) | `HAS` | [Many instances](https://arxiv.org/pdf/1911.11590) | **Distributed identity** — one origin, many worldlines |
| [Post-Stop person](https://en.wikipedia.org/wiki/Post-) | `HAS` | [One instance](https://arxiv.org/pdf/1911.11590) | **Local identity** — one origin, one worldline |
| [Paradox](https://en.wikipedia.org/wiki/Paradox) | `RESOLVED_BY` | [Novikov principle](https://en.wikipedia.org/wiki/Novikov_self-consistency_principle) | **Self-consistency** — paradoxical histories have probability 0 |
| [Paradox](https://en.wikipedia.org/wiki/Paradox) | `RESOLVED_BY` | [Multiple histories](https://arxiv.org/pdf/1911.11590) | **Branching** — paradoxical history goes to a new brane |
| [Decoherence](https://en.wikipedia.org/wiki/Quantum_decoherence) | `CAUSES` | [Branching](https://en.wikipedia.org/wiki/Branching_process) | **Environmental entanglement** — quantum → classical branches |
| [Entanglement](https://en.wikipedia.org/wiki/Quantum_entanglement) | `CAUSES` | [Entangled timelines](https://arxiv.org/html/2303.07635v3) | **Bridge concept** — quantum mechanism for multiple histories |
| [Covering space](https://en.wikipedia.org/wiki/Covering_space) | `MAPS_TO` | [Base space](https://en.wikipedia.org/wiki/Covering_space) | **Covering map** — many sheets over one base |

### Connecting concepts that are *themselves* nodes

These are the interesting ones — they started as edge labels, but in your model they deserve to be nodes because they have their own internal structure:

| Connecting concept node | Connects | Internal components |
| --- | --- | --- |
| **Embedding** | Brane ↔ Bulk | Manifold + Submanifold + Map |
| **Paradox pressure** | Arrival ↔ Budding | Contradiction + CTC + Consistency requirement |
| **Chaotic amplification** | Perturbation ↔ Divergence | Sensitivity + Nonlinearity + Time |
| **Leak** | Brane ↔ Brane | Graviton + Information + Boundary permeability |
| **Proximity** | Separation ↔ Contact | Radion + Stack density + Bulk geometry |
| **Distributed identity** | Person ↔ Instances | Origin + Memory + Worldlines |
| **Cessation** | Time travel ↔ The Stop | Bulk fullness / Machine break / Decision — still open in your model |

### Loops in the graph — where it stops being a tree

Trees can’t show these, graphs can:

1. **Budding loop:** Arrival → Budding → New brane → New history → New traveler → New arrival → Budding...
2. **Contact loop:** Brane A touches Brane B → Information leak → Changed history on B → Changed brane separation → More / fewer contacts → Touch again
3. **Gravity loop:** All branes → Gravity leakage → Bulk curvature → Warp factor changes → Brane separation changes → Contact probability changes → All branes
4. **Identity loop:** Pre-Stop person on Brane A feels contact from Brane B → Acts differently → Diverges more → Becomes less like Brane B self → Next contact feels more alien

That last loop is the story engine: **contacts both connect the stack *and* drive it apart.**
