import unittest
from source_acquisition import *

class SourceAcquisitionTests(unittest.TestCase):
    def artifact(self, **kw):
        d=dict(source_id="SRC-1",version="v2",content_hash="abc",verified=True,
          verification_scope=("identity","integrity","provenance"),
          covered_segments=("p1","p2","appendix"),authorized_purposes=("review",),
          current=True,artifact_kind=ArtifactKind.ORIGINAL,limitations_recorded=True)
        d.update(kw); return ExistingArtifact(**d)
    def request(self, **kw):
        d=dict(source_id="SRC-1",version="v2",purpose="review",required_segments=("p1","p2"))
        d.update(kw); return AcquisitionRequest(**d)
    def test_no_existing_source_retrieve(self):
        self.assertEqual(evaluate_acquisition(self.request()).action,"RETRIEVE_AND_VERIFY")
    def test_reuse_matching_verified_source(self):
        self.assertEqual(evaluate_acquisition(self.request(existing=self.artifact())).action,"REUSE_EXISTING")
    def test_wrong_version_not_reused(self):
        self.assertFalse(evaluate_acquisition(self.request(existing=self.artifact(version="v1"))).reusable)
    def test_unverified_existing_checked_before_duplicate(self):
        self.assertEqual(evaluate_acquisition(self.request(existing=self.artifact(verified=False))).action,"VERIFY_EXISTING_FIRST")
    def test_purpose_authorization_required(self):
        self.assertEqual(evaluate_acquisition(self.request(existing=self.artifact(authorized_purposes=("archive",)))).action,"OBTAIN_PURPOSE_AUTHORIZATION")
    def test_only_missing_segments_retrieved(self):
        r=evaluate_acquisition(self.request(required_segments=("p1","p2","p3"),existing=self.artifact()))
        self.assertEqual(r.action,"ACQUIRE_MISSING_SEGMENTS"); self.assertEqual(r.missing_segments,("p3",))
    def test_access_denied(self):
        self.assertEqual(evaluate_acquisition(self.request(access_authorized=False)).action,"DENY_ACCESS")
    def test_copy_restriction_respected(self):
        self.assertEqual(evaluate_acquisition(self.request(copying_permitted=False)).action,"RETRIEVE_WITHOUT_COPY")
    def test_derivative_requires_source_mapping(self):
        a=self.artifact(artifact_kind=ArtifactKind.EXTRACTED_TEXT,source_locator_map_present=False)
        self.assertEqual(evaluate_acquisition(self.request(existing=a)).action,"RESTORE_SOURCE_MAPPING")
    def test_limitations_must_be_recorded(self):
        self.assertEqual(evaluate_acquisition(self.request(existing=self.artifact(limitations_recorded=False))).action,"RECORD_LIMITATIONS")
    def test_stale_source_requires_currency_check(self):
        self.assertEqual(evaluate_acquisition(self.request(existing=self.artifact(current=False))).action,"CHECK_CURRENCY")
    def test_do_not_repeat_complete_work(self):
        self.assertTrue(evaluate_acquisition(self.request(existing=self.artifact())).reusable)

if __name__ == "__main__": unittest.main()
