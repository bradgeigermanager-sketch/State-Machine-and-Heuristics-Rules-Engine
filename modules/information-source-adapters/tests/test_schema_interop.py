import unittest
from schema_interop import (
    ConversionClass, ConversionProfile, SchemaDescriptor, SchemaField,
    SchemaRegistry, assess_conversion, compare_schemas, require_conversion_approval,
)


class SchemaRegistryTests(unittest.TestCase):
    def test_versions_immutable(self):
        schema = SchemaDescriptor("records", "1.0", "application/json", (
            SchemaField("id", "string", True, False),))
        registry = SchemaRegistry([schema])
        self.assertIs(registry.get("records", "1.0"), schema)
        with self.assertRaises(ValueError):
            registry.register(schema)

    def test_optional_field_addition(self):
        old = SchemaDescriptor("records", "1.0", "application/json", ())
        new = SchemaDescriptor("records", "1.1", "application/json", (
            SchemaField("label", "string", False),))
        self.assertTrue(compare_schemas(old, new).backward_compatible)

    def test_optional_addition_forward_compatibility_requires_unknown_field_policy(self):
        old = SchemaDescriptor("records", "1.0", "application/json", (), unknown_field_policy="IGNORE")
        new = SchemaDescriptor("records", "1.1", "application/json", (
            SchemaField("label", "string", False),))
        self.assertTrue(compare_schemas(old, new).fully_compatible)

    def test_required_field_addition(self):
        old = SchemaDescriptor("records", "1.0", "application/json", ())
        new = SchemaDescriptor("records", "2.0", "application/json", (
            SchemaField("id", "string", True, False),))
        self.assertFalse(compare_schemas(old, new).backward_compatible)

    def test_unit_change(self):
        old = SchemaDescriptor("measure", "1.0", "application/json", (
            SchemaField("value", "number", unit="m"),))
        new = SchemaDescriptor("measure", "2.0", "application/json", (
            SchemaField("value", "number", unit="ft"),))
        self.assertFalse(compare_schemas(old, new).fully_compatible)


class ConversionTests(unittest.TestCase):
    def profile(self, name, preserves=(), may=(), destroys=(), assumptions=(), supported=True):
        return ConversionProfile(name, "application/example", frozenset(preserves),
                                 frozenset(may), frozenset(destroys), tuple(assumptions), supported)

    def test_lossless(self):
        p = self.profile("p", preserves={"identity", "units"})
        self.assertEqual(assess_conversion(p, p, {"identity", "units"}).conversion_class,
                         ConversionClass.LOSSLESS)

    def test_conditional(self):
        a = self.profile("a", preserves={"identity"}, assumptions=("timezone is UTC",))
        b = self.profile("b", preserves={"identity"})
        self.assertEqual(assess_conversion(a, b, {"identity"}).conversion_class,
                         ConversionClass.CONDITIONALLY_LOSSLESS)

    def test_lossy(self):
        a = self.profile("a", preserves={"geometry"})
        b = self.profile("b", destroys={"geometry"})
        result = assess_conversion(a, b, {"geometry"})
        self.assertEqual(result.conversion_class, ConversionClass.LOSSY)
        self.assertIn("geometry", result.lost)

    def test_unsupported(self):
        result = assess_conversion(self.profile("a"), self.profile("b"), {"named_graphs"})
        self.assertEqual(result.conversion_class, ConversionClass.UNSUPPORTED)

    def test_lossy_not_approved_by_default(self):
        result = assess_conversion(self.profile("a", destroys={"units"}),
                                   self.profile("b"), {"units"})
        allowed = frozenset({ConversionClass.LOSSLESS, ConversionClass.CONDITIONALLY_LOSSLESS})
        self.assertFalse(require_conversion_approval(result, allowed))


if __name__ == "__main__":
    unittest.main()
