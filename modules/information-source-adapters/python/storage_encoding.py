"""Evidence-aware storage descriptors. No raw-device access is performed."""
from dataclasses import dataclass
from enum import Enum

class EvidenceGrade(str,Enum):
 DIRECT_OBSERVATION="DIRECT_OBSERVATION"
 DOCUMENTED_CONFIGURATION="DOCUMENTED_CONFIGURATION"
 DECLARED_BY_PROVIDER="DECLARED_BY_PROVIDER"
 INFERRED="INFERRED"
 UNKNOWN="UNKNOWN"
 CONFLICTING="CONFLICTING"

LAYERS={"semantic","serialization","database","filesystem","block_device","media","transport","memory"}
ALLOWED_UNITS={
 "block_device":{"logical_sector","physical_sector","logical_block"},
 "filesystem":{"allocation_block","cluster","extent"},
 "database":{"database_page","database_extent","segment"},
 "memory":{"memory_page","cache_line"},
 "media":{"nand_page","erase_block","magnetic_sector","optical_block"},
}
class StorageValidationError(ValueError): pass

@dataclass(frozen=True)
class StorageDescriptor:
 layer:str
 technology:str
 unit_name:str|None=None
 unit_bytes:int|None=None
 logical_sector_bytes:int|None=None
 physical_sector_bytes:int|None=None
 evidence_grade:EvidenceGrade=EvidenceGrade.UNKNOWN
 assumptions:tuple[str,...]=()
 evidence_ref:str|None=None
 observed_at:str|None=None
 implementation_version:str|None=None
 features:tuple[str,...]=()
 limitations:tuple[str,...]=()
 def __post_init__(self):
  if self.layer not in LAYERS: raise StorageValidationError(f"unknown layer: {self.layer}")
  if not self.technology.strip(): raise StorageValidationError("technology is required")
  for name,value in (("unit_bytes",self.unit_bytes),("logical_sector_bytes",self.logical_sector_bytes),("physical_sector_bytes",self.physical_sector_bytes)):
   if value is not None and value<=0: raise StorageValidationError(f"{name} must be positive")
  if self.unit_name and self.layer in ALLOWED_UNITS and self.unit_name not in ALLOWED_UNITS[self.layer]:
   raise StorageValidationError(f"{self.unit_name} is not a declared unit for layer {self.layer}")
  if self.evidence_grade==EvidenceGrade.INFERRED and not self.assumptions:
   raise StorageValidationError("inferred values require explicit assumptions")
  if self.evidence_grade in {EvidenceGrade.DIRECT_OBSERVATION,EvidenceGrade.DOCUMENTED_CONFIGURATION} and not self.evidence_ref:
   raise StorageValidationError("direct/documented evidence requires evidence_ref")

def validate_storage_stack(stack):
 order={name:i for i,name in enumerate(["semantic","serialization","database","filesystem","block_device","media","transport","memory"])}
 layers=[d.layer for d in stack]
 if len(layers)!=len(set(layers)): raise StorageValidationError("one descriptor per layer; model alternatives as separate observations")
 if layers!=sorted(layers,key=lambda x:order[x]): raise StorageValidationError("descriptors must be in canonical layer order")
 for d in stack:
  if d.layer=="block_device" and d.logical_sector_bytes and d.physical_sector_bytes:
   if d.logical_sector_bytes==4096 and d.physical_sector_bytes==512:
    raise StorageValidationError("invalid 4Kn profile: physical sector cannot be smaller than logical sector")
 return ()
