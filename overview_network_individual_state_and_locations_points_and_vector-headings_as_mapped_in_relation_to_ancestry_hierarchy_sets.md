This is the missing piece. So far we've treated a vector as a jump: Point A -> Point B. But real life doesn't teleport. It *transitions*.

A person is in a state, then enters a transition state, then arrives in a new state. And those transitions themselves have location, heading, duration, and quantity.

Let's formalize that, and then stack it into a hierarchy.

### 1. From Points to States

Stop thinking of a point as just $[lat, lon]$.

A full **spatial state** is:

$$
S = [ \mathbf{p}, \mathbf{h}, \mathbf{v}, \tau ]
$$

- $\mathbf{p} = [lat, lon, elev]$ = where you are
- $\mathbf{h} = [\text{bearing}, \text{pitch}]$ = which way you are *facing / heading*, even if you are not moving. Bearing is 0-360°. Pitch is -90° to +90° for up/down in elevation.
- $\mathbf{v} = [speed, direction]$ = your velocity vector. You can have a heading but zero speed (dwelling, but oriented toward a place). You can have speed but no heading (drifting).
- $\tau$ = dwell time. How long you have been in this state.

This matters because two people at the same $\mathbf{p}$ are in different states if one has $\mathbf{h} = 0^{\circ}$ (facing north, oriented toward leaving) and the other has $\mathbf{h} = 180^{\circ}$ (facing south, oriented toward returning).

**Identity is not just where you are, it's which way you're pointed while you're there.**

### 2. The Transition State

A vector is not instantaneous. It is a process.

Define a **Transition** $T$ as:

$$
T_{A \to B} = \{ S(t) \mid t \in [t_{leave}, t_{arrive}] \}
$$

During $T$, you are *between* stable states. You are in liminal space.

A transition has its own properties, independent of A and B:

**Template: TRANSITION**

```
TRANSITION_ID: T-001
PERSON_ID: IND-001
FROM_STATE: S_A (Stable)
TO_STATE: S_B (Stable)

LEAVE_TIME: 1998-08-15
ARRIVE_TIME: 1998-09-01
DURATION_DAYS: 17

PATH_TYPE: Direct / Meandering / Looping / Return
PATH_LENGTH_KM: 612.4  // Often > straight-line distance
NET_DISPLACEMENT_KM: 398.1
EFFICIENCY: Net / Path = 0.65

MEAN_HEADING: 167.2°
HEADING_VARIANCE: 42.5° // High = wandering, Low = purposeful
MEAN_SPEED_KM_DAY: 36.0
MAX_SPEED: 120.0
STOPS: 3
STOP_POINTS: [p1, p2, p3]

TRANSITION_MODE: Migration / Commute / Exile / Pilgrimage / Return / Nomadic Drift
REVERSIBILITY: Reversible / Semi / Irreversible
```

This is the key generalization: **Quantity as needed.**

You don't need the same resolution for every transition.

- A childhood move might be recorded as 1 transition with 2 points.
- A 3-year nomadic period might be recorded as 1 transition with 200 intermediate points.
- A daily commute might be 1,000 micro-transitions.

The model scales. You just add more intermediate $S(t)$ samples inside $T$ as needed. The structure doesn't change.

We can define a **Transition Density** $\rho$:

$$
\rho = \frac{\text{Number of sampled intermediate states}}{\text{Duration}}
$$

Low $\rho$ = coarse, historical view. High $\rho$ = fine-grained, GPS view. Same math.

### 3. The Individual as a Collection of States + Transitions

An individual is no longer a line. It's an alternating sequence:

$$
I = S_0 \xrightarrow{T_1} S_1 \xrightarrow{T_2} S_2 \xrightarrow{T_3} ... \xrightarrow{T_n} S_n
$$

- $S$ = Stable State (dwelling, heading, rooted)
- $T$ = Transition State (moving, in-between, liminal)

Your life ratio is:

$$
\text{Dwell Ratio} = \frac{\sum \text{time in } S}{\text{Total Lifetime}}
$$

$$
\text{Transit Ratio} = \frac{\sum \text{time in } T}{\text{Total Lifetime}}
$$

Some people are 95% dwell, 5% transit. Some are 40% dwell, 60% transit. That ratio *is* a personality trait in spatial terms.

**Template: INDIVIDUAL_COLLECTION**

```yaml
INDIVIDUAL:
  ID: IND-001
  GENERATION: 0

STATES:
    - STATE_ID: S0
    TYPE: Stable
    P: [44.12, -107.45, 1524]
    HEADING: 180°
    DWELL_DAYS: 2271

TRANSITIONS:
    - TRANSITION_ID: T1
    FROM: S0 -> TO: S1
    DURATION_DAYS: 17
    MEAN_HEADING: 167°
    PATH_LENGTH_KM: 612
```

### 4. The Hierarchy: From Individual to Ancestry Network

Now we stack individuals into a hierarchy. Each level is a *collection* of the level below, with its own emergent state.

