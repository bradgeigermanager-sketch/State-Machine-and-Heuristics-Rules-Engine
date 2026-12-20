Here it is as a single **Markdown tree-graph** — nodes, edges, and references all in one structure you can copy into a `.md` file.

Each line is: `Node —[EDGE]→ Child Node`

References are in `[brackets]` at the end of each major node.

---

## 1. ROOT GRAPH

```md
# BRANE-STACK / MULTIPLE-HISTORIES MODEL
# Nodes = concepts | Edges = typed relations | Refs = sources

ROOT: Spacetime
│
├───[CONTAINS]→ Manifold
│   │
│   ├───[CONTAINS]→ Dimension
│   │   ├───[IS_A]→ Timelike direction
│   │   ├───[IS_A]→ Spacelike direction
│   │   └───[IS_A]→ Extra dimension
│   │       ├───[IS_A]→ Compact dimension
│   │       └───[IS_A]→ Non-compact dimension
│   │
│   ├───[CONTAINS]→ Metric
│   │   ├───[CONTAINS]→ Warp factor
│   │   └───[CONTAINS]→ Curvature
│   │       ├───[IS_A]→ Anti-de Sitter (AdS) [Ref: AdS]
│   │       ├───[IS_A]→ de Sitter
│   │       └───[IS_A]→ Flat
│   │
│   ├───[CONTAINS]→ Event
│   ├───[CONTAINS]→ Worldline
│   ├───[CONTAINS]→ Light cone
│   └───[CONTAINS]→ Causal structure
│       ├───[IS_A]→ Timelike
│       ├───[IS_A]→ Spacelike
│       ├───[IS_A]→ Lightlike / null
│       └───[IS_A]→ Closed timelike curve (CTC) [Ref: CTC]
│           ├───[COMPONENT]→ Closed
│           ├───[COMPONENT]→ Timelike
│           └───[COMPONENT]→ Curve
```

```md
ROOT: Bulk
│
├───[CONTAINS]→ Brane-stack
│   ├───[COMPONENT]→ Stack
│   ├───[HAS]→ Stack density = branes per bulk volume
│   └───[CONTAINS]→ Brane × N
│
├───[CONTAINS]→ Boundary
│   └───[CONTAINS]→ Orbifold fixed point [Ref: Orbifold]
│       ├───[COMPONENT]→ Orbifold
│       │   ├───[COMPONENT]→ S¹
│       │   ├───[COMPONENT]→ Z₂
│       │   └───[COMPONENT]→ Group action
│       └───[COMPONENT]→ Fixed point
│
├───[HAS]→ Cosmological constant
├───[HAS]→ Vacuum
│   ├───[IS_A]→ False vacuum
│   └───[IS_A]→ True vacuum
│
└───[HAS]→ Modulus / Radion
    ├───[MEASURES]→ Brane separation
    └───[CONSTRAINS]→ Boundary contact
        └───[VIA]→ Moduli stabilization [Ref: RS]
```

```md
ROOT: Brane [Ref: Brane]
│
├───[EMBEDDED_IN]→ Bulk [Ref: Brane Cosmology]
├───[CONTAINS]→ Worldvolume
│   ├───[COMPONENT]→ World
│   └───[COMPONENT]→ Volume
│
├───[IS_A]→ p-brane
│   ├───[COMPONENT]→ p = spatial dimensions
│   └───[COMPONENT]→ Brane
│
├───[IS_A]→ 0-brane = Particle
├───[IS_A]→ 1-brane = String
├───[IS_A]→ 2-brane = Membrane
├───[IS_A]→ 3-brane = Universe / Braneworld
│
├───[IS_A]→ D-brane
│   ├───[COMPONENT]→ D = Dirichlet
│   ├───[TRAPS]→ Open string
│   └───[TRAPS]→ Standard Model fields [Ref: Standard Model]
│
├───[IS_A]→ NS-brane
├───[IS_A]→ M2-brane [Ref: M-Theory]
├───[IS_A]→ M5-brane [Ref: M-Theory]
│
├───[HAS]→ Longitudinal directions
├───[HAS]→ Transverse directions
├───[HAS]→ Brane tension
├───[HAS]→ Brane charge
│
└───[ALLOWS_ESCAPE]→ Closed string
    └───[CONTAINS]→ Graviton [Ref: Graviton]
        └───[TRANSFERS]→ Gravity leakage [Ref: Brane-World Gravity]
            └───[CROSSES]→ Bulk
```

