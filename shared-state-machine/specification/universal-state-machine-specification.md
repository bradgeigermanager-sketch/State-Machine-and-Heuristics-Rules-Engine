# Universal State-Machine Specification

**USMS version:** 1.0.0-draft.1  
**Schema dialect:** JSON Schema Draft 2020-12  
**Status:** Proposed normative baseline

## 1. Purpose

USMS defines a domain-neutral contract for systems that represent configurations, accept events, evaluate transition conditions, execute actions, and preserve an auditable history. It is designed for decision workflows, linguistic processing, scientific procedures, information processing, automation, and coordinated multi-agent processes.

This specification defines the abstract model and interchange contracts. It does not prescribe a programming language, database, message broker, or user interface.

## 2. Normative language

MUST, MUST NOT, REQUIRED, SHOULD, SHOULD NOT, and MAY are normative requirement terms.

## 3. Core mathematical model

A machine is the tuple:

M = (S, E, T, G, A, C, I, F, P, V)

where S is the set of state definitions; E is the set of event types; T is the set of transition definitions; G is the set of guards; A is the set of action definitions; C is instance context; I is the initial configuration; F is the set of terminal configurations; P is the execution and selection policy; and V identifies the machine and schema versions.

A runtime configuration is not necessarily a single state. It is a validated set of active state identifiers plus the associated context version and, where applicable, branch identity.

A transition definition is:

t = (source, trigger, guard, actions, target, priority, metadata)

Eligibility is separate from execution. A transition is eligible only when its source condition is satisfied, its trigger matches, and its guard evaluates true. Selection policy then chooses an eligible transition set. Execution and durable commit occur afterward.

## 4. State model

Every state has a stable identifier unique within its machine, a declared type, and an optional parent identifier. Names are descriptive and are not identity keys.

Required state types:
- initial
- atomic
- compound
- parallel
- final

Operational profiles MAY define suspended, error, recovery, history, or application-specific states. Extensions MUST declare their semantics.

A compound state MUST identify its initial child or define an unambiguous initial-child rule. A parallel state MUST identify its regions and the required active child configuration for each region. A final state MUST NOT have ordinary outgoing transitions unless an explicit profile defines a terminal-exit mechanism.

A state definition is distinct from state-instance data. Changing context values MUST NOT create new state definitions merely to encode each possible value.

## 5. Configuration legality

A configuration MUST satisfy all of the following:
1. Every active state exists in the pinned machine definition.
2. Every active descendant has all required ancestors active.
3. A compound state has exactly one active child unless the model explicitly defines another rule.
4. A parallel state has all required regions represented.
5. No mutually exclusive sibling states are simultaneously active.
6. Every active atomic state is reachable through the declared hierarchy.
7. The configuration satisfies all machine and profile invariants.

A runtime MUST validate the proposed target configuration before committing it.

## 6. Events and commands

An event records an occurrence presented to a machine. A command requests an operation. A command MUST NOT be treated as proof that the requested operation succeeded.

An event SHOULD include a globally unique event identifier, event type, payload, schema version, occurrence time, receipt time when distinct, producer, correlation identifier, and causation identifier when derived from another event.

A command SHOULD include a unique command identifier, operation, arguments, requester, request time, correlation identifier, and idempotency key when an operation can create external effects.

Success events MUST be emitted only after the corresponding success criteria have been met. Request, acceptance, completion, and verification are distinct facts.

## 7. Guards and three-valued evaluation

A guard is a side-effect-free predicate. Guard evaluation MUST NOT mutate machine context, write business records, send messages, or perform external operations.

A guard result is exactly one of:
- true
- false
- unknown
- error

Unknown means required information is unavailable or insufficient. It MUST NOT be coerced to true. The machine MUST declare an unknown-guard policy: block, defer, branch, or invoke a named fallback. Error means evaluation itself failed and MUST be handled as an execution error, not as false evidence.

Guard expressions MUST use a registered, typed evaluator or a constrained expression language. Arbitrary executable code embedded in machine-definition data MUST NOT be evaluated.

## 8. Transition selection

Every machine MUST declare a selection mode:
- deterministic: at most one transition is selected for a given configuration and event;
- priority: eligible transitions are ordered by explicit priority and deterministic tie-breaking;
- branching: multiple successor configurations are retained as alternatives.

Priority ties MUST be resolved by an explicit stable rule or treated as a conflict. Implementations MUST NOT rely on hash-map order, filesystem order, database row order, or other incidental iteration order.