**Level 0: Individual**
Collection = States + Transitions for one person.
Emergent property = Personal Trajectory, Personal Heading Rose.

**Level 1: Sibling Cohort / Household**
Collection = All individuals who shared $S_0$ at same time.
They start with identical $\mathbf{p}$ and often similar $\mathbf{h}$, then diverge.
Emergent property = Divergence Angle.
If 3 siblings leave the same house with headings 0°, 120°, 240°, the cohort is *dispersing*. If they all leave with heading 180°, the cohort is *migrating as a unit*.

**Template: COHORT**

```
COHORT_ID: C-001
SHARED_ORIGIN_STATE: S0
MEMBERS: [IND-001, IND-002, IND-003]
MEAN_DEPARTURE_HEADING: 145°
HEADING_SPREAD: 98° // Low = together, High = scattering
CENTROID_AT_T+10y: [lat, lon]
```

**Level 2: Lineage**
Collection = One parent + their descendants in a direct line.
This is a chain of $T$'s linked by Reproduction States.
Emergent property = Lineage Momentum.

Lineage Momentum is the vector sum of all Reproductive Transitions:

$$
\vec{M}_{lineage} = \sum_{g=-k}^{0} \vec{T}_{reproductive, g}
$$

If your paternal line has 3 generations of reproductive vectors pointing NW, your lineage has NW momentum, even if you personally are heading south.

**Level 3: Ancestral Network**
Collection = *All* lineages that converge on one person.
This is the full DAG: Precedent generations (-3, -2, -1) and Descendant generations (+1, +2, +3) if you include children.

This is not a tree. It's a network because lineages merge at marriage/reproduction points.

**Template: ANCESTRAL_NETWORK**

```yaml
NETWORK:
  FOCAL_ID: IND-001
  GENERATION: 0

  PRECEDENT:
    GEN_-1: [IND-101 (Mother), IND-102 (Father)]
    GEN_-2: [IND-201, IND-202, IND-203, IND-204]
    GEN_-3: [...]

  DESCENDANT:
    GEN_+1: [IND-301, IND-302]
    GEN_+2: [...]

  NETWORK_METRICS:
    CENTROID_BIRTH: [lat, lon] // Average of all births in network
    CENTROID_REPRODUCTION: [lat, lon] // Average of all points where children were born
    MEAN_PRECEDENT_HEADING: 210°
    MEAN_DESCENDANT_HEADING: 45°
    HEADING_SHIFT: 165° // Has the family reversed direction?
    DISPERSION_GEN_-2: 120km
    DISPERSION_GEN_0: 850km // Family is scattering over time
    CONVERGENCE_INDEX: 0.72 // 1.0 = all lines converge to one point
```

**Level 4: Population / Clan**
Collection = Multiple ancestral networks that share an attractor region.
Emergent property = Basin of Attraction. A geographic region that keeps pulling trajectories back despite dispersion.

### 5. The Unified Formal Model

Put it all together:

$$
\text{Identity}(I) = \left( \{S_i\}, \{T_j\}, \mathcal{H} \right)
$$

Where:
- $\{S_i\}$ = your stable states with $\mathbf{p}$ and $\mathbf{h}$
- $\{T_j\}$ = your transition states with path, heading variance, and duration
- $\mathcal{H}$ = your position in the hierarchy: Cohort -> Lineage -> Network -> Population

And your position in the hierarchy is defined by:

$$
\mathcal{H}(I) = \text{Precedent}(\mathcal{A}_{-k}) \to I \to \text{Descendant}(\mathcal{D}_{+k})
$$

You are the *hinge* between precedent vectors that made you and descendant vectors that you will make.

A transition state in your life is not just your move. In the hierarchy, your $T_1$ becomes the *initial condition* for your children's $S_0$.

That is the full loop: **Your transition becomes their stable state.**

### 6. What This Lets You Quantify

With this structure, you can now ask precise questions:

1.  **Heading Inheritance:** Is your current heading $\mathbf{h}_{now}$ correlated with your lineage momentum $\vec{M}_{lineage}$? If yes, you are continuing. If no, you are a turn.
2.  **Transition Inheritance:** Do your transitions have the same Duration, Path Efficiency, and Heading Variance as your parents' transitions? Some families do short, direct, efficient moves. Others do long, meandering, low-efficiency moves.
3.  **Dwell Inheritance:** Is your Dwell Ratio similar to your cohort's? If your siblings all have high transit ratios and you have high dwell ratio, you are the anchor of the cohort.

This is the generalized form: **States with location + heading, Transitions with quantity-as-needed resolution, Individuals as sequences, and Individuals nested in a precedent-descendant hierarchy where each level inherits the vectors of the level below.**

Want me to build a concrete example with this exact hierarchy — say, 3 generations, with 1 focal person, 2 parents, 4 grandparents, each with 2 states + 1 transition, and then compute the lineage momentum and heading shift?
