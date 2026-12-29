import os,tempfile,unittest
from workflow_registry import RegistryError,WorkflowDefinition,WorkflowRegistry
from review_accountability import ReviewAccountability
NOW="2026-01-01T12:00:00Z"; LATER="2026-01-01T12:10:00Z"; DUE="2026-01-01T13:00:00Z"
class ReviewAccountabilityTests(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory(); self.registry=WorkflowRegistry(os.path.join(self.tmp.name,"r.sqlite"))
  d=WorkflowDefinition("review.test","1.0","OPEN",("OPEN",),()); self.registry.register_definition(d,NOW)
  self.registry.create_instance("wf","review.test","1.0","scope","creator",NOW)
  self.review=ReviewAccountability(self.registry)
  self.review.open_review("wf","r1","open1","coordinator",NOW,"subject:1",("reviewer:a","reviewer:b"),("backup:c",),2,DUE,"verifier:z",(("reviewer","approver"),),("source:1",))
 def tearDown(self): self.tmp.cleanup()
 def ack_review(self,who,suffix):
  self.review.acknowledge("wf","r1","ack:"+suffix,who,NOW)
  self.review.record_review("wf","r1","review:"+suffix,who,LATER,"ACCEPT",("artifact:"+suffix,),("reviewer",))
 def test_ack_is_separate_from_review(self):
  self.assertEqual("IN_REVIEW",self.review.status("wf","r1",NOW)["state"])
  with self.assertRaises(RegistryError): self.review.record_review("wf","r1","x","reviewer:a",LATER,"ACCEPT",("a",),("reviewer",))
 def test_unassigned_actor_cannot_ack(self):
  with self.assertRaises(RegistryError): self.review.acknowledge("wf","r1","x","outsider",NOW)
 def test_backup_reassignment(self):
  self.review.reassign("wf","r1","reassign","coordinator",LATER,"reviewer:a","backup:c","absence:1")
  self.review.acknowledge("wf","r1","ack","backup:c",LATER)
  self.review.record_review("wf","r1","review","backup:c",LATER,"ACCEPT",("artifact",),("reviewer",))
 def test_backup_cannot_acknowledge_before_reassignment(self):
  with self.assertRaises(RegistryError): self.review.acknowledge("wf","r1","ack-backup","backup:c",NOW)
 def test_only_declared_backup_can_replace(self):
  with self.assertRaises(RegistryError): self.review.reassign("wf","r1","x","coord",LATER,"reviewer:a","outsider","reason")
 def test_role_separation(self):
  self.review.acknowledge("wf","r1","ack","reviewer:a",NOW)
  with self.assertRaises(RegistryError): self.review.record_review("wf","r1","review","reviewer:a",LATER,"ACCEPT",("a",),("reviewer","approver"))
 def test_independent_verification(self):
  self.ack_review("reviewer:a","a"); self.ack_review("reviewer:b","b")
  self.assertEqual("AWAITING_INDEPENDENT_VERIFICATION",self.review.status("wf","r1",LATER)["state"])
  with self.assertRaises(RegistryError): self.review.verify_independently("wf","r1","v","reviewer:a",LATER,"VERIFIED",("check",))
  self.review.verify_independently("wf","r1","v","verifier:z",LATER,"VERIFIED",("check",))
  self.assertEqual("INDEPENDENTLY_VERIFIED",self.review.status("wf","r1",LATER)["state"])
 def test_open_dispute_blocks_verification(self):
  self.ack_review("reviewer:a","a"); self.ack_review("reviewer:b","b")
  self.review.open_dispute("wf","r1","d","dispute","reviewer:a",LATER,"conflict:1",("reviewer:a","reviewer:b"))
  with self.assertRaises(RegistryError): self.review.verify_independently("wf","r1","v","verifier:z",LATER,"VERIFIED",("check",))
  self.review.resolve_dispute("wf","r1","d","resolve","resolver",LATER,"resolution:1")
  self.review.verify_independently("wf","r1","v","verifier:z",LATER,"INCONCLUSIVE",("check",))
 def test_extension_requires_distinct_approver(self):
  with self.assertRaises(RegistryError): self.review.extend_deadline("wf","r1","x","coord",NOW,"2026-01-01T14:00:00Z","reason","coord")
  self.review.extend_deadline("wf","r1","x","coord",NOW,"2026-01-01T14:00:00Z","reason:1","approver")
 def test_unavailable_is_not_completion(self):
  self.review.mark_unavailable("wf","r1","u","reviewer:a",NOW,"absence:1")
  self.assertEqual(0,self.review.status("wf","r1",NOW)["recorded_review_count"])
 def test_hash_chain(self):
  self.ack_review("reviewer:a","a"); self.assertTrue(self.registry.verify_event_chain("wf"))
if __name__=="__main__": unittest.main()