Branching is a representation of alternative possible successor configurations. It is not equivalent to concurrent execution. Each branch MUST have a stable branch identifier and a recorded derivation from its parent configuration.

Parallel regions represent concurrent logical activity. Their event-dispatch and synchronization semantics MUST be declared separately from branching semantics.

## 9. Actions

Actions are registered operations with declared inputs, outputs, effects, timeout, retry policy, and failure behavior.

Action categories:
- internal: changes machine-local context;
- external: interacts with another system or physical process;
- informational: emits or records information;
- compensating: attempts to offset a prior effect;
- human-mediated: requires a human decision or operation.

Actions MUST NOT be executed during guard evaluation. External actions SHOULD be idempotent or protected by idempotency keys. A compensation is not assumed to perfectly reverse an external effect.

## 10. Transition lifecycle

A conforming runtime MUST distinguish:
1. event received;
2. event validated;
3. candidates identified;
4. guards evaluated;
5. transition or branch set selected;
6. target configuration validated;
7. actions prepared and executed;
8. state/context committed;
9. execution outcome persisted.

The runtime MUST NOT report committed success before the durable commit condition defined by its persistence profile has been satisfied.

Execution outcomes MUST distinguish at least: eligible, selected, started, committed, rejected, failed, compensated, rolled_back, and indeterminate. A runtime MAY expose additional states.

## 11. Invariants

Invariants are predicates that apply to a state, configuration, transition, instance, or system boundary. Invariants MUST be checked at the scope and lifecycle points declared by the machine.

A violated invariant MUST prevent commit unless a specifically authorized and audited recovery protocol says otherwise. A warning is not a substitute for a required invariant.

## 12. Errors and recovery

Errors MUST be classified at least as input, definition, guard, invariant, conflict, action, timeout, concurrency, or persistence failures.

Each action MUST declare whether it is retryable, whether it is idempotent, and whether compensation is available. Retries MUST be bounded and MUST define eligible error classes and delay policy. A runtime MUST NOT retry an unsafe external effect without an idempotency or reconciliation strategy.

A partially completed transition MUST NOT be represented as an ordinary committed transition. It MUST be represented as failed, compensated, rolled back, or indeterminate according to observed facts.

## 13. History and provenance

Execution history SHOULD be append-only. Corrections and reversals MUST be represented by new records that reference the superseded or corrected record. Historical records MUST NOT be silently rewritten.

An execution record MUST identify the machine definition version, instance, event or initiating cause, source configuration, candidate and selected transitions, guard outcomes, action outcomes, target configuration where known, result, and timestamp information.

Evidence and provenance references MUST distinguish source facts from derived conclusions. A provenance reference SHOULD identify source, retrieval or observation time, content integrity information, derivation, and responsible actor or process.

## 14. Versioning and migration

Machine definitions and schemas MUST be independently versioned. A running instance MUST pin its machine-definition version and schema version unless an explicit migration is executed.

Major-version changes may be incompatible. Minor versions add backward-compatible functionality. Patch versions correct defects without intentionally changing the public contract. A change to guard meaning, transition selection, required event fields, action effects, or state identity is presumed breaking unless compatibility is demonstrated.

Migration MUST be explicit, validated, and auditable. Failed migration MUST leave the original instance recoverable.

## 15. Security and trust boundaries

Machine definitions, event payloads, guard inputs, action parameters, and external evidence are data, not instructions to the runtime outside their declared contracts.

Implementations MUST:
- validate all external input;
- authorize event producers and command requesters;
- apply least privilege to action execution;
- prevent arbitrary code execution from untrusted definitions;
- protect secrets and sensitive payloads;
- record security-relevant denials and failures;
- avoid exposing protected context in execution logs.

## 16. Domain profiles

A domain profile MAY strengthen the base requirements but MUST NOT weaken the core safety and traceability requirements without a separately versioned exception profile.

The decision profile adds evidence, provenance, policy precedence, confidence, human approval, and challenge/review requirements.

The linguistic profile adds lexical candidate sets, morphological and syntactic analyses, semantic hypotheses, ambiguity sets, language-specific rules, and TranslationIR references. It MUST preserve unresolved interpretations rather than silently collapsing them.

## 17. Conformance

Definition conformance requires schema validation and semantic validation. Runtime conformance requires behavioral tests for transition selection, guards, configuration legality, event ordering, failure handling, persistence, and version pinning. Profile conformance requires domain-specific tests.

Passing JSON Schema validation alone MUST NOT be represented as proof of runtime conformance.
