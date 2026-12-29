import unittest
from storage_encoding import StorageDescriptor, EvidenceGrade, validate_storage_stack, StorageValidationError

class StorageEncodingTests(unittest.TestCase):
 def test_distinct_layer_units_are_valid(self):
  stack=[
   StorageDescriptor("database","PostgreSQL",unit_name="database_page",unit_bytes=8192),
   StorageDescriptor("filesystem","ext4",unit_name="allocation_block",unit_bytes=4096),
   StorageDescriptor("block_device","NVMe",unit_name="logical_sector",unit_bytes=512,logical_sector_bytes=512,physical_sector_bytes=4096),
  ]
  self.assertEqual(validate_storage_stack(stack),())
 def test_logical_sector_does_not_need_physical_value(self):
  d=StorageDescriptor("block_device","virtual disk",logical_sector_bytes=512,evidence_grade=EvidenceGrade.UNKNOWN)
  self.assertEqual(validate_storage_stack([d]),())
 def test_inferred_requires_assumptions(self):
  with self.assertRaises(StorageValidationError):
   StorageDescriptor("block_device","device",logical_sector_bytes=512,evidence_grade=EvidenceGrade.INFERRED)
 def test_direct_observation_requires_evidence(self):
  with self.assertRaises(StorageValidationError):
   StorageDescriptor("filesystem","ext4",evidence_grade=EvidenceGrade.DIRECT_OBSERVATION)
 def test_sector_unit_cannot_be_database_page(self):
  with self.assertRaises(StorageValidationError):
   StorageDescriptor("database","engine",unit_name="logical_sector",unit_bytes=512)
 def test_4kn_consistency(self):
  self.assertEqual(validate_storage_stack([StorageDescriptor("block_device","4Kn",logical_sector_bytes=4096,physical_sector_bytes=4096)]),())
  with self.assertRaises(StorageValidationError):
   validate_storage_stack([StorageDescriptor("block_device","bad",logical_sector_bytes=4096,physical_sector_bytes=512)])
 def test_layer_order(self):
  with self.assertRaises(StorageValidationError):
   validate_storage_stack([StorageDescriptor("filesystem","ext4"),StorageDescriptor("database","db")])
 def test_unknown_layer(self):
  with self.assertRaises(StorageValidationError):
   StorageDescriptor("diskish","x")
if __name__=="__main__":unittest.main()
