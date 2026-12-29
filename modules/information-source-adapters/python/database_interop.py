"""Database/storage capability registry and evidence-aware selection. No connections are executed."""
from __future__ import annotations
from dataclasses import dataclass
from enum import Enum
from typing import Iterable
class StorageFamily(str, Enum):
    RELATIONAL="relational_sql"; DOCUMENT="document"; KEY_VALUE="key_value"; WIDE_COLUMN="wide_column"
    PROPERTY_GRAPH="property_graph"; RDF="rdf_triple_quad"; SEARCH="search_index"; TIME_SERIES="time_series"
    OBJECT="object_storage"; WAREHOUSE="analytical_warehouse"; LAKEHOUSE="lakehouse_table"; VECTOR="vector"
    EVENT_LOG="event_log"; FILE="file_embedded"; UNKNOWN="unknown"
@dataclass(frozen=True)
class StorageProfile:
    profile_id:str; family:StorageFamily; technologies:tuple[str,...]; capabilities:frozenset[str]
    strengths:tuple[str,...]=(); limitations:tuple[str,...]=()
@dataclass(frozen=True)
class BackendEvidence:
    technology:str; evidence_type:str; source:str; observed_at:str; confidence:str; notes:str=""
@dataclass(frozen=True)
class BackendIdentification:
    technology:str|None; status:str; evidence:tuple[BackendEvidence,...]; rationale:str
def identify_backend(evidence:Iterable[BackendEvidence])->BackendIdentification:
    items=tuple(evidence)
    strong=[e for e in items if e.confidence=="HIGH" and e.evidence_type in {"official_declaration","authenticated_server_handshake","verified_connection_metadata"}]
    names={e.technology for e in strong}
    if len(names)==1: return BackendIdentification(next(iter(names)),"IDENTIFIED",items,"one direct high-confidence technology assertion")
    if len(names)>1: return BackendIdentification(None,"CONFLICTING_EVIDENCE",items,"direct evidence identifies multiple technologies")
    return BackendIdentification(None,"UNKNOWN",items,"format, endpoint shape, and indirect hints do not establish backend")
class StorageRegistry:
    def __init__(self,profiles:Iterable[StorageProfile]=()):
        self._profiles={}
        for p in profiles:self.register(p)
    def register(self,profile:StorageProfile):
        if profile.profile_id in self._profiles:raise ValueError("duplicate storage profile")
        self._profiles[profile.profile_id]=profile
    def get(self,profile_id:str):return self._profiles.get(profile_id)
    def recommend(self,required_capabilities:Iterable[str])->tuple[StorageProfile,...]:
        required=frozenset(required_capabilities)
        matches=[p for p in self._profiles.values() if required<=p.capabilities]
        return tuple(sorted(matches,key=lambda p:(len(p.capabilities-required),p.profile_id)))
def validate_read_only_intent(operation:str,*,credential_mode:str,explicit_write_approval:bool=False)->tuple[bool,str]:
    if credential_mode not in {"read_only","read_write","unknown"}:return False,"unknown credential mode"
    if operation.upper() not in {"SELECT","READ","QUERY","DESCRIBE","EXPLAIN"} and not explicit_write_approval:return False,"operation is not classified as read-only"
    if credential_mode!="read_only" and not explicit_write_approval:return False,"read-only credential context is required"
    return True,"preflight passed; host authorization still required"
