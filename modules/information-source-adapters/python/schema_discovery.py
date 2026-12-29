"""Conservative sample-based schema discovery for JSON and CSV."""
from __future__ import annotations
import csv,io,json
from collections import Counter
from dataclasses import dataclass
from decimal import Decimal,InvalidOperation
from typing import Any
@dataclass(frozen=True)
class FieldObservation:
    path:str; observed_types:tuple[str,...]; present_count:int; missing_count:int; null_count:int
    sample_count:int; confidence:str; examples:tuple[str,...]=()
@dataclass(frozen=True)
class DiscoveryReport:
    format_name:str; status:str; sample_count:int; fields:tuple[FieldObservation,...]
    limitations:tuple[str,...]; warnings:tuple[str,...]
def _kind(v:Any)->str:
    if v is None:return "null"
    if isinstance(v,bool):return "boolean"
    if isinstance(v,int):return "integer"
    if isinstance(v,(float,Decimal)):return "number"
    if isinstance(v,str):
        try:
            Decimal(v)
            if v.strip() and any(c in v for c in ".eE"):return "numeric_string"
        except InvalidOperation:pass
        return "string"
    if isinstance(v,list):return "array"
    if isinstance(v,dict):return "object"
    return "unknown"
def _flatten(obj:Any,prefix:str="")->dict[str,Any]:
    out={}
    if isinstance(obj,dict):
        for k,v in obj.items():
            path=f"{prefix}.{k}" if prefix else str(k)
            if isinstance(v,dict):out.update(_flatten(v,path))
            else:out[path]=v
    else:out[prefix or "$"]=obj
    return out
def discover_json_schema(payload:str)->DiscoveryReport:
    try: parsed=json.loads(payload,parse_float=Decimal,parse_int=int)
    except (json.JSONDecodeError,ValueError) as exc:return DiscoveryReport("json","INVALID_INPUT",0,(),("No schema inferred.",),(str(exc),))
    records=parsed if isinstance(parsed,list) else [parsed]
    if not records or not all(isinstance(x,dict) for x in records):
        return DiscoveryReport("json","NEEDS_REVIEW",len(records),(),("Top-level shape is not an object or array of objects.",),("No field schema inferred.",))
    flat=[_flatten(x) for x in records]; paths=sorted(set().union(*(r.keys() for r in flat))); fields=[]
    for path in paths:
        vals=[r[path] for r in flat if path in r]; kinds=Counter(_kind(v) for v in vals)
        confidence="LOW" if len(records)<5 or len([k for k in kinds if k!="null"])>1 else "MEDIUM"
        fields.append(FieldObservation(path,tuple(sorted(kinds)),len(vals),len(records)-len(vals),kinds.get("null",0),len(records),confidence,tuple(repr(v)[:80] for v in vals[:3])))
    warnings=["Sample inference cannot prove requiredness, business meaning, units, or constraints.","Nested arrays and heterogeneous records need review."]
    if len(records)<5:warnings.append("Small sample: low confidence.")
    return DiscoveryReport("json","INFERRED_NEEDS_REVIEW",len(records),tuple(fields),("No authoritative schema URI/version established.",),tuple(warnings))
def discover_csv_schema(payload:str,*,delimiter:str=",")->DiscoveryReport:
    if len(delimiter)!=1:return DiscoveryReport("csv","INVALID_INPUT",0,(),(),("Delimiter must be one character.",))
    try:
        reader=csv.DictReader(io.StringIO(payload),delimiter=delimiter); headers=reader.fieldnames or []; rows=list(reader)
    except csv.Error as exc:return DiscoveryReport("csv","INVALID_INPUT",0,(),(),(str(exc),))
    if not headers or len(headers)!=len(set(headers)) or any(h is None or h=="" for h in headers):
        return DiscoveryReport("csv","NEEDS_REVIEW",len(rows),(),("Header missing, duplicated, or blank.",),("No schema inferred.",))
    fields=[]
    for h in headers:
        vals=[r.get(h) for r in rows]; kinds=Counter("empty_string" if v=="" else _kind(v) for v in vals)
        confidence="LOW" if len(rows)<5 or len([k for k in kinds if k!="empty_string"])>1 else "MEDIUM"
        fields.append(FieldObservation(h,tuple(sorted(kinds)),len(vals),0,0,len(rows),confidence,tuple(repr(v)[:80] for v in vals[:3])))
    warnings=["CSV has no intrinsic type, unit, timezone, null, or semantic-role declarations.","Empty cells remain empty strings, not presumed nulls."]
    if len(rows)<5:warnings.append("Small sample: low confidence.")
    return DiscoveryReport("csv","INFERRED_NEEDS_REVIEW",len(rows),tuple(fields),("Delimiter supplied explicitly; dialect and encoding need review.",),tuple(warnings))
def unsupported_schema_discovery(format_name:str)->DiscoveryReport:
    return DiscoveryReport(format_name,"UNSUPPORTED_NEEDS_SPECIALIZED_ADAPTER",0,(),("No generic parser invoked.",),("Use reviewed format-specific parser; preserve original bytes.",))
