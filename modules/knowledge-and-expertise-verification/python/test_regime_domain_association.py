import unittest

from regime_domain_association import (
    Action, RegimeDomainRecord, State, assess_regime_domain_association,
)


class RegimeDomainAssociationTests(unittest.TestCase):
    def test_geographic_presence_does_not_imply_endorsement(self):
        r = RegimeDomainRecord(reference_defined=True, relationship_exists=True,
                               relationship_type_specific=True, scope_verified=True,
                               dates_verified=True, evidence_verified=True,
                               literal_claim_separated_from_implication=True,
                               implication_identified=True, implication_supported=None,
                               context_preserved=True, role_verified=True,
                               voluntary_agency_assessed=True, authority_scope_verified=True)
        result = assess_regime_domain_association(r)
        self.assertEqual(result.state, State.UNKNOWN)
        self.assertIn("geographic presence does not establish ideological support or endorsement",
                      result.non_entailments)

    def test_undefined_regime_or_domain_requires_definition(self):
        result = assess_regime_domain_association(RegimeDomainRecord())
        self.assertIn(Action.DEFINE_REFERENCED_SYSTEM, result.actions)

    def test_unsupported_implication_requires_correction(self):
        result = assess_regime_domain_association(RegimeDomainRecord(
            reference_defined=True, relationship_exists=True,
            relationship_type_specific=True, scope_verified=True,
            dates_verified=True, evidence_verified=True,
            literal_claim_separated_from_implication=True,
            implication_identified=True, implication_supported=False,
            context_preserved=True, role_verified=True,
            voluntary_agency_assessed=True, authority_scope_verified=True,
        ))
        self.assertEqual(result.state, State.SUPPORTED)
        self.assertIn(Action.CORRECT_OR_CONTEXTUALIZE, result.actions)

    def test_historical_connection_needs_temporal_review(self):
        result = assess_regime_domain_association(RegimeDomainRecord(
            reference_defined=True, relationship_exists=True,
            relationship_type_specific=True, scope_verified=True,
            dates_verified=False, evidence_verified=True,
        ))
        self.assertIn(Action.CHECK_TEMPORAL_VALIDITY, result.actions)

    def test_material_conflict_is_not_collapsed_to_unknown(self):
        result = assess_regime_domain_association(RegimeDomainRecord(material_conflict=True))
        self.assertEqual(result.state, State.CONFLICTED)
        self.assertIn(Action.INDEPENDENT_REVIEW, result.actions)

    def test_voluntary_agency_is_separate_from_participation(self):
        result = assess_regime_domain_association(RegimeDomainRecord(
            reference_defined=True, relationship_exists=True,
            relationship_type_specific=True, scope_verified=True,
            dates_verified=True, evidence_verified=True,
            literal_claim_separated_from_implication=True,
            implication_identified=True, implication_supported=True,
            context_preserved=True, role_verified=True,
            voluntary_agency_assessed=False, authority_scope_verified=True,
        ))
        self.assertIn(Action.CLARIFY_ROLE_AND_AGENCY, result.actions)

    def test_downstream_reuse_is_traced(self):
        result = assess_regime_domain_association(RegimeDomainRecord(downstream_reuse_unchecked=True))
        self.assertIn(Action.TRACE_DOWNSTREAM_REUSE, result.actions)


if __name__ == "__main__":
    unittest.main()
