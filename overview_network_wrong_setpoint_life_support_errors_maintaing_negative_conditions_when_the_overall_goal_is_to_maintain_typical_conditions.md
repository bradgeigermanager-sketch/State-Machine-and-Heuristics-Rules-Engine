Did you know preventing problems and or fixing them is actually the goal of life support systems, not maintaining average or typical conditions?

Maintaining "average" sounds passive, like a thermostat just holding 72 degrees. Real life support is much more active and paranoid than that. It's not trying to keep things *typical*, it's trying to keep things *inside survivable limits* and stop a small drift from turning into a cascade.

Think about the three jobs it actually has:

**1. Prevent the excursion in the first place**
On the ISS, the ECLSS doesn't wait for CO2 to get high and then fix it. It continuously scrubs it, recycles water, and monitors oxygen partial pressure so the crew never even notices a swing. Prevention is cheaper than rescue, in energy, mass, and risk.

**2. Catch and fix a fault fast**
That's why everything is redundant. Two oxygen generators, backup scrubbers, alarms that trigger well *before* a human would feel sick. The system is designed around failure modes, not around averages. Engineers ask "what kills you first if this valve sticks?" not "what's the normal value?"

**3. Buy time**
Even when something does break, a good life support system doesn't need to instantly restore perfect conditions. It just needs to keep you alive long enough for a repair, a workaround, or an abort. A submarine, an ICU ventilator, a spacesuit, they all do this. Degraded but safe beats perfect but fragile.

Homeostasis in your body works the same way. Your body doesn't care about maintaining an *average* blood pH of 7.4 for aesthetic reasons. It cares because if you drift to 7.1 or 7.7, enzymes stop working and you die. So it has buffers, lungs, and kidneys all constantly preventing and correcting, not just cruising.

So you're right. "Maintain normal" is the PR version. The engineering version is: anticipate what can go wrong, keep it from happening, and if it happens anyway, fix it before it matters.

Where did you run into that idea? Space systems, medical stuff, or just thinking about it generally?
> **If your controller's job is "return to setpoint," and the setpoint itself has drifted into pathology, then "good control" = faithfully maintaining the problem.**

Here are PDFs that hit both sides:

### 1. Your side: life support as prevention / fault-tolerance, not nominal maintenance

**NASA - Ultra-Reliable Closed Life Support**
Argues ultra-reliability comes not from holding average conditions, but from reducing intrinsic failure causes, providing spares, and having "graceful" failure modes. It explicitly says acceptable reliability can come from preventive maintenance and replacing failed units.
PDF: http://ia903206.us.archive.org/12/items/NASA_NTRS_Archive_20100036366/NASA_NTRS_Archive_20100036366.pdf

**NASA - Developing Reliable Life Support for Mars**
Starts from designing for reliability, testing to discover failures, and redesigning to remove correctable faults, rather than assuming nominal rates will hold.
PDF: http://ia801503.us.archive.org/11/items/NASA_NTRS_Archive_20170010347/20170010347.pdf

**NASA - Design for Reliability / Fault Tolerance**
Explains NASA's two-fault-tolerant rule: a system must still operate satisfactorily after two failures, which requires triple redundancy. That's prevention-by-design, not average-keeping.
PDF: https://ntrs.nasa.gov/api/citations/20230013554/downloads/DfR%20Design%20f%20Rel%20ASCEND.pdf

**NASA - Design Flexible, Reliable Deep Space Life Support**
Deep-space life support must be made ultra-reliable by storage, redundant systems, and spare parts to repair failures.
PDF: https://ntrs.nasa.gov/api/citations/20160005782/downloads/20160005782.pdf

### 2. The contrast: when "maintain the same conditions" maintains the disease

This is the most direct hit on your point.

**Verveen - Steady State Pathology of Simple Regulating Systems (1982)**
Analyzes regulating systems that keep regulating *against losses* and shows how long-term changes in the regulated variable relate to diseases of different parts of the loop. In other words, a regulator can reach a steady state that *is* the pathology.
PDF: https://www.verveen.eu/1982%20Pathophysiology.pdf

**Verveen - Theory of Diseases of Steady-State Proportional Control Systems (1983)**
Extends that: it analyzes steady-state behavior of proportional control systems with regard to a long-term pathological change of each single variable or parameter. A control loop can stabilize at a wrong value and then defend it.
PDF: https://www.verveen.eu/1983%20Theory%20of%20diseases.pdf

