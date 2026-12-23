import json

import pytest

from workflow_generator.procedure_engine import create_run
from workflow_generator.procedure_store import ProcedureRunStore, ProcedureStoreError


def definition():
    return {
        "apiVersion": "framework-procedures/v1alpha1",
        "kind": "ProcedureDefinition",
        "metadata": {"id": "procedure.test", "version": "1.0.0"},
        "spec": {"steps": [{"id": "one", "order": 1, "required": True}]},
    }


def test_create_reload_and_immutable_revision(tmp_path):
    store = ProcedureRunStore(tmp_path)
    original = create_run(definition(), initiated_by="tester")
    saved = store.create(original)
    assert saved["revision"] == 1
    loaded = store.get(original["id"])
    assert loaded == saved

    loaded["context"]["checkpoint"] = "after-restart"
    updated = store.update(loaded, expected_revision=1)
    assert updated["revision"] == 2
    assert store.get(original["id"])["context"]["checkpoint"] == "after-restart"
    assert len(list((tmp_path / "snapshots" / original["id"]).glob("*.json"))) == 2
    assert store.verify()["overall"] == "PASS"


def test_revision_conflict_does_not_overwrite(tmp_path):
    store = ProcedureRunStore(tmp_path)
    run = store.create(create_run(definition(), initiated_by="tester"))
    stale_copy = store.get(run["id"])
    current = store.get(run["id"])
    current["context"]["winner"] = True
    store.update(current, expected_revision=1)
    stale_copy["context"]["loser"] = True
    with pytest.raises(ProcedureStoreError, match="Revision conflict"):
        store.update(stale_copy, expected_revision=1)
    assert "winner" in store.get(run["id"])["context"]
    assert "loser" not in store.get(run["id"])["context"]


def test_duplicate_run_id_rejected(tmp_path):
    store = ProcedureRunStore(tmp_path)
    run = create_run(definition(), initiated_by="tester")
    store.create(run)
    with pytest.raises(ProcedureStoreError, match="already exists"):
        store.create(run)


def test_journal_tampering_detected(tmp_path):
    store = ProcedureRunStore(tmp_path)
    run = store.create(create_run(definition(), initiated_by="tester"))
    journal = tmp_path / "procedure-runs.jsonl"
    record = json.loads(journal.read_text().splitlines()[0])
    record["operation"] = "ALTERED"
    journal.write_text(json.dumps(record) + "\n", encoding="utf-8")
    report = store.verify()
    assert report["overall"] == "FAIL"
    assert any("hash mismatch" in item for item in report["errors"])
    with pytest.raises(ProcedureStoreError, match="integrity verification failed"):
        store.get(run["id"])


def test_unsafe_run_identifier_rejected(tmp_path):
    store = ProcedureRunStore(tmp_path)
    run = create_run(definition(), initiated_by="tester")
    run["id"] = "../outside"
    with pytest.raises(ProcedureStoreError, match="unsupported characters"):
        store.create(run)
