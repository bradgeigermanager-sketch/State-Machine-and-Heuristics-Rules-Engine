"""Versioned, append-only review rubric and benchmark-case registry.

This is a reference implementation. Authentication, authorization, protected
benchmark access, backups, and production database operations belong to the host.
"""
from __future__ import annotations
import hashlib, json, sqlite3
from datetime import datetime, timezone
from pathlib import Path

class RubricRegistryError(ValueError):
    pass

def _time(value):
    if not isinstance(value,str): raise RubricRegistryError("timestamp must be ISO-8601")
    try: dt=datetime.fromisoformat(value.replace("Z","+00:00"))
    except ValueError as exc: raise RubricRegistryError("invalid ISO-8601 timestamp") from exc
    if dt.tzinfo is None: raise RubricRegistryError("timestamp must include timezone")
    return dt

def _need(value,name):
    if not isinstance(value,str) or not value.strip(): raise RubricRegistryError(f"{name} is required")

def _canonical(value):
    return json.dumps(value,sort_keys=True,separators=(",",":"),ensure_ascii=False)

def _hash(value):
    return hashlib.sha256(value.encode("utf-8")).hexdigest()

class ReviewRubricRegistry:
    def __init__(self, database):
        self.database=str(database)
        Path(self.database).parent.mkdir(parents=True,exist_ok=True)
        with self._connect() as db:
            db.executescript("""
            CREATE TABLE IF NOT EXISTS rubric_records(
              record_seq INTEGER PRIMARY KEY AUTOINCREMENT, record_type TEXT NOT NULL,
              record_ref TEXT NOT NULL UNIQUE, rubric_ref TEXT NOT NULL,
              version TEXT NOT NULL, payload_json TEXT NOT NULL, content_hash TEXT NOT NULL,
              previous_hash TEXT, record_hash TEXT NOT NULL, created_at TEXT NOT NULL,
              actor_ref TEXT NOT NULL);
            CREATE TABLE IF NOT EXISTS benchmark_records(
              record_seq INTEGER PRIMARY KEY AUTOINCREMENT, case_ref TEXT NOT NULL UNIQUE,
              rubric_ref TEXT NOT NULL, rubric_version TEXT NOT NULL, payload_json TEXT NOT NULL,
              content_hash TEXT NOT NULL, previous_hash TEXT, record_hash TEXT NOT NULL,
              created_at TEXT NOT NULL, actor_ref TEXT NOT NULL);
            CREATE TABLE IF NOT EXISTS governance_events(
              event_seq INTEGER PRIMARY KEY AUTOINCREMENT, event_ref TEXT NOT NULL UNIQUE,
              target_type TEXT NOT NULL, target_ref TEXT NOT NULL, action TEXT NOT NULL,
              actor_ref TEXT NOT NULL, occurred_at TEXT NOT NULL, reason_ref TEXT NOT NULL,
              previous_hash TEXT, event_hash TEXT NOT NULL);
            """)

    def _connect(self):
        db=sqlite3.connect(self.database)
        db.row_factory=sqlite3.Row
        return db

    def _last_hash(self, db, table, column):
        row=db.execute(f"SELECT {column} FROM {table} ORDER BY rowid DESC LIMIT 1").fetchone()
        return row[0] if row else None

    @staticmethod
    def _record_hash(kind,ref,payload_hash,previous,created,actor):
        return _hash(_canonical({"kind":kind,"ref":ref,"payload_hash":payload_hash,
            "previous_hash":previous,"created_at":created,"actor_ref":actor}))

    def register_rubric_version(self, rubric_ref, version, domain_ref, title,
                                criteria, actor_ref, created_at, source_refs=()):
        for k,v in (("rubric_ref",rubric_ref),("version",version),("domain_ref",domain_ref),
                    ("title",title),("actor_ref",actor_ref)): _need(v,k)
        _time(created_at)
        if not isinstance(criteria,list) or not criteria: raise RubricRegistryError("criteria must be a non-empty list")
        ids=set()
        for item in criteria:
            if not isinstance(item,dict): raise RubricRegistryError("each criterion must be an object")
            for k in ("criterion_ref","description","response_type","applicability"):
                if k not in item: raise RubricRegistryError(f"criterion missing {k}")
            _need(item["criterion_ref"],"criterion_ref")
            if item["criterion_ref"] in ids: raise RubricRegistryError("duplicate criterion_ref")
            ids.add(item["criterion_ref"])
            if item["response_type"] not in {"CATEGORICAL","BOOLEAN","TEXTUAL","EVIDENCE_CHECK"}:
                raise RubricRegistryError("unsupported response_type")
            if not isinstance(item["applicability"],dict) or not item["applicability"]:
                raise RubricRegistryError("criterion applicability must be explicit")
            if "when" not in item["applicability"] or "otherwise" not in item["applicability"]:
                raise RubricRegistryError("applicability requires when and otherwise rules")
        payload={"rubric_ref":rubric_ref,"version":version,"domain_ref":domain_ref,
                 "title":title,"criteria":criteria,"source_refs":list(source_refs)}
        encoded=_canonical(payload); digest=_hash(encoded)
        ref=f"{rubric_ref}@{version}"
        with self._connect() as db:
            if db.execute("SELECT 1 FROM rubric_records WHERE record_ref=?",(ref,)).fetchone():
                raise RubricRegistryError("rubric version is immutable and already exists")
            previous=self._last_hash(db,"rubric_records","record_hash")
            rh=self._record_hash("RUBRIC_VERSION",ref,digest,previous,created_at,actor_ref)
            db.execute("INSERT INTO rubric_records(record_type,record_ref,rubric_ref,version,payload_json,content_hash,previous_hash,record_hash,created_at,actor_ref) VALUES(?,?,?,?,?,?,?,?,?,?)",
                ("RUBRIC_VERSION",ref,rubric_ref,version,encoded,digest,previous,rh,created_at,actor_ref))
        return {"record_ref":ref,"content_hash":digest,"record_hash":rh,"status":"DRAFT"}

    def register_benchmark_case(self, case_ref, rubric_ref, rubric_version, domain_ref,
                                case_version, candidate_packet, reference_answers,
                                rationale_refs, evidence_refs, limitations, actor_ref, created_at,
                                benchmark_metadata=None):
        for k,v in (("case_ref",case_ref),("rubric_ref",rubric_ref),("rubric_version",rubric_version),
                    ("domain_ref",domain_ref),("case_version",case_version),("actor_ref",actor_ref)):
            _need(v,k)
        _time(created_at)
        if not isinstance(candidate_packet,dict) or not candidate_packet: raise RubricRegistryError("candidate_packet required")
        if not isinstance(reference_answers,dict) or not reference_answers: raise RubricRegistryError("reference_answers required")
        if not rationale_refs or not evidence_refs or not limitations: raise RubricRegistryError("rationale, evidence, and limitations references required")
        rubric=self.get_rubric(rubric_ref,rubric_version)
        if rubric["payload"]["domain_ref"]!=domain_ref: raise RubricRegistryError("benchmark domain must match rubric domain")
        criterion_ids={x["criterion_ref"] for x in rubric["payload"]["criteria"]}
        if set(reference_answers)-criterion_ids: raise RubricRegistryError("reference answer uses unknown criterion")
        for key,value in reference_answers.items():
            if not isinstance(value,dict) or "reference_position" not in value or "applicability" not in value:
                raise RubricRegistryError(f"reference answer for {key} must state position and applicability")
            if value["applicability"] not in {"APPLICABLE","NOT_APPLICABLE","INDETERMINATE"}:
                raise RubricRegistryError("invalid benchmark applicability")
        payload={"case_ref":case_ref,"rubric_ref":rubric_ref,"rubric_version":rubric_version,
          "domain_ref":domain_ref,"case_version":case_version,"candidate_packet":candidate_packet,
          "reference_answers":reference_answers,"rationale_refs":list(rationale_refs),
          "evidence_refs":list(evidence_refs),"limitations":list(limitations),
          "benchmark_metadata":dict(benchmark_metadata or {})}
        encoded=_canonical(payload); digest=_hash(encoded)
        with self._connect() as db:
            if db.execute("SELECT 1 FROM benchmark_records WHERE case_ref=?",(case_ref,)).fetchone():
                raise RubricRegistryError("benchmark case versions are immutable; use a new case_ref")
            previous=self._last_hash(db,"benchmark_records","record_hash")
            rh=self._record_hash("BENCHMARK_CASE",case_ref,digest,previous,created_at,actor_ref)
            db.execute("INSERT INTO benchmark_records(case_ref,rubric_ref,rubric_version,payload_json,content_hash,previous_hash,record_hash,created_at,actor_ref) VALUES(?,?,?,?,?,?,?,?,?)",
              (case_ref,rubric_ref,rubric_version,encoded,digest,previous,rh,created_at,actor_ref))
        return {"case_ref":case_ref,"content_hash":digest,"record_hash":rh,"status":"DRAFT"}

    def _govern(self,event_ref,target_type,target_ref,action,actor_ref,occurred_at,reason_ref):
        for k,v in (("event_ref",event_ref),("target_ref",target_ref),("actor_ref",actor_ref),("reason_ref",reason_ref)): _need(v,k)
        _time(occurred_at)
        with self._connect() as db:
            if db.execute("SELECT 1 FROM governance_events WHERE target_ref=? AND action=?",(target_ref,action)).fetchone():
                raise RubricRegistryError("governance action already recorded")
            if target_type=="RUBRIC":
                exists=db.execute("SELECT 1 FROM rubric_records WHERE record_ref=?",(target_ref,)).fetchone()
                author=db.execute("SELECT actor_ref FROM rubric_records WHERE record_ref=?",(target_ref,)).fetchone()
            else:
                exists=db.execute("SELECT 1 FROM benchmark_records WHERE case_ref=?",(target_ref,)).fetchone()
                author=db.execute("SELECT actor_ref FROM benchmark_records WHERE case_ref=?",(target_ref,)).fetchone()
            if not exists: raise RubricRegistryError("target record does not exist")
            if author[0]==actor_ref: raise RubricRegistryError("independent approver/reviewer required")
            if action=="RETIRED":
                approved=db.execute("SELECT 1 FROM governance_events WHERE target_ref=? AND action='APPROVED'",(target_ref,)).fetchone()
                if not approved: raise RubricRegistryError("only an approved record can be retired")
            previous=self._last_hash(db,"governance_events","event_hash")
            eh=_hash(_canonical({"event_ref":event_ref,"target_type":target_type,"target_ref":target_ref,
              "action":action,"actor_ref":actor_ref,"occurred_at":occurred_at,"reason_ref":reason_ref,"previous_hash":previous}))
            db.execute("INSERT INTO governance_events(event_ref,target_type,target_ref,action,actor_ref,occurred_at,reason_ref,previous_hash,event_hash) VALUES(?,?,?,?,?,?,?,?,?)",
              (event_ref,target_type,target_ref,action,actor_ref,occurred_at,reason_ref,previous,eh))
        return {"event_ref":event_ref,"target_ref":target_ref,"action":action,"event_hash":eh}

    def approve_rubric(self,event_ref,record_ref,actor_ref,occurred_at,reason_ref):
        return self._govern(event_ref,"RUBRIC",record_ref,"APPROVED",actor_ref,occurred_at,reason_ref)

    def retire_rubric(self,event_ref,record_ref,actor_ref,occurred_at,reason_ref):
        return self._govern(event_ref,"RUBRIC",record_ref,"RETIRED",actor_ref,occurred_at,reason_ref)

    def approve_benchmark_case(self,event_ref,case_ref,actor_ref,occurred_at,reason_ref):
        return self._govern(event_ref,"BENCHMARK",case_ref,"APPROVED",actor_ref,occurred_at,reason_ref)

    def get_rubric(self,rubric_ref,version):
        with self._connect() as db:
            row=db.execute("SELECT * FROM rubric_records WHERE record_ref=?",(f"{rubric_ref}@{version}",)).fetchone()
            if not row: raise RubricRegistryError("rubric version not found")
            approvals=db.execute("SELECT action,actor_ref,occurred_at,reason_ref FROM governance_events WHERE target_ref=? ORDER BY event_seq",(row["record_ref"],)).fetchall()
        return {"record_ref":row["record_ref"],"payload":json.loads(row["payload_json"]),
          "content_hash":row["content_hash"],"record_hash":row["record_hash"],
          "governance":[dict(x) for x in approvals],
          "status":self._status(approvals)}

    def get_benchmark_case(self,case_ref,include_reference=False):
        with self._connect() as db:
            row=db.execute("SELECT * FROM benchmark_records WHERE case_ref=?",(case_ref,)).fetchone()
            if not row: raise RubricRegistryError("benchmark case not found")
            approvals=db.execute("SELECT action,actor_ref,occurred_at,reason_ref FROM governance_events WHERE target_ref=? ORDER BY event_seq",(case_ref,)).fetchall()
        payload=json.loads(row["payload_json"])
        if not include_reference:
            payload.pop("reference_answers",None); payload.pop("rationale_refs",None); payload.pop("benchmark_metadata",None)
        return {"case_ref":case_ref,"payload":payload,"content_hash":row["content_hash"],
          "record_hash":row["record_hash"],"governance":[dict(x) for x in approvals],"status":self._status(approvals)}

    @staticmethod
    def _status(events):
        actions=[x["action"] for x in events]
        if "RETIRED" in actions: return "RETIRED"
        if "APPROVED" in actions: return "APPROVED"
        return "DRAFT"

    def verify_integrity(self):
        with self._connect() as db:
            results=[]
            for table,hashcol,seqcol in (("rubric_records","record_hash","record_seq"),
                                         ("benchmark_records","record_hash","record_seq"),
                                         ("governance_events","event_hash","event_seq")):
                previous=None
                for row in db.execute(f"SELECT * FROM {table} ORDER BY {seqcol}"):
                    if table=="rubric_records":
                        if _hash(row["payload_json"])!=row["content_hash"]:
                            return {"valid":False,"table":table,"record":row[seqcol],"reason":"CONTENT_HASH_MISMATCH"}
                        expected=self._record_hash(row["record_type"],row["record_ref"],row["content_hash"],previous,row["created_at"],row["actor_ref"])
                    elif table=="benchmark_records":
                        if _hash(row["payload_json"])!=row["content_hash"]:
                            return {"valid":False,"table":table,"record":row[seqcol],"reason":"CONTENT_HASH_MISMATCH"}
                        expected=self._record_hash("BENCHMARK_CASE",row["case_ref"],row["content_hash"],previous,row["created_at"],row["actor_ref"])
                    else:
                        expected=_hash(_canonical({"event_ref":row["event_ref"],"target_type":row["target_type"],"target_ref":row["target_ref"],"action":row["action"],"actor_ref":row["actor_ref"],"occurred_at":row["occurred_at"],"reason_ref":row["reason_ref"],"previous_hash":previous}))
                    if row["previous_hash"]!=previous or row[hashcol]!=expected: return {"valid":False,"table":table,"record":row[seqcol]}
                    previous=row[hashcol]
                results.append(table)
        return {"valid":True,"verified_tables":results}


