import unittest
from conversion_registry import ConverterRegistry,ConverterSpec,ConverterStatus
from schema_interop import ConversionClass

class ConverterPlanningTests(unittest.TestCase):
 def spec(self,cid,source,target,kind=ConversionClass.LOSSLESS,status=ConverterStatus.READY,preserves=("identity",)):
  return ConverterSpec(cid,source,target,status,kind,frozenset(preserves),implementation_ref=("test://"+cid if status==ConverterStatus.READY else None))
 def test_ready_converter_requires_implementation_reference(self):
  with self.assertRaises(ValueError):
   ConverterSpec("unbound","json","jsonl",ConverterStatus.READY,ConversionClass.LOSSLESS,frozenset({"identity"}))
 def test_ready_route_found(self):
  r=ConverterRegistry([self.spec("a","json","jsonl")]).plan("json","jsonl",required_semantics={"identity"})
  self.assertEqual(r.converters,("a",))
 def test_planned_converter_not_selected(self):
  r=ConverterRegistry([self.spec("a","json","parquet",status=ConverterStatus.PLANNED)]).plan("json","parquet",required_semantics={"identity"})
  self.assertIsNone(r)
 def test_lossy_route_blocked_by_default(self):
  r=ConverterRegistry([self.spec("a","pdf","txt",ConversionClass.LOSSY)]).plan("pdf","txt",required_semantics={"identity"})
  self.assertIsNone(r)
 def test_required_semantic_loss_blocks_route(self):
  c=ConverterSpec("a","gpkg","csv",ConverterStatus.READY,ConversionClass.LOSSLESS,
                  frozenset({"attributes"}),destroys=frozenset({"geometry"}),implementation_ref="test://a")
  self.assertIsNone(ConverterRegistry([c]).plan("gpkg","csv",required_semantics={"geometry"}))
 def test_route_prefers_lossless_over_conditional(self):
  a=self.spec("conditional","a","c",ConversionClass.CONDITIONALLY_LOSSLESS)
  b=self.spec("lossless","a","b",ConversionClass.LOSSLESS)
  c=self.spec("finish","b","c",ConversionClass.LOSSLESS)
  r=ConverterRegistry([a,b,c]).plan("a","c",required_semantics={"identity"})
  self.assertEqual(r.converters,("lossless","finish"))
if __name__=="__main__":unittest.main()