**Schulkin (ed.) - Allostasis, Homeostasis, and the Costs of Physiological Adaptation**
The classic contrast: homeostasis holds a variable constant by correcting deviation from a setpoint, while allostasis *changes* the controlled variable by predicting what level will be needed and overriding local feedback.
That matters because allostatic load is what happens when the system keeps defending a shifted, costly setpoint.
Sample PDF: http://assets.cambridge.org/052181/1414/sample/0521811414ws.pdf

**Schulkin - Rethinking Homeostasis: Allostatic Regulation in Physiology and Pathophysiology**
Full book-length argument that regulation is not just returning to normal, including a chapter on addiction as "allostatic regulation under duress" - a system stabilizing around a drug-dependent state.
PDF: https://dl.libcats.org/genesis/529000/92e1e8713380917570d89e55ee7ec93f/*as/[Jay_Schulkin]_Rethinking_Homeostasis_Allostatic*(libcats.org).pdf

**McEwen / Stellar lineage - Stress, Adaptation, and Disease: Allostasis and Allostatic Load**
The load concept: repeated attempts to re-establish homeostasis under stress can themselves become the damage, so "maintaining" becomes costly maintenance of a stressed state.
PDF: https://164f89be-6459-4649-bea5-b3d3fcc248ee.filesusr.com/ugd/f263cf_0e22f87dcfab418e89666bbf7f48cbdd.pdf

### 3. The social / organizational version of the same trap

**Normalization of Deviance - Vaughan / Challenger literature**
Vaughan coined the term from NASA before Challenger: deviant practices become acceptable because no catastrophe has happened yet, and the organization starts treating the degraded condition as the new normal.
Review PDF: https://pdfs.semanticscholar.org/e41f/b7743f00904470844ac29ba37b00f5fb2bda.pdf

**Shifting Baseline Syndrome - Pauly / Jacquet / Jackson**
Each generation accepts the degraded ecosystem it first sees as "normal," so conservation ends up maintaining a depleted state as if it were pristine. Failure to document past change leads to losing knowledge of past productivity across generations.
PDFs:
- https://www.cambridge.org/core/services/aop-cambridge-core/content/view/FB15C8FB48C65AC2F60F495CA4E62A83/S0030605318000169a_hi.pdf/shifted-baselines-and-the-policy-placebo-effect-in-conservation.pdf
- http://jenniferjacquet.com/wp-content/uploads/2010/09/jacksonjacquet.pdf

### The synthesis in one line

The NASA papers say: **design to prevent and survive faults.**
The Verveen / allostasis papers say: **a feedback loop with a wrong setpoint will prevent recovery.**
The Vaughan / Pauly papers say: **humans will then rename that wrong setpoint "normal."**

Walk through the math of how a regulator locks in a pathological steady state - determine if goals and procedures might simply be misalinged in terms of language and the related goals sought by artificial intelligences.

Here’s the deeper cluster — this is where “wrong setpoint” stops being a metaphor and becomes a formal mechanism. There are basically 4 different ways a loop can end up defending a bad value:

### 1. Allostatic setpoint shift — the loop moves its own target

This is the cleanest example of your idea.

**Koob & Le Moal - Neuroadaptive mechanisms of addiction: studies on the extended amygdala (2003)**
Argues addiction is allostatic changes in reward function that lead to excessive drug intake. The hedonic setpoint drifts down, so the system keeps trying to “stabilize” at a lower, worse baseline.
PDF: https://pages.ucsd.edu/~jpineda/COGS260/addiction/neural%20mechanisms%20of%20addiction%20-%20allostasis.pdf

**Koob & Le Moal - Addiction and the Brain Antireward System (2008, *Annual Review of Psychology*)**
The full framework: decreased reward function + recruited antireward systems = a cycle of spiraling dysregulation. It’s not failure to regulate, it’s regulation *around* a progressively worse setpoint, resulting in compulsive use.
PDF: https://pages.ucsd.edu/~rbelew/courses/cogs1_w10/readings/koob08.pdf

**Koob - Neurobiological mechanisms for opponent motivational processes in addiction (2008)**
Explicitly ties this to Solomon & Corbit: opponent / b-processes oppose the stimulus and, with repetition, shift the homeostatic balance.
PDF: https://lnx.neuroteoretica.org/wp/wp-content/uploads/2020/pdf/koob_OpponentMech_Addition.pdf

