import unittest

from third_party_association import (
    Action, AssociationRecord, State, assess_association, assess_subject_attribution,
)


class ThirdPartyAssociationTests(unittest.TestCase):
    def test_third_party_praise_does_not_prove_subject_endorsement(self):
        r = AssociationRecord(
            relationship_exists=True, relationship_scope_verified=True,
            relationship_dates_verified=True, communication_source_verified=True,
            communicator_identified=True, association_framing_accurate=True,
            context_and_qualifications_preserved=True,
        )
        result = assess_subject_attribution(r)
        self.assertEqual(result.state, State.UNKNOWN)
        self.assertIn("third-party praise does not establish subject merit, endorsement, or achievement",
                      result.non_entailments)

    def test_negative_association_does_not_prove_guilt(self):
        result = assess_association(AssociationRecord())
        self.assertIn("third-party criticism does not establish subject guilt, agreement, or culpability",
                      result.non_entailments)

    def test_misleading_framing_requires_correction(self):
        result = assess_association(AssociationRecord(
            relationship_exists=True, relationship_scope_verified=True,
            relationship_dates_verified=True, communication_source_verified=True,
            communicator_identified=True, association_framing_accurate=False,
            context_and_qualifications_preserved=False,
        ))
        self.assertEqual(result.state, State.SUPPORTED)
        self.assertIn(Action.CORRECT_OR_QUALIFY_FRAMING, result.actions)

    def test_proximity_is_not_participation(self):
        result = assess_subject_attribution(AssociationRecord(
            association_type="proximity",
            subject_created_or_commissioned=False,
            subject_authorized_or_approved=False,
            subject_adopted_or_repeated=False,
            subject_participation_in_underlying_matter=False,
        ))
        self.assertEqual(result.state, State.REFUTED)
        self.assertIn("association does not establish participation or causation",
                      result.non_entailments)

    def test_disproven_relationship_requires_correction(self):
        result = assess_association(AssociationRecord(
            relationship_exists=False, relationship_scope_verified=True,
            relationship_dates_verified=True, communication_source_verified=True,
            communicator_identified=True, association_framing_accurate=True,
            context_and_qualifications_preserved=True,
        ))
        self.assertEqual(result.state, State.SUPPORTED)
        self.assertIn(Action.CORRECT_OR_QUALIFY_FRAMING, result.actions)

    def test_material_conflict_requires_review(self):
        result = assess_association(AssociationRecord(material_conflict=True))
        self.assertEqual(result.state, State.CONFLICTED)
        self.assertIn(Action.INDEPENDENT_REVIEW, result.actions)

    def test_positive_and_negative_association_use_same_unknown_guardrail(self):
        positive = assess_association(AssociationRecord(association_type="charitable cause"))
        negative = assess_association(AssociationRecord(association_type="controversial organization"))
        self.assertEqual(positive.state, State.UNKNOWN)
        self.assertEqual(negative.state, State.UNKNOWN)

    def test_communicator_intent_not_transferred_to_subject(self):
        result = assess_subject_attribution(AssociationRecord(
            subject_created_or_commissioned=False,
            subject_authorized_or_approved=False,
            subject_adopted_or_repeated=False,
            subject_participation_in_underlying_matter=False,
        ))
        self.assertIn("a communicator's intent is not automatically the subject's intent",
                      result.non_entailments)


if __name__ == "__main__":
    unittest.main()
