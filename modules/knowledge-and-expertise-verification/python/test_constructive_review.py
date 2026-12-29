import unittest
from constructive_review import ReviewRecord, State, Recommendation, evaluate_review


def complete(**overrides):
    values = dict(review_purpose_recorded=True, goal_basis_identified=True,
        goal_legitimacy_reviewed=True, specific_question_or_trigger=True,
        evidence_or_change_relevant=True, prior_work_reviewed=True,
        reverification_still_needed=True, additional_perspectives_considered=True,
        method_proportionate=True, reviewer_competent=True, authority_or_permission=True,
        fair_response_opportunity=True, burdens_assessed=True,
        expected_benefit_recorded=True, closure_criteria_defined=True)
    values.update(overrides)
    return ReviewRecord(**values)


class ConstructiveReviewTests(unittest.TestCase):
    def test_fair_proportionate_review_can_be_constructive_support(self):
        self.assertEqual(evaluate_review(complete()).constructive_support, State.SUPPORTED)

    def test_disagreement_alone_is_not_hostility(self):
        result = evaluate_review(complete())
        self.assertIn("challenge or disagreement alone does not establish aggression, disloyalty, or suppression",
                      result.prohibited_inferences)

    def test_claimed_good_intent_is_not_enough(self):
        r = ReviewRecord(review_purpose_recorded=True)
        self.assertEqual(evaluate_review(r).constructive_support, State.UNKNOWN)

    def test_missing_trigger_requires_clarification(self):
        self.assertEqual(evaluate_review(complete(specific_question_or_trigger=False)).recommendation,
                         Recommendation.CLARIFY)

    def test_relevant_change_supports_reverification(self):
        self.assertEqual(evaluate_review(complete(evidence_or_change_relevant=True)).recommendation,
                         Recommendation.PROCEED)

    def test_prior_verification_reused_when_no_longer_needed(self):
        r = complete(reverification_still_needed=False)
        result = evaluate_review(r)
        self.assertEqual(result.recommendation, Recommendation.REUSE_PRIOR_VERIFICATION)

    def test_prior_work_must_be_reviewed(self):
        self.assertEqual(evaluate_review(complete(prior_work_reviewed=False)).constructive_support,
                         State.UNKNOWN)

    def test_legitimacy_and_constraints_are_separate(self):
        self.assertEqual(evaluate_review(complete(goal_legitimacy_reviewed=False)).constructive_support,
                         State.UNKNOWN)

    def test_fair_response_is_required(self):
        self.assertEqual(evaluate_review(complete(fair_response_opportunity=False)).constructive_support,
                         State.UNKNOWN)

    def test_proportionality_is_required(self):
        self.assertEqual(evaluate_review(complete(method_proportionate=False)).constructive_support,
                         State.UNKNOWN)

    def test_unauthorized_interference_is_not_support(self):
        result = evaluate_review(complete(unauthorized_interference=True))
        self.assertEqual(result.constructive_support, State.REFUTED)
        self.assertEqual(result.recommendation, Recommendation.STOP_OR_ESCALATE)

    def test_retaliation_is_not_constructive_review(self):
        self.assertEqual(evaluate_review(complete(coercion_or_retaliation_evidence=True)).constructive_support,
                         State.REFUTED)

    def test_suppression_is_not_constructive_review(self):
        self.assertEqual(evaluate_review(complete(systematic_suppression_evidence=True)).constructive_support,
                         State.REFUTED)

    def test_conflicting_evidence_remains_conflicted(self):
        self.assertEqual(evaluate_review(complete(conflicts=True)).constructive_support, State.CONFLICTED)

    def test_leadership_preference_does_not_define_all_goals(self):
        self.assertIn("organizational position or leadership preference alone does not establish the whole legitimate goal hierarchy",
                      evaluate_review(complete()).prohibited_inferences)


if __name__ == "__main__":
    unittest.main()