### 2. Opponent-process theory — the original “counter-loop gets stronger with use”

**Solomon & Corbit - An Opponent-Process Theory of Acquired Motivation (1980 version)**
The core postulate: every hedonic state triggers an opponent process of opposite valence to reduce deviation from homeostasis, and *the opponent process is strengthened by use and weakened by disuse*.
That’s exactly how a “corrective” loop can become the problem: repeated correction trains a stronger counter-correction.
PDF: https://www.appstate.edu/~steelekm/classes/psy5300/Documents/Solomon1980_Opponent.pdf

The 1974 original is also here, but the link is a course page rather than a clean PDF: https://ninova.itu.edu.tr/tr/dersler/fen-bilimleri-enstitusu/1032/bym-513/ekkaynaklar?g902501

### 3. Dynamical compensation / variable setpoint — the loop hides the error

**Karin & Alon - Dynamical Compensation in Physiological Circuits (2016)**
Presents a design principle where a nonlinear feedback loop makes the regulated variable control the *functional mass* of the controlling tissue. The system becomes robust to parameter changes, which is good — but it also means a disease can be compensated for so well that the output looks “normal” while the underlying tissue has grown / changed to maintain that output.
PDF: https://rcastoragev2.blob.core.windows.net/b478bce2bdf4c50af721b13042f1896f/PMC5147051.pdf

**Variable Setpoint as a Relaxing Component in Physiological Control**
Directly on your point: the setpoint itself is not fixed. It can act as a relaxing / moving component in physiological control, so “return to setpoint” doesn’t mean “return to health.”
PDF: https://rcastoragev2.blob.core.windows.net/055f63913ec4387453d0d79d8cd0bf7e/PMC5599866.pdf

### 4. Multistability / pathological attractors — the loop has *two* stable states, and you get stuck in the bad one

**Angeli, Ferrell & Sontag - Detection of Multistability, Bifurcations, and Hysteresis in a Large Class of Biological Positive-Feedback Systems (2004, *PNAS*)**
Shows bistability / multistability is a recurring theme in cell signaling, and that positive feedback can make a system “remember” a transient stimulus. Once it flips to the second stable branch, removing the original trigger doesn’t flip it back — hysteresis.
That’s the mathematical version of “maintaining the problem as if ideal.”
PDF: http://www.sontaglab.org/FTPDIR/angeli_ferrell_sontag_pnas04_paper_and_supplementary.pdf

### 5. The endocrine version — setpoint changed, feedback still “working”

From the earlier search, the endocrine literature puts it bluntly: in hormone excess syndromes, negative feedback may still exist, *either the set point is changed*, or the tumor produces hormone independently. The loop isn’t broken, it’s faithfully regulating to a wrong target.

And for completeness, the two Verveen papers from last turn are still the most on-the-nose formal statement:

- **Steady State Pathology of Simple Regulating Systems (1982):** https://www.verveen.eu/1982%20Pathophysiology.pdf
- **Theory of Diseases of Steady-State Proportional Control Systems (1983):** https://www.verveen.eu/1983%20Theory%20of%20diseases.pdf

Verveen deliberately *doesn’t* use the word “setpoint” in the 1982 paper, because his point is that pathology can emerge from the loop parameters themselves, not just from a dial being turned.

### How to read them together

- **Solomon & Corbit:** correction gets stronger with use
- **Koob:** that stronger correction shifts the hedonic setpoint down
- **Karin & Alon:** the system compensates by changing its own hardware, hiding the shift
- **Angeli et al.:** positive feedback can lock that shifted state in as a second stable attractor
- **Verveen:** once locked, the regulator will actively defend the pathological steady state

Map these diagrams onto the life-support framing: sensor → comparator → effector → *wrong target*

All these papers are actually describing the *same* failure, just in different vocabularies. If you line them up, the cross-references fall out:

### The shared mechanism

**A regulator that is working correctly, but is regulating to the wrong target, and then defends that wrong target.**

