import unittest

from translation_planner import (
    ImplementationStatus, PlanStatus, TechnologyProfile, TranslationRequest,
    TranslationRoute, TranslationPlanningError, plan_translation,
)


def profiles(source_version="16", target_version="3"):
    return (
        TechnologyProfile("postgresql", "database", "relational", source_version, "source-config"),
        TechnologyProfile("sqlite", "database", "embedded-relational", target_version, "target-config"),
    )


def route(**changes):
    values = dict(
        route_id="pg-sqlite-logical-export",
        source_id="postgresql",
        target_id="sqlite",
        implementation_status=ImplementationStatus.IMPLEMENTED,
        preserves=frozenset({"selected_rows", "primary_keys"}),
        loses=frozenset({"stored_procedures"}),
        unknown=frozenset({"acl_permissions", "transaction_history"}),
        assumptions=(),
        prerequisites=(),
        evidence_refs=("docs:mapping-review-v1",),
        tested_dimensions=frozenset({"schema", "semantic"}),
        tested_operations=(),
    )
    values.update(changes)
    return TranslationRoute(**values)


def request(required=frozenset({"selected_rows", "primary_keys"}),
            dimensions=frozenset({"schema", "semantic"}), **changes):
    source, target = profiles()
    values = dict(source=source, target=target, purpose="approved migration assessment",
                  scope="selected application tables in snapshot S1",
                  required_properties=required, required_dimensions=dimensions)
    values.update(changes)
    return TranslationRequest(**values)


class TranslationPlannerTests(unittest.TestCase):
    def test_declared_route_can_be_ready_but_never_executes(self):
        plan = plan_translation(request(), [route()])
        self.assertEqual(plan.status, PlanStatus.READY)
        self.assertFalse(plan.execution_performed)

    def test_no_route_is_blocked(self):
        plan = plan_translation(request(), [])
        self.assertEqual(plan.status, PlanStatus.BLOCKED)
        self.assertIsNone(plan.route_id)

    def test_required_lost_property_blocks(self):
        plan = plan_translation(request(frozenset({"selected_rows", "stored_procedures"})), [route()])
        self.assertEqual(plan.status, PlanStatus.BLOCKED)
        self.assertIn("stored_procedures", plan.loss_risks)

    def test_unknown_capability_never_counts_as_preserved(self):
        plan = plan_translation(request(frozenset({"acl_permissions"})), [route()])
        self.assertEqual(plan.status, PlanStatus.NEEDS_EVIDENCE)
        self.assertIn("acl_permissions", plan.unresolved_properties)

    def test_unlisted_property_is_unknown_not_preserved(self):
        plan = plan_translation(request(frozenset({"hard_links"})), [route()])
        self.assertEqual(plan.status, PlanStatus.NEEDS_EVIDENCE)
        self.assertIn("hard_links", plan.unresolved_properties)

    def test_planned_converter_is_not_ready(self):
        planned = route(implementation_status=ImplementationStatus.PLANNED)
        plan = plan_translation(request(), [planned])
        self.assertEqual(plan.status, PlanStatus.NEEDS_EVIDENCE)

    def test_unknown_versions_require_evidence(self):
        source, target = profiles(source_version=None)
        req = request(source=source, target=target)
        plan = plan_translation(req, [route()])
        self.assertEqual(plan.status, PlanStatus.NEEDS_EVIDENCE)

    def test_missing_configuration_is_conditional(self):
        source, target = profiles()
        source = TechnologyProfile(source.technology_id, source.layer, source.family, source.version, None)
        plan = plan_translation(request(source=source, target=target), [route()])
        self.assertEqual(plan.status, PlanStatus.CONDITIONAL)

    def test_operational_claim_requires_named_operations_tested(self):
        req = request(dimensions=frozenset({"operational"}),
                      required_operations=("backup_restore",))
        plan = plan_translation(req, [route()])
        self.assertEqual(plan.status, PlanStatus.NEEDS_EVIDENCE)
        self.assertTrue(any("backup_restore" in reason for reason in plan.reasons))

    def test_test_plan_does_not_promote_between_dimensions(self):
        req = request(dimensions=frozenset({"schema"}))
        plan = plan_translation(req, [route()])
        self.assertEqual([dimension for dimension, _ in plan.test_plan], ["schema"])

    def test_duplicate_direct_routes_require_disambiguation(self):
        with self.assertRaises(TranslationPlanningError):
            plan_translation(request(), [route(), route(route_id="second")])

    def test_required_purpose_and_scope(self):
        with self.assertRaises(TranslationPlanningError):
            request(scope=" ")

    def test_contradictory_capability_declaration_rejected(self):
        with self.assertRaises(TranslationPlanningError):
            route(preserves=frozenset({"x"}), loses=frozenset({"x"}))


if __name__ == "__main__":
    unittest.main()
