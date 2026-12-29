"""Converter catalog and conservative route planning; no converter is executed here."""
from __future__ import annotations
from dataclasses import dataclass
from enum import Enum
from typing import Iterable
from schema_interop import ConversionClass

class ConverterStatus(str,Enum):
    READY="READY"
    PLANNED="PLANNED"
    DISABLED="DISABLED"
    NEEDS_REVIEW="NEEDS_REVIEW"

@dataclass(frozen=True)
class ConverterSpec:
    converter_id:str
    source_format:str
    target_format:str
    status:ConverterStatus
    conversion_class:ConversionClass
    preserves:frozenset[str]
    may_preserve:frozenset[str]=frozenset()
    destroys:frozenset[str]=frozenset()
    preconditions:tuple[str,...]=()
    implementation_ref:str|None=None
    max_input_bytes:int|None=None
    deterministic:bool=False
    reversible:bool=False
    def __post_init__(self):
        if not self.converter_id or not self.source_format or not self.target_format:
            raise ValueError("converter ID and format identifiers are required")
        if self.status==ConverterStatus.READY and not self.implementation_ref:
            raise ValueError("READY converters require a concrete implementation_ref")
        if self.max_input_bytes is not None and self.max_input_bytes<=0:
            raise ValueError("max_input_bytes must be positive")

@dataclass(frozen=True)
class ConversionRoute:
    formats:tuple[str,...]
    converters:tuple[str,...]
    conversion_classes:tuple[ConversionClass,...]
    assumptions:tuple[str,...]
    score:tuple[int,int]

class ConverterRegistry:
    def __init__(self,converters:Iterable[ConverterSpec]=()):
        self._items={}
        for c in converters:self.register(c)
    def register(self,c:ConverterSpec):
        if c.converter_id in self._items:raise ValueError(f"duplicate converter: {c.converter_id}")
        if c.source_format==c.target_format:raise ValueError("source and target formats must differ")
        self._items[c.converter_id]=c
    def get(self,converter_id:str):return self._items.get(converter_id)
    def list(self):return tuple(self._items[k] for k in sorted(self._items))
    def plan(self,source_format:str,target_format:str,*,required_semantics:Iterable[str]=(),
             allowed_classes:frozenset[ConversionClass]=frozenset({ConversionClass.LOSSLESS,ConversionClass.CONDITIONALLY_LOSSLESS}),
             max_hops:int=3)->ConversionRoute|None:
        required=frozenset(required_semantics)
        if source_format==target_format:return ConversionRoute((source_format,),(),(),(),(0,0))
        # Exhaustive bounded simple-path search; catalogs are intentionally small and reviewed.
        candidates=[]
        def walk(current,path_formats,path_converters,classes,assumptions,score):
            if len(path_converters)>=max_hops:return
            for c in self.list():
                if c.status!=ConverterStatus.READY or c.source_format!=current:continue
                if c.conversion_class not in allowed_classes:continue
                if required & c.destroys:continue
                if not required <= (c.preserves|c.may_preserve):continue
                if c.target_format in path_formats:continue
                penalty={ConversionClass.LOSSLESS:0,ConversionClass.CONDITIONALLY_LOSSLESS:1,
                         ConversionClass.LOSSY:5,ConversionClass.UNSUPPORTED:99}[c.conversion_class]
                next_formats=path_formats+(c.target_format,)
                next_converters=path_converters+(c.converter_id,)
                next_classes=classes+(c.conversion_class,)
                next_assumptions=assumptions+c.preconditions
                next_score=(score[0]+penalty,score[1]+1)
                if c.target_format==target_format:
                    candidates.append(ConversionRoute(next_formats,next_converters,next_classes,
                                                       next_assumptions,next_score))
                else:
                    walk(c.target_format,next_formats,next_converters,next_classes,next_assumptions,next_score)
        walk(source_format,(source_format,),(),(),(),(0,0))
        return min(candidates,key=lambda x:(x.score,x.converters)) if candidates else None