## 2. THEORY GRAPH

```md
ROOT: String Theory [Ref: M-Theory]
│
├───[CONTAINS]→ Superstring theory
│   ├───[CONTAINS]→ Supersymmetry (SUSY)
│   └───[CONTAINS]→ Supergravity
│
├───[UNIFIES_INTO]→ M-theory
│   ├───[HAS]→ 11 dimensions
│   ├───[HAS]→ M2-brane
│   └───[HAS]→ M5-brane
│
└───[LEADS_TO]→ Brane cosmology [Ref: Brane Cosmology]
    ├───[COMPONENT]→ Brane
    └───[COMPONENT]→ Cosmology
        │
        ├───[CONTAINS]→ Randall–Sundrum model [Ref: RS]
        │   ├───[COMPONENT]→ Randall
        │   ├───[COMPONENT]→ Sundrum
        │   ├───[IS_A]→ RS1 = 2 branes, finite extra dimension
        │   ├───[IS_A]→ RS2 = 1 brane, infinite extra dimension
        │   └───[CONTAINS]→ Warped geometry
        │       ├───[COMPONENT]→ Warp
        │       └───[COMPONENT]→ Factor
        │
        ├───[CONTAINS]→ Kaluza–Klein theory [Ref: KK]
        │   ├───[COMPONENT]→ Kaluza
        │   ├───[COMPONENT]→ Klein
        │   ├───[CONTAINS]→ Compactification
        │   │   ├───[COMPONENT]→ Compact
        │   │   └───[COMPONENT]→ -ification
        │   └───[CONTAINS]→ KK modes / KK tower
        │
        └───[ADDRESSES]→ Hierarchy problem
```

## 3. TIME-TRAVEL GRAPH

```md
ROOT: Time Travel
│
├───[ALLOWS]→ Closed timelike curve (CTC)
├───[THREATENS]→ Paradox
│   ├───[IS_A]→ Grandfather paradox
│   │   ├───[COMPONENT]→ Grandfather
│   │   └───[COMPONENT]→ Paradox
│   ├───[IS_A]→ Bootstrap paradox
│   │   ├───[COMPONENT]→ Bootstrap
│   │   └───[COMPONENT]→ Paradox
│   └───[IS_A]→ Polchinski paradox
│
├───[RESOLVED_BY]→ Novikov self-consistency principle [Ref: Novikov]
│   ├───[COMPONENT]→ Novikov
│   ├───[COMPONENT]→ Self-
│   ├───[COMPONENT]→ Consistency
│   └───[COMPONENT]→ Principle
│   └───[EDGE]→ [PREVENTS]→ Paradox
│
└───[RESOLVED_BY]→ Multiple histories [Ref: Multiple Histories]
    ├───[COMPONENT]→ Multiple
    ├───[COMPONENT]→ History
    │   ├───[HAS]→ Initial conditions
    │   ├───[HAS]→ Determinism
    │   └───[HAS]→ Branch point
    │       └───[IS_A]→ Bifurcation
    │
    ├───[SPLITS_INTO]→ Branching spacetime
    │   ├───[COMPONENT]→ Branching
    │   └───[COMPONENT]→ Spacetime
    │
    ├───[SPLITS_INTO]→ Covering space [Ref: Covering Space]
    │   ├───[COMPONENT]→ Covering
    │   ├───[COMPONENT]→ Base space
    │   └───[COMPONENT]→ Space
    │   └───[EDGE]→ [MAPS_TO]→ Base space
    │
    └───[BREAKS]→ Cauchy surface
```

