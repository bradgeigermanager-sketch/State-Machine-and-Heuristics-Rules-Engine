import unittest

from obstacle_liability import (
    Action, LiabilityBasis, ObstacleRecord, Origin, OriginEvidence, State,
    assess_obstacle, assess_obstacle_liability, classify_origin,
)


class ObstacleLiabilityTests(unittest.TestCase):
    def complete(self, **changes):
        values = dict(
            obstacle_identified=True, legitimate_activity_impeded=True,
            effect_and_duration_evidenced=True, creator_or_maintainer_attributed=True,
            causal_contribution_supported=True, authorized_purpose_verified=True,
            necessary_and_proportionate=True, less_restrictive_alternative_exists=False,
            review_and_exit_route_exists=True, notice_given_to_controller=False,
            controller_has_authority_and_capacity=None,
            duty_to_remove_or_mitigate_established=None,
            reasonable_opportunity_to_act=None, safe_mitigation_available=None,
            mitigation_taken=None)
        values.update(changes)
        return ObstacleRecord(**values)

    def test_deliberate_obstruction_requires_intent_evidence(self):
        self.assertEqual(classify_origin(OriginEvidence(intent_to_impede_legitimate_activity=True)),
                         (State.SUPPORTED, Origin.DELIBERATE_OBSTRUCTION))

    def test_notice_and_continued_maintenance_are_separate(self):
        status, origin = classify_origin(OriginEvidence(
            knowledge_of_impeding_effect=True, continued_maintenance_after_notice=True))
        self.assertEqual((status, origin), (State.SUPPORTED, Origin.KNOWING_MAINTENANCE))

    def test_accidental_origin_does_not_resolve_later_maintenance(self):
        status, origin = classify_origin(OriginEvidence(accidental_origin_supported=True))
        self.assertEqual((status, origin), (State.SUPPORTED, Origin.ACCIDENTAL_INTERFERENCE))

    def test_systemic_contribution_can_be_distributed(self):
        self.assertEqual(classify_origin(OriginEvidence(system_contributions_supported=True))[1],
                         Origin.SYSTEMIC_OR_DISTRIBUTED)

    def test_unjustified_obstacle_removed(self):
        a = assess_obstacle(self.complete(authorized_purpose_verified=False))
        self.assertEqual((a.state, a.action), (State.SUPPORTED, Action.REMOVE))

    def test_disproportionate_obstacle_redesigned(self):
        a = assess_obstacle(self.complete(necessary_and_proportionate=False))
        self.assertEqual(a.action, Action.REDESIGN)

    def test_less_restrictive_alternative(self):
        a = assess_obstacle(self.complete(less_restrictive_alternative_exists=True))
        self.assertEqual(a.action, Action.PROVIDE_ACCESSIBLE_ALTERNATIVE)

    def test_no_creator_attribution_means_unknown(self):
        a = assess_obstacle(self.complete(creator_or_maintainer_attributed=None))
        self.assertEqual(a.state, State.UNKNOWN)

    def test_no_causal_contribution_does_not_assign_actor(self):
        a = assess_obstacle(self.complete(causal_contribution_supported=False))
        self.assertEqual(a.action, Action.NO_OBSTACLE_ATTRIBUTED)

    def test_expired_basis_prompts_suspension_or_narrowing(self):
        a = assess_obstacle(self.complete(barrier_basis_expired_or_changed=True))
        self.assertEqual(a.action, Action.SUSPEND_OR_NARROW)

    def test_duty_without_capacity_does_not_impute_failure(self):
        a = assess_obstacle(self.complete(
            notice_given_to_controller=True, duty_to_remove_or_mitigate_established=True,
            controller_has_authority_and_capacity=False))
        self.assertEqual(a.state, State.UNKNOWN)

    def test_notice_duty_capacity_opportunity_and_mitigation(self):
        a = assess_obstacle(self.complete(
            notice_given_to_controller=True, duty_to_remove_or_mitigate_established=True,
            controller_has_authority_and_capacity=True, reasonable_opportunity_to_act=True,
            safe_mitigation_available=True, mitigation_taken=False))
        self.assertEqual((a.state, a.action), (State.SUPPORTED, Action.REMOVE))

    def test_obstacle_alone_does_not_establish_legal_liability(self):
        a = assess_obstacle_liability(LiabilityBasis())
        self.assertEqual(a.state, State.UNKNOWN)

    def test_liability_requires_jurisdiction_and_elements(self):
        a = assess_obstacle_liability(LiabilityBasis(
            jurisdiction_and_effective_rule_verified=True))
        self.assertEqual(a.state, State.UNKNOWN)

    def test_complete_elements_refer_to_qualified_review(self):
        a = assess_obstacle_liability(LiabilityBasis(
            jurisdiction_and_effective_rule_verified=True,
            recognized_duty_or_cause_of_action=True,
            protected_interest_and_elements_defined=True,
            actor_attribution_supported=True, conduct_or_omission_supported=True,
            causation_supported=True, legally_recognized_loss_or_interference_supported=True,
            defenses_and_exceptions_reviewed=True, procedure_and_burden_satisfied=True,
            competent_authority=True))
        self.assertEqual(a.state, State.SUPPORTED)
        self.assertEqual(a.action, Action.ESCALATE)

    def test_conflicts_preserved(self):
        a = assess_obstacle(self.complete(material_conflict=True))
        self.assertEqual(a.state, State.CONFLICTED)


if __name__ == "__main__":
    unittest.main()
