# Requirements-to-tests compiler

**Status:** Draft reference taxonomy v1.0.0. This compiler derives a conservative test plan from declared preservation and operational requirements. It does not infer requirements from data or execute tests.

## 1. Why compile requirements first

A technology-pair matrix is not enough. The purpose of a translation determines what must be preserved. The same source/target pair may be acceptable for a disposable analytics extract and unacceptable for a legally retained record, a database migration, or a system requiring operational continuity.

Each requirement must have a stable ID, a property or operation, and a rationale. A known property maps to one or more independent equivalence dimensions. A domain-specific or unknown property must be explicitly classified by a responsible reviewer. Unmapped requirements make the compiled result not ready for assessment; they are never silently dropped.

## 2. Dimension mapping

The initial conservative taxonomy maps:
- Exact file/object bytes and digest requirements to byte equivalence.
- Directory hierarchy, hard links, symbolic links, and graph structure to structural equivalence (some also require operational or semantic tests).
- Database constraints, keys, types, nullability, indexes, and ACL metadata to schema, often combined with semantic or operational tests.
- Units, coordinate systems, temporal meaning, missingness, and entity identity to semantic equivalence (coordinate systems also require schema checks).
- Explicit physical identity requirements to physical equivalence.
- Backup/restore, rollback, concurrency, locking, atomic rename, permission enforcement, and snapshot restore to operational equivalence.

Mappings are not exclusive. For example, a property can require schema and semantic validation. A single test dimension cannot stand in for another.

## 3. Compilation outcomes

The compiler returns required preservation properties, required equivalence dimensions, named operational requirements, a generated dimension-specific test plan, unresolved requirement IDs, and a ready-for-assessment flag.

If any requirement is unmapped, the result is not ready for assessment. A human may supply explicit dimensions after documenting the rationale. Unknown operational names similarly require review and explicit addition to the reviewed operation taxonomy.

## 4. Connecting to the planner

Use the compiled properties, dimensions, and operations as the inputs to TranslationRequest. Do not construct a request that omits unresolved requirements. The planner then checks whether the candidate route declares preservation, known loss, evidence, version/configuration context, and coverage of the required dimensions and operations.

The planner's generated test plan is route-oriented. The compiler's test plan is requirement-oriented. Compare both; their union may be used for testing, but do not remove a requirement-derived test because a route does not list it as already tested. Lack of route coverage must remain NEEDS_EVIDENCE.

## 5. Guardrails

1. No empty requirement set.
2. Requirement IDs are unique and stable within a request.
3. Every requirement has a rationale.
4. Unmapped requirements prevent assessment readiness.
5. Custom mappings require explicit dimension declarations.
6. Named operational tests are not generalized to all operations.
7. Multi-dimensional requirements retain all mapped dimensions.
8. Requirement compilation does not imply route compatibility, authorization, or execution.
9. Requirement changes create a new compiled assessment input and require reassessment.
10. Do not equate missing requirement data with a negative finding or a satisfied requirement.

## 6. Reference implementation and tests

- python/translation_requirements.py
- tests/test_translation_requirements.py

The taxonomy is intentionally incomplete. Extend it only with reviewed mappings and tests; do not infer domain semantics from similar property names.
