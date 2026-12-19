# Hierarchy Capability and Migration Rules

## Capability declaration

A runtime MUST publish a machine-readable capability declaration containing supported schema versions and semantic-profile versions; supported state kinds; support for compound nesting and parallel regions; supported transition trigger kinds; run-to-completion and eventless-transition support; action effect classes and transaction guarantees; maximum supported microsteps and branches; and persistence and replay guarantees.

A machine definition MUST NOT be accepted merely because its JSON Schema validates. The selected runtime must also support every semantic feature it uses.

## Compatibility

- A patch release MUST NOT change the interpretation of an existing valid definition.
- A minor release may add optional fields or capabilities, but a runtime may reject them if unsupported.
- A major release may change semantics and requires an explicit migration.
- Existing instances remain pinned to the exact machine definition and schema version with which they were created.
- Migration is a recorded operation with source version, target version, mapping, validation result, actor, timestamp, and rollback/recovery disposition.

## Migration algorithm

1. Load the exact source definition and instance snapshot.
2. Validate source snapshot against the source version.
3. Resolve an explicit migration plan; do not infer destructive state mappings.
4. Transform state configuration and context into a staged target snapshot.
5. Validate the target definition, target configuration, context schema, and invariants.
6. Record a migration proposal and its provenance.
7. Commit the new pinned version atomically with the migration record.
8. Retain the prior snapshot and migration evidence for audit and recovery.

If a state is removed or split, the migration MUST specify how active instances map to valid successor configurations. Ambiguous mappings require human/profile-level resolution or a set of preserved hypotheses; they must not be silently collapsed.

## Capability mismatch

If a runtime cannot execute a feature, it MUST reject the operation with a structured unsupported-capability error identifying the feature and required profile. It MUST NOT silently flatten a compound state, serialize a parallel state, ignore a completion transition, or discard a history value.