def calculate_pairwise_agreement(left: dict, right: dict,
        excluded=("UNKNOWN","CONFLICTING","NOT_ASSESSED","UNAVAILABLE","INCONCLUSIVE","NOT_APPLICABLE")) -> dict:
    """Calculate descriptive raw agreement and Cohen's kappa for paired nominal ratings.

    Keys must identify the exact same case-version/criterion pairs. Excluded states
    are reported, not treated as negative answers. This statistic is not a skill score.
    """
    if set(left) != set(right):
        raise RubricRegistryError("raters must have matching case-version/criterion keys")
    pairs=list(left)
    usable=[k for k in pairs if left[k] not in excluded and right[k] not in excluded]
    n=len(usable)
    if not n:
        return {"sample_size":0,"excluded_pair_count":len(pairs),
                "raw_agreement":None,"chance_agreement":None,"cohens_kappa":None,
                "interpretation":"INSUFFICIENT_COMPARABLE_RATINGS"}
    categories=set(left[k] for k in usable)|set(right[k] for k in usable)
    observed=sum(left[k]==right[k] for k in usable)/n
    left_counts={c:sum(left[k]==c for k in usable) for c in categories}
    right_counts={c:sum(right[k]==c for k in usable) for c in categories}
    expected=sum((left_counts[c]/n)*(right_counts[c]/n) for c in categories)
    kappa=None if expected==1 else (observed-expected)/(1-expected)
    return {"sample_size":n,"excluded_pair_count":len(pairs)-n,
            "raw_agreement":observed,"chance_agreement":expected,"cohens_kappa":kappa,
            "interpretation":"DESCRIPTIVE_ONLY",
            "limitations":["Only two raters and nominal categories are supported.",
              "Kappa is sensitive to category prevalence and marginal distributions.",
              "Small or selected samples are unstable and may not represent task difficulty.",
              "Agreement is not accuracy, truth, competence, or proof of independent reasoning.",
              "Compare only identical case versions, criteria, rubric versions, and conditions."]}