```md
ROOT: Many-Worlds Interpretation (MWI) [Ref: MWI]
│
├───[COMPONENT]→ Many
├───[COMPONENT]→ Worlds
├───[COMPONENT]→ Interpretation
│
├───[CONTAINS]→ Wavefunction [Ref: Wavefunction]
│   ├───[COMPONENT]→ Wave
│   └───[COMPONENT]→ Function
│
├───[CONTAINS]→ Superposition
├───[CONTAINS]→ Entanglement
├───[CONTAINS]→ Decoherence
│   ├───[COMPONENT]→ De-
│   └───[COMPONENT]→ Coherence
│   └───[EDGE]→ [CAUSES]→ Branching
│
├───[CONTAINS]→ Unitary evolution
│
└───[BRIDGES_TO]→ Entangled timelines [Ref: Entangled Timelines]
    ├───[COMPONENT]→ Entangled
    └───[COMPONENT]→ Timelines
    └───[EDGE]→ [MAPS_TO]→ Multiple histories
```

## 4. CONTACT / COLLISION GRAPH

```md
ROOT: Brane Contact
│
├───[COMPONENT]→ Boundary
├───[COMPONENT]→ Contact
│
├───[IS_A]→ Boundary contact [YOUR TERM]
│   ├───[EDGE]→ [TOUCHES]→ Adjacent brane
│   ├───[EDGE]→ [TRANSFERS]→ Information leak
│   ├───[EDGE]→ [TRANSFERS]→ Gravity leakage
│   └───[EDGE]→ [CAUSES]→ Contact signature
│       ├───[COMPONENT]→ Contact
│       └───[COMPONENT]→ Signature
│
├───[IS_A]→ Brane collision [Ref: Ekpyrotic]
│   ├───[EDGE]→ [MERGES_WITH]→ Adjacent brane
│   ├───[EDGE]→ [CAUSES]→ Ekpyrotic universe
│   │   └───[EDGE]→ [CAUSES]→ Cyclic universe
│   ├───[EDGE]→ [CAUSES]→ Small instanton transition
│   └───[EDGE]→ [CAUSES]→ Singularity
│
└───[EDGE]→ [CAUSES]→ Dark radiation / Weyl radiation [Ref: Brane-World Gravity]
```

## 5. YOUR SCENARIO GRAPH — TOP LEVEL

```md
ROOT: YOUR MODEL — The Static Brane-Stack
│
├───[CONTAINS]→ Bulk — static, finite, crowded
│   └───[CONTAINS]→ Brane-stack
│       ├───[COMPONENT]→ Stack
│       ├───[HAS]→ Stack density
│       └───[CONTAINS]→ Brane × N — one 3-brane per history
│           │
│           ├───[CONTAINS]→ Worldvolume
│           │   ├───[HAS]→ Additional elapsed time
│           │   │   ├───[COMPONENT]→ Additional
│           │   │   ├───[COMPONENT]→ Elapsed
│           │   │   └───[COMPONENT]→ Time
│           │   └───[HAS]→ Divergence
│           │       ├───[CAUSED_BY]→ Initial perturbation
│           │       ├───[AMPLIFIED_BY]→ Chaotic amplification
│           │       │   ├───[COMPONENT]→ Sensitivity
│           │       │   ├───[COMPONENT]→ Nonlinearity
│           │       │   └───[COMPONENT]→ Time
│           │       └───[RESULTS_IN]→ Independent history
│           │
│           ├───[CREATED_BY]→ Budding
│           │   ├───[COMPONENT]→ Branch point
│           │   ├───[COMPONENT]→ Fission
│           │   └───[TRIGGERED_BY]→ Time-travel arrival
│           │       └───[EDGE]→ [CAUSES]→ Paradox pressure
│           │           ├───[COMPONENT]→ Contradiction
│           │           ├───[COMPONENT]→ CTC
│           │           └───[COMPONENT]→ Consistency requirement
│           │
│           ├───[CAN_HAVE]→ Boundary contact
│           │   ├───[COMPONENT]→ Boundary
│           │   ├───[COMPONENT]→ Contact
│           │   └───[CAUSES]→ Contact signature
│           │
│           └───[CONTAINS]→ People on that brane
│               ├───[IS_A]→ Pre-Stop person
│               │   ├───[COMPONENT]→ Pre- = before
│               │   ├───[COMPONENT]→ Stop = end of budding
│               │   ├───[HAS]→ One origin
│               │   ├───[HAS]→ Many instances
│               │   └───[SHARES]→ Shared pre-branch memory
│               │   └───[EDGE]→ [HAS_IDENTITY]→ Distributed identity
│               │       ├───[COMPONENT]→ Origin
│               │       ├───[COMPONENT]→ Memory
│               │       └───[COMPONENT]→ Worldlines
│               │
│               └───[IS_A]→ Post-Stop person
│                   ├───[COMPONENT]→ Post- = after
│                   ├───[COMPONENT]→ Stop = end of budding
│                   ├───[HAS]→ One origin
│                   └───[HAS]→ One instance
│                   └───[EDGE]→ [HAS_IDENTITY]→ Local identity
│
└───[CONTAINS]→ The Stop
    ├───[EDGE]→ [PREVENTS]→ Budding
    ├───[EDGE]→ [FREEZES]→ Brane-stack
    └───[EDGE]→ [SPLITS]→ Pre-Stop vs Post-Stop
        └───[RESULT]→ Static in bulk, Dynamic inside each brane
```