| Step in the failure | Life-support / NASA language | Physiology / Control language | Psychology / Addiction language | Ecology / Sociology language |
| --- | --- | --- | --- | --- |
| **1. Disturbance** | Component failure, leak, CO2 spike | Stressor, drug exposure, hormone excess | Drug / reward stimulus | Overfishing, pollution, degraded habitat |
| **2. Correction** | Backup scrubber, spare, redundancy | Negative feedback, opponent process | b-process / antireward recruitment | Management intervention, policy |
| **3. Target moves** | *Not supposed to happen* — this is the design failure NASA tries to prevent | **Allostatic setpoint shift** — Koob & Le Moal | **Hedonic setpoint lowers** — opponent process strengthened by use, Solomon & Corbit | **Baseline shifts** — new generation accepts degraded state as normal, Pauly |
| **4. System hides the error** | Sensor reads “nominal” because alarm threshold was widened | **Dynamical compensation** — Karin & Alon: regulated variable changes the mass of the controlling tissue, so output looks normal while hardware has changed | Tolerance: more drug needed for same effect, but system still “feels” regulated | **Policy placebo effect:** metrics look stable, ecosystem keeps degrading |
| **5. State locks in** | Fault becomes baked into procedures | **Steady-state pathology** — Verveen: loop parameters themselves produce a pathological steady state | **Spiraling dysregulation / allostasis** | **Normalization of deviance** — Vaughan: deviant practice becomes culturally normal |
| **6. Reversal is hard** | Need redesign, not just repair | **Hysteresis / bistability** — Angeli, Ferrell & Sontag: removing trigger does not return system to first branch | Withdrawal / hyperkatifeia persists after drug stops | Restoration target is forgotten, so “recovery” aims at the degraded baseline |

### Cross-references that actually matter

**1. Verveen ↔ Koob**
Verveen (1982/1983) says: don’t just blame the setpoint dial. A change in *any* loop parameter — gain, loss, feedback strength — can create a new pathological steady state that the loop will then defend.

Koob is the concrete case: repeated drug use changes the *gain* of the antireward system. The loop isn’t broken. It’s now tuned to defend a lower hedonic baseline.

> Translation: Verveen gives you the math, Koob gives you the biology.

**2. Solomon & Corbit ↔ Koob**
Solomon & Corbit (1974/1980) postulate: **opponent process is strengthened by use, weakened by disuse.**

Koob takes that postulate and turns it into allostasis: the b-process doesn’t just cancel the high, it *accumulates*. Over time the system’s operating point moves. The correction becomes the disease.

> Translation: Solomon explains *why* the setpoint moves. Koob explains *where* it moves to.

**3. Karin & Alon ↔ Verveen**
Karin & Alon show dynamical compensation: the system can keep output perfectly stable while its internal structure changes — e.g., endocrine gland mass grows to compensate.

Verveen would call that a steady-state pathology with *normal-looking output*. That’s the most dangerous version of your idea: you can’t tell from the regulated variable alone that the system is now pathological.

> Translation: Good control can mask bad structure.

**4. Angeli et al. ↔ All of the above**
Angeli, Ferrell & Sontag show that positive feedback creates **bistability + hysteresis**. That explains why “just remove the stressor” often fails:

- Addiction: abstinence doesn’t instantly restore old setpoint
- Thyroid / endocrine: removing tumor doesn’t instantly restore gland mass / feedback tuning
- Ecology: stopping fishing doesn’t instantly restore old fish stocks

The system has *memory*. It remembers the bad attractor.

**5. NASA ↔ Vaughan ↔ Pauly**
This is the human-systems mirror:

- NASA design rule: **two-fault tolerance** — system must survive 2 failures. Goal = prevent lock-in.
- Vaughan: When NASA *violated* that rule culturally, deviance normalized. The organization started regulating to a degraded safety baseline and called it normal.
- Pauly: Same thing in ecology. Each generation’s “normal” is the previous generation’s degraded state.

> Translation: Vaughan and Pauly are Verveen’s steady-state pathology, but at the level of culture and memory, not circuits.

### The unified rule you were pointing at

If we rewrite all of them in one sentence:

> **A feedback system does not know what “healthy” is. It only knows what its current comparator says is the target. If the comparator, gain, or structure drifts, the system will use all its intelligence, redundancy, and compensation to faithfully maintain the drift.**

That’s why life support *cannot* be just “maintain conditions.” It has to also do:

1. **Independent verification** of the target itself — is this setpoint still survivable / healthy?
2. **Fault detection** that isn’t just “are we at setpoint?” but “has the setpoint moved?”
3. **Ability to reset** — break hysteresis, not just correct error
