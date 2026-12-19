# Linguistic-Processing Profile

**Profile ID:** `linguistic-processing`  
**Profile version:** 1.0.0-draft.1  
**Base:** USMS 1.0.0-draft.1

## Purpose

This profile specializes the shared machine model for lexical acquisition, morphological and grammatical analysis, semantic interpretation, translation, and TranslationIR construction. It is designed to be consumed by a separate linguistic state-machine library; it does not merge that library into the decision engine.

## Domain objects

The linguistic implementation SHOULD represent at least:

- **Token:** source span, surface form, normalization, tokenization method, and provenance.
- **Lexical candidate:** lexical entry reference, lemma, part of speech, morphology, candidate sense, and source evidence.
- **Morphological analysis:** feature bundle, segmentation, rule/version, and confidence or uncertainty.
- **Syntactic hypothesis:** structured relation or parse candidate with source spans and supporting rules.
- **Semantic hypothesis:** concept/sense assignment and compositional interpretation with evidence links.
- **Ambiguity set:** a stable collection of competing interpretations, including unresolved alternatives and reasons they remain viable.
- **Translation relation:** source/target language, concept or sense relation, directionality, register, domain, and evidence.
- **TranslationIR node/edge:** typed intermediate representation with stable identity, links to source spans, and derivation provenance.
- **Resolution record:** evidence and rule versions supporting promotion, rejection, or retention of a candidate.

Lexical knowledge (including SMLKS records) is an evidence/knowledge source. TranslationIR is an intermediate representation. State-machine transitions are operations over the analysis process. These layers MUST remain distinct.

## Profile invariants

1. Token and source-span identity MUST remain traceable through derived representations.
2. Competing lexical, morphological, syntactic, and semantic hypotheses MUST be retained while evidence is insufficient to distinguish them.
3. Candidate ranking MUST NOT be presented as certainty or proof of correctness.
4. An unresolved ambiguity MUST remain explicit in the output; it MUST NOT be silently collapsed to the top-ranked candidate.
5. A resolution MUST record the evidence, contextual features, rule versions, and threshold or decision policy that justified it.
6. Language-specific rules MUST be versioned and scoped to language, dialect, register, domain, and applicable construction where relevant.
7. Cross-language lexical equivalence MUST NOT be assumed from word-form similarity alone.
8. Every TranslationIR node/edge that materially contributes to a result SHOULD link to its source token/span and derivation provenance.

## Recommended processing stages

A machine may use stages such as input acceptance, tokenization, lexical candidate generation, morphology, syntactic hypothesis generation, semantic composition, contextual resolution, TranslationIR validation, and realization. The stages are not necessarily linear: ambiguity can branch, analyses can be revised when new context arrives, and multiple parses may coexist.

## Branching semantics

Branching represents competing interpretations, not simultaneous completion of independent tasks. Each branch MUST preserve:

- stable branch ID and parent lineage;
- the interpretation or assumption distinguishing it;
- candidate lexical/syntactic/semantic records;
- evidence and provenance references;
- language/rule versions;
- confidence or uncertainty representation, when used;
- pruning or resolution history.

Pruning a branch is an auditable resolution action, not evidence that the discarded interpretation was never plausible. If no interpretation crosses the declared resolution threshold, the machine MUST preserve an unresolved state or return a structured ambiguity set.

## Knowledge-source interface

SMLKS adapters SHOULD normalize dictionaries, Wiktionary-derived records, morphology resources, corpora, and controlled terminologies into typed lexical/evidence records. Source-specific extraction MUST NOT overwrite source material. Store source identity, retrieved version/snapshot, license/usage metadata where applicable, and provenance.

## Relationship to TranslationIR

TranslationIR is the typed intermediate graph consumed and produced by linguistic operations. The state machine controls when nodes/edges are proposed, validated, revised, or resolved; it is not itself the semantic graph. A TranslationIR validator SHOULD enforce node/edge type constraints, referential integrity, source-span traceability, and ambiguity preservation.

## Runtime requirements beyond the base profile

A production linguistic runtime will require branch persistence, branch comparison/merge policies, bounded hypothesis generation, ambiguity-set APIs, language-rule plug-ins, and tests for ambiguity preservation. Runtime 0.1 in this repository only emits branch proposals; it does not yet persist or execute independent branch histories.
