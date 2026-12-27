import unittest
from informed_agency import (AgencyRecord, State, Agency, Pressure, Authority,
                             Voluntariness, Response, evaluate_agency)


def complete(**kwargs):
    base = dict(decision_owner_identified=True, authority_basis_verified=True,
        scope_defined=True, facts_separated_from_assumptions=True,
        material_reasons_explained=True, material_alternatives_presented=True,
        material_risks_and_tradeoffs_disclosed=True, uncertainty_disclosed=True,
        competence_limits_disclosed=True, conflicts_disclosed=True,
        questions_and_disagreement_permitted=True, reasonable_consideration_time=True,
        source_access_or_independent_review_available=True,
        recipient_understanding_checked=True)
    base.update(kwargs)
    return AgencyRecord(**base)


class InformedAgencyTests(unittest.TestCase):
    def test_complete_advice_supports_agency(self):
        r = complete(act_type="advice", authority_basis_verified=False)
        result = evaluate_agency(r)
        self.assertEqual(result.agency, Agency.ENABLED)
        self.assertEqual(result.voluntariness, Voluntariness.SUPPORTED)

    def test_expertise_or_advice_does_not_create_authority(self):
        result = evaluate_agency(AgencyRecord(act_type="instruction", scope_defined=True))
        self.assertEqual(result.authority, Authority.NOT_ESTABLISHED)
        self.assertEqual(result.response, Response.CLARIFY_AUTHORITY)

    def test_material_alternatives_missing_blocks_full_agency(self):
        result = evaluate_agency(complete(material_alternatives_presented=False))
        self.assertNotEqual(result.agency, Agency.ENABLED)
        self.assertIn("material alternatives", result.missing_elements)

    def test_questions_and_disagreement_must_be_permitted(self):
        result = evaluate_agency(complete(questions_and_disagreement_permitted=False))
        self.assertNotEqual(result.agency, Agency.ENABLED)

    def test_pressure_indicator_is_not_automatically_proven_coercion(self):
        result = evaluate_agency(complete(pressure_indicators=True))
        self.assertEqual(result.pressure, Pressure.PRESENT_FOR_REVIEW)
        self.assertNotEqual(result.pressure, Pressure.SUBSTANTIATED)

    def test_substantiated_retaliation_undermines_agency(self):
        result = evaluate_agency(complete(retaliation_for_declining=True))
        self.assertEqual(result.agency, Agency.UNDERMINED)
        self.assertEqual(result.voluntariness, Voluntariness.CONSTRAINED)

    def test_material_deception_triggers_restoring_options(self):
        result = evaluate_agency(complete(material_omission_or_deception=True))
        self.assertEqual(result.response, Response.RESTORE_OPTIONS)

    def test_refusal_is_not_a_negative_finding(self):
        result = evaluate_agency(complete())
        self.assertNotIn("refusal", " ".join(result.guardrails).lower())

    def test_conflicting_evidence_is_not_silently_resolved(self):
        result = evaluate_agency(complete(conflicting_evidence=True))
        self.assertEqual(result.evidence_state, State.CONFLICTED)
        self.assertEqual(result.response, Response.SEEK_INDEPENDENT_REVIEW)

    def test_urgent_action_requires_authority_scope_and_review(self):
        result = evaluate_agency(complete(urgency_evidenced=True,
            protective_authority_verified=True, restriction_narrow_and_time_limited=True,
            urgent_review_defined=True))
        self.assertEqual(result.response, Response.URGENT_LIMITED_PROTECTION)

    def test_urgency_alone_does_not_authorize_restriction(self):
        result = evaluate_agency(complete(urgency_evidenced=True))
        self.assertEqual(result.response, Response.PAUSE_IF_SAFE)

    def test_material_error_requires_correction_and_notification(self):
        result = evaluate_agency(complete(material_error_discovered=True))
        self.assertEqual(result.response, Response.CORRECT_AND_NOTIFY)

    def test_valid_instruction_is_distinct_from_agreement(self):
        result = evaluate_agency(complete(act_type="instruction"))
        self.assertIn("compliance does not prove agreement or endorsement", result.guardrails)

    def test_conflicts_and_incentives_are_part_of_informed_support(self):
        result = evaluate_agency(complete(conflicts_disclosed=False))
        self.assertIn("conflicts", result.missing_elements)

    def test_recipient_understanding_is_checked(self):
        result = evaluate_agency(complete(recipient_understanding_checked=False))
        self.assertIn("recipient understanding", result.missing_elements)


if __name__ == "__main__":
    unittest.main()
