#!/usr/bin/env python3
"""Build a deterministic, commit-pinned catalogue for the static resource portal."""
import argparse, json
from pathlib import Path

COLLECTIONS = {
 "Workflow templates":"workflow-generator/templates",
 "Workflow examples":"workflow-generator/examples",
 "Procedure specifications":"workflow-generator/specifications",
 "JSON schemas":"workflow-generator/schemas",
 "Ontology and element models":"workflow-generator/ontology",
}
TEXT_SUFFIXES={".md",".yaml",".yml",".json",".txt",".csv",".py"}

def build_catalog(root: Path, repository: str, commit: str) -> dict:
 if not repository or "/" not in repository: raise ValueError("repository must be owner/name")
 if not commit or any(c not in "0123456789abcdef" for c in commit.lower()): raise ValueError("commit must be a hexadecimal Git SHA")
 items=[]
 for category,relative in COLLECTIONS.items():
  folder=root/relative
  if not folder.is_dir(): continue
  for path in sorted(folder.rglob("*")):
   if path.is_file() and path.suffix.lower() in TEXT_SUFFIXES:
    rel=path.relative_to(root).as_posix()
    items.append({"name":path.name,"path":rel,"category":category,"extension":path.suffix.lower().lstrip("."),"size_bytes":path.stat().st_size,
      "source_url":f"https://raw.githubusercontent.com/{repository}/{commit}/{rel}",
      "github_url":f"https://github.com/{repository}/blob/{commit}/{rel}"})
 items.sort(key=lambda x:(x["category"].casefold(),x["path"].casefold()))
 return {"schema_version":1,"repository":repository,"commit":commit,"resource_count":len(items),"collections":list(COLLECTIONS),"items":items}

def main():
 p=argparse.ArgumentParser()
 p.add_argument("--root",type=Path,default=Path("."))
 p.add_argument("--repository",required=True);p.add_argument("--commit",required=True);p.add_argument("--output",type=Path,required=True)
 a=p.parse_args();data=build_catalog(a.root.resolve(),a.repository,a.commit)
 a.output.parent.mkdir(parents=True,exist_ok=True);a.output.write_text(json.dumps(data,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
 print(f"Wrote {data['resource_count']} resources to {a.output}")
if __name__=="__main__": main()
