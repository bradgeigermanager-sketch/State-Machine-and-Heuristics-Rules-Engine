import unittest
from documentation_basis import *

class DocumentationBasisTests(unittest.TestCase):
    def source(self, **kw):
        d=dict(title_or_description="Policy",stable_identifier="P-1",issuer_or_custodian="Policy office",
          version_or_date="v2",repository_or_location="archive",pinpoint_locator="section 3",
          preserved_copy_location="evidence/P-1",content_integrity_checked=True,authenticity_checked=True,
          authority_checked=True,applicability_checked=True,relevant_content_inspected=True,
          available_at_decision_time=True,considered_at_decision_time=True,contemporaneous_record=True)
        d.update(kw); return SourceReference(**d)
    def test_not_sought(self):
        r=evaluate_documentary_basis(BasisClaim(BasisUse.EXPLICIT_REFERENCE,RetrievalStatus.NOT_SEEKED))
        self.assertEqual(r.status,RetrievalStatus.NOT_SEEKED); self.assertFalse(r.verified)
    def test_no_source_reference(self):
        r=evaluate_documentary_basis(BasisClaim(BasisUse.EXPLICIT_REFERENCE,RetrievalStatus.RETRIEVED_UNVERIFIED))
        self.assertIn("source_reference",r.missing_checks)
    def test_pinpoint_required(self):
        r=evaluate_documentary_basis(BasisClaim(BasisUse.EXPLICIT_REFERENCE,RetrievalStatus.RETRIEVED_UNVERIFIED,self.source(pinpoint_locator="")))
        self.assertIn("pinpoint_locator",r.missing_checks)
    def test_prior_copy_must_be_located(self):
        r=evaluate_documentary_basis(BasisClaim(BasisUse.EXPLICIT_REFERENCE,RetrievalStatus.RETRIEVED_UNVERIFIED,self.source(preserved_copy_location=""),source_is_claimed_previously_obtained=True))
        self.assertIn("previously_obtained_copy_location",r.missing_checks)
    def test_verified_source_and_reliance(self):
        r=evaluate_documentary_basis(BasisClaim(BasisUse.EXPLICIT_REFERENCE,RetrievalStatus.RETRIEVED_UNVERIFIED,self.source()))
        self.assertTrue(r.verified)
    def test_source_existence_not_reliance(self):
        r=evaluate_documentary_basis(BasisClaim(BasisUse.IMPLICIT_RELIANCE,RetrievalStatus.RETRIEVED_UNVERIFIED,self.source(considered_at_decision_time=False)))
        self.assertIn("considered_at_decision_time",r.missing_checks)
    def test_later_reason_not_contemporaneous(self):
        r=evaluate_documentary_basis(BasisClaim(BasisUse.EXPLICIT_REFERENCE,RetrievalStatus.RETRIEVED_UNVERIFIED,self.source(contemporaneous_record=False,later_created_or_recalled=True)))
        self.assertFalse(r.verified)
    def test_bounded_search(self):
        c=BasisClaim(BasisUse.HISTORICAL_EXPLANATION,RetrievalStatus.NOT_LOCATED_IN_SCOPE,sources_searched=("decision log",),retrieval_scope_recorded=True,retrieval_date_recorded=True)
        r=evaluate_documentary_basis(c); self.assertIn("universal nonexistence",r.permitted_conclusion)
    def test_incomplete_search_not_a_negative_result(self):
        c=BasisClaim(BasisUse.HISTORICAL_EXPLANATION,RetrievalStatus.NOT_LOCATED_IN_SCOPE,sources_searched=("email",))
        self.assertEqual(evaluate_documentary_basis(c).status,RetrievalStatus.NOT_ESTABLISHED)
    def test_unavailable_not_concealment(self):
        r=evaluate_documentary_basis(BasisClaim(BasisUse.EXPLICIT_REFERENCE,RetrievalStatus.UNAVAILABLE))
        self.assertIn("do not infer concealment",r.permitted_conclusion)
    def test_conflict_preserved(self):
        self.assertEqual(evaluate_documentary_basis(BasisClaim(BasisUse.EXPLICIT_REFERENCE,RetrievalStatus.CONFLICTED)).status,RetrievalStatus.CONFLICTED)
    def test_independent_basis(self):
        c=BasisClaim(BasisUse.PROSPECTIVE_JUSTIFICATION,RetrievalStatus.NOT_SEEKED,source_dependent=False,independent_basis_available=True)
        self.assertTrue(evaluate_documentary_basis(c).verified)

if __name__ == "__main__": unittest.main()
