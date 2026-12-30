# Policy Candidate Audit Record

The JSON Schema in the sibling schemas directory defines the machine-readable contract. Illustrative YAML:

```yaml
id: policy_candidate.example
classification: inferred_de_facto
lifecycle_status: under_review
statement:
  original_text: null
  normalized_interpretation: null
  interpretation_confidence: unknown
  source_spans: []
source:
  references: []
  first_observed: null
  last_observed: null
  contexts: []
evidence:
  supporting: []
  contrary: []
  alternative_explanations: []
  evidence_level: E0
governance:
  issuing_authority: unknown
  authorization_status: not_established
  authorization_evidence: []
  scope: unknown
behavior:
  actors_or_roles: []
  required_actions: []
  prohibited_actions: []
  permitted_actions: []
  exceptions: []
  consequences: []
relationships:
  parent_goals: []
  related_policies: []
  related_procedures: []
  conflicts: []
privacy:
  audit_authority_reference: null
  data_minimization_notes: []
  access_classification: unknown
  retention_rule: unknown
review:
  findings: []
  unresolved_questions: []
  reviewer_disposition: pending
  review_events: []
```

Never replace original text with normalized interpretation. Append interpretation versions and review events with actor, timestamp, source references, method/version, rationale, and prior-version link. Corrections must not erase historical records.
