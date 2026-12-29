"""Semantic round-trip and conversion invariant verification helpers."""
from __future__ import annotations
from dataclasses import dataclass
from typing import Any,Callable,Iterable
@dataclass(frozen=True)
class InvariantResult:
    invariant:str; passed:bool; detail:str
@dataclass(frozen=True)
class RoundTripReport:
    status:str; source_count:int; returned_count:int; exact_equal:bool; semantic_equal:bool
    invariants:tuple[InvariantResult,...]; warnings:tuple[str,...]
def _count(v:Any)->int:
    if isinstance(v,(list,tuple,set,frozenset,dict)):return len(v)
    return 1 if v is not None else 0
def verify_round_trip(source:Any,encode:Callable[[Any],Any],decode:Callable[[Any],Any],*,
                      semantic_equal:Callable[[Any,Any],bool]|None=None,
                      invariants:Iterable[Callable[[Any,Any],InvariantResult]]=())->RoundTripReport:
    try:returned=decode(encode(source))
    except Exception as exc:return RoundTripReport("FAILED",_count(source),0,False,False,(),(f"codec raised {type(exc).__name__}: {exc}",))
    exact=source==returned; semantic=semantic_equal(source,returned) if semantic_equal else exact
    checks=tuple(fn(source,returned) for fn in invariants)
    status="PASSED" if semantic and all(x.passed for x in checks) else "NEEDS_REVIEW"
    warnings=() if exact else ("Not exact; explicit semantic comparator and invariants are required.",)
    return RoundTripReport(status,_count(source),_count(returned),exact,semantic,checks,warnings)
def count_invariant(source:Any,returned:Any)->InvariantResult:
    a,b=_count(source),_count(returned)
    return InvariantResult("record_count",a==b,f"source={a}; returned={b}")
def identifiers_invariant(source:Iterable[dict],returned:Iterable[dict],key:str="id")->InvariantResult:
    left=[x.get(key) for x in source]; right=[x.get(key) for x in returned]
    ok=None not in left and None not in right and len(left)==len(set(left)) and left==right
    return InvariantResult(f"identifier:{key}",ok,"identifiers and ordering preserved" if ok else "missing, duplicate, changed, or reordered identifiers")
