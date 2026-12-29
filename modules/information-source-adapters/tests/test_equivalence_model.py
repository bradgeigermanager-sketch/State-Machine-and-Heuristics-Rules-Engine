import unittest
from equivalence_model import (
    EquivalenceKind as K, ClaimStatus as S, EquivalenceClaim as C,
    TranslationRecord, EquivalenceValidationError, assess_claim_set,
    can_assert_all_dimensions,
)

class EquivalenceModelTests(unittest.TestCase):
    def test_semantic_proof_does_not_prove_byte_identity(self):
        semantic = C(K.SEMANTIC, S.PROVEN, "customer records", "field-level comparison",
                     evidence_refs=("test:semantic",), preserved_properties=("meaning",))
        self.assertFalse(can_assert_all_dimensions([semantic]))

    def test_byte_proof_requires_digest_match(self):
        with self.assertRaises(EquivalenceValidationError):
            C(K.BYTE, S.PROVEN, "file", "hash comparison",
              evidence_refs=("test:hash",))

    def test_byte_proof_accepts_digest_match(self):
        claim = C(K.BYTE, S.PROVEN, "file", "SHA-256 comparison",
                  evidence_refs=("test:hash",),
                  preserved_properties=("cryptographic_digest_match",))
        self.assertEqual(assess_claim_set([claim]), (claim,))

    def test_physical_proof_requires_same_identity_and_scope(self):
        with self.assertRaises(EquivalenceValidationError):
            C(K.PHYSICAL, S.PROVEN, "disk", "device query",
              evidence_refs=("test:device",))

    def test_operational_proof_requires_tested_operations(self):
        with self.assertRaises(EquivalenceValidationError):
            C(K.OPERATIONAL, S.PROVEN, "database", "integration tests",
              evidence_refs=("test:ops",))

    def test_conditional_claim_requires_assumptions(self):
        with self.assertRaises(EquivalenceValidationError):
            C(K.SCHEMA, S.CONDITIONAL, "table", "mapping review")

    def test_duplicate_dimension_is_rejected(self):
        claim = C(K.SCHEMA, S.NOT_ESTABLISHED, "table", "no comparison")
        with self.assertRaises(EquivalenceValidationError):
            assess_claim_set([claim, claim])

    def test_lossy_translation_may_declare_omissions(self):
        record = TranslationRecord("database", "serialization", "csv-export", "1",
                                   "lossy", omitted_properties=("indexes", "transactions"))
        self.assertEqual(record.reversibility, "lossy")

    def test_bijective_translation_cannot_omit_properties(self):
        with self.assertRaises(EquivalenceValidationError):
            TranslationRecord("serialization", "serialization", "copy", "1",
                              "bijective", omitted_properties=("permissions",))

    def test_all_dimensions_are_independent_and_required(self):
        claims = []
        for kind in K:
            props = ()
            ops = ("read", "write") if kind == K.OPERATIONAL else ()
            if kind == K.BYTE:
                props = ("cryptographic_digest_match",)
            if kind == K.PHYSICAL:
                props = ("same_physical_scope_and_identity",)
            claims.append(C(kind, S.PROVEN, "explicit test scope", "test method",
                            evidence_refs=("test:evidence",), preserved_properties=props,
                            tested_operations=ops))
        self.assertTrue(can_assert_all_dimensions(claims))

if __name__ == "__main__":
    unittest.main()
