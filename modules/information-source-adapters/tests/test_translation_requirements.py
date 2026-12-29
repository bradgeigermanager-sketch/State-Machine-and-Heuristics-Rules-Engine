import unittest

from translation_requirements import (
    Requirement, RequirementCompilationError, RequirementKind,
    compile_requirements,
)


class TranslationRequirementTests(unittest.TestCase):
    def test_byte_and_schema_tests_derive_from_properties(self):
        compiled = compile_requirements((
            Requirement("r1", RequirementKind.PRESERVE, "exact_bytes", "preserve file bytes"),
            Requirement("r2", RequirementKind.PRESERVE, "data_types", "preserve typed values"),
        ))
        self.assertEqual(compiled.required_dimensions, frozenset({"byte", "schema", "semantic"}))
        self.assertTrue(compiled.ready_for_assessment)

    def test_operations_generate_only_named_tests(self):
        compiled = compile_requirements((
            Requirement("r1", RequirementKind.OPERATION, "backup_restore", "restore must work"),
        ))
        self.assertEqual(compiled.required_operations, ("backup_restore",))
        self.assertEqual(compiled.test_plan, (("operational", ("test_backup_restore",)),))

    def test_physical_identity_is_separate_dimension(self):
        compiled = compile_requirements((
            Requirement("r1", RequirementKind.PHYSICAL_IDENTITY,
                        "physical_identity", "same physical media must be retained"),
        ))
        self.assertEqual(compiled.required_dimensions, frozenset({"physical"}))

    def test_unmapped_requirement_blocks_assessment_readiness(self):
        compiled = compile_requirements((
            Requirement("r1", RequirementKind.PRESERVE, "custom_domain_property",
                        "preserve domain-specific property"),
        ))
        self.assertFalse(compiled.ready_for_assessment)
        self.assertEqual(compiled.unresolved_requirement_ids, ("r1",))
        self.assertNotIn("custom_domain_property", compiled.required_properties)

    def test_explicit_dimension_can_classify_custom_property(self):
        compiled = compile_requirements((
            Requirement("r1", RequirementKind.PRESERVE, "custom_domain_property",
                        "preserve domain-specific property", frozenset({"semantic"})),
        ))
        self.assertTrue(compiled.ready_for_assessment)
        self.assertEqual(compiled.required_dimensions, frozenset({"semantic"}))

    def test_unknown_operation_requires_classification(self):
        compiled = compile_requirements((
            Requirement("r1", RequirementKind.OPERATION, "custom_operation",
                        "custom operation must work"),
        ))
        self.assertFalse(compiled.ready_for_assessment)

    def test_duplicate_requirement_ids_rejected(self):
        req = Requirement("r1", RequirementKind.PRESERVE, "exact_bytes", "preserve bytes")
        with self.assertRaises(RequirementCompilationError):
            compile_requirements((req, req))

    def test_empty_requirement_set_rejected(self):
        with self.assertRaises(RequirementCompilationError):
            compile_requirements(())


if __name__ == "__main__":
    unittest.main()
