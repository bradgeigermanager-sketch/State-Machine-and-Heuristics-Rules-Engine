import unittest
from database_interop import BackendEvidence,StorageFamily,StorageProfile,StorageRegistry,identify_backend,validate_read_only_intent
from schema_discovery import discover_csv_schema,discover_json_schema,unsupported_schema_discovery
from conversion_verification import count_invariant,identifiers_invariant,verify_round_trip
class DatabaseInteropTests(unittest.TestCase):
 def test_unknown_backend_without_direct_evidence(self):
  self.assertEqual(identify_backend([BackendEvidence("PostgreSQL","endpoint_pattern","url","now","HIGH")]).status,"UNKNOWN")
 def test_direct_evidence_identifies_backend(self):
  self.assertEqual(identify_backend([BackendEvidence("PostgreSQL","official_declaration","docs","now","HIGH")]).technology,"PostgreSQL")
 def test_conflicting_evidence_not_forced(self):
  r=identify_backend([BackendEvidence("PostgreSQL","official_declaration","a","now","HIGH"),BackendEvidence("MySQL","verified_connection_metadata","b","now","HIGH")])
  self.assertEqual(r.status,"CONFLICTING_EVIDENCE")
 def test_capability_selection(self):
  reg=StorageRegistry([StorageProfile("sql",StorageFamily.RELATIONAL,("PostgreSQL",),frozenset({"joins","transactions"})),StorageProfile("search",StorageFamily.SEARCH,("OpenSearch",),frozenset({"full_text"}))])
  self.assertEqual([p.profile_id for p in reg.recommend({"joins"})],["sql"])
 def test_read_only_preflight(self):
  self.assertTrue(validate_read_only_intent("SELECT",credential_mode="read_only")[0])
  self.assertFalse(validate_read_only_intent("DELETE",credential_mode="read_only")[0])
  self.assertFalse(validate_read_only_intent("SELECT",credential_mode="unknown")[0])
class SchemaDiscoveryTests(unittest.TestCase):
 def test_json_missing_null_distinguished(self):
  f={x.path:x for x in discover_json_schema('[{"a":null,"b":0},{"b":1}]').fields}
  self.assertEqual(f["a"].null_count,1);self.assertEqual(f["a"].missing_count,1);self.assertEqual(f["b"].missing_count,0)
 def test_csv_empty_not_null(self):
  r=discover_csv_schema("id,note\n1,\n2,ok\n");note=next(x for x in r.fields if x.path=="note")
  self.assertIn("empty_string",note.observed_types);self.assertEqual(note.null_count,0)
 def test_invalid_json(self):self.assertEqual(discover_json_schema("{").status,"INVALID_INPUT")
 def test_unsupported_format(self):self.assertEqual(unsupported_schema_discovery("parquet").status,"UNSUPPORTED_NEEDS_SPECIALIZED_ADAPTER")
class ConversionVerificationTests(unittest.TestCase):
 def test_round_trip(self):
  rows=[{"id":"a","v":1},{"id":"b","v":2}]
  r=verify_round_trip(rows,lambda x:list(x),lambda x:list(x),invariants=(count_invariant,identifiers_invariant))
  self.assertEqual(r.status,"PASSED")
 def test_semantic_mismatch(self):
  r=verify_round_trip([{"id":"a"}],lambda x:x,lambda x:[{"id":"changed"}],invariants=(identifiers_invariant,))
  self.assertEqual(r.status,"NEEDS_REVIEW")
if __name__=="__main__":unittest.main()