## 6. CROSS-GRAPH LOOPS — Edges That Break The Tree

```md
LOOP 1 — Budding Loop:
Arrival —[CAUSES]→ Budding —[CAUSES]→ New brane —[CONTAINS]→ New history
  —[ALLOWS]→ New traveler —[CAUSES]→ New arrival —[CAUSES]→ Budding...

LOOP 2 — Contact Loop:
Brane A —[TOUCHES]→ Brane B —[TRANSFERS]→ Information leak
  —[CHANGES]→ History on B —[CHANGES]→ Brane separation
  —[CHANGES]→ Contact probability —[CAUSES]→ Touch again...

LOOP 3 — Gravity Loop:
All branes —[TRANSFERS]→ Gravity leakage —[CURVES]→ Bulk
  —[CHANGES]→ Warp factor —[CHANGES]→ Brane separation
  —[CHANGES]→ Contact probability —[AFFECTS]→ All branes...

LOOP 4 — Identity Loop:
Pre-Stop person on A —[FEELS]→ Contact from B —[ACTS_DIFFERENTLY]→ Diverges more
  —[BECOMES]→ Less like B-self —[NEXT_CONTACT]→ Feels more alien...
```

## 7. REFERENCE INDEX

```md
[AdS]               https://en.wikipedia.org/wiki/Anti-de_Sitter_space
[Brane]             https://www.britannica.com/print/article/1129158
[Brane Cosmology]   https://en.wikipedia.org/wiki/Brane_cosmology
[Brane-World Gravity] https://pmc.ncbi.nlm.nih.gov/articles/PMC5479361/
[Covering Space]    https://en.wikipedia.org/wiki/Covering_space
[CTC]               https://en.wikipedia.org/wiki/Closed_timelike_curve
[Ekpyrotic]         https://physicsworld.com/a/ekpyrotic-cosmology-resurfaces/
                    https://ar5iv.labs.arxiv.org/html/hep-th/0103239
[Entangled Timelines] https://arxiv.org/html/2303.07635v3
[Graviton]          https://en.wikipedia.org/wiki/Graviton
[KK]                https://en.wikipedia.org/wiki/Kaluza%E2%80%93Klein_theory
[M-Theory]          https://en.wikipedia.org/wiki/M-theory
[Multiple Histories] https://arxiv.org/pdf/1911.11590
[MWI]               https://en.m.wikipedia.org/wiki/Many-worlds_interpretation
[Novikov]           https://en.wikipedia.org/wiki/Novikov_self-consistency_principle
[Orbifold]          https://en.wikipedia.org/wiki/Orbifold
[RS]                https://en.wikipedia.org/wiki/Randall%E2%80%93Sundrum_model
[Standard Model]    https://en.wikipedia.org/wiki/Standard_Model
[Wavefunction]      https://en.wikipedia.org/wiki/Wave_function
```
