import tempfile, unittest
from pathlib import Path
from scripts.build_portal_catalog import build_catalog

class PortalCatalogTests(unittest.TestCase):
 def test_commit_pinned_categorized_entry(self):
  with tempfile.TemporaryDirectory() as tmp:
   root=Path(tmp);folder=root/"workflow-generator/templates";folder.mkdir(parents=True)
   (folder/"workflow.yaml").write_text("name: example\n",encoding="utf-8")
   data=build_catalog(root,"owner/repo","a"*40)
   self.assertEqual(data["resource_count"],1)
   item=data["items"][0]
   self.assertEqual(item["category"],"Workflow templates")
   self.assertIn("/"+"a"*40+"/workflow-generator/templates/workflow.yaml",item["source_url"])
 def test_absent_collections_are_empty(self):
  with tempfile.TemporaryDirectory() as tmp:
   self.assertEqual(build_catalog(Path(tmp),"owner/repo","b"*40)["items"],[])
 def test_invalid_sha_rejected(self):
  with tempfile.TemporaryDirectory() as tmp:
   with self.assertRaises(ValueError): build_catalog(Path(tmp),"owner/repo","invalid")
if __name__=="__main__": unittest.main()
