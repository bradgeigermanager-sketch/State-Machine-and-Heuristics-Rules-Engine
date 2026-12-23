import copy
import json

import pytest

from workflow_generator.generator import build_definition
from workflow_generator.registry import RegistryError, WorkflowRegistry, definition_digest
from workflow_generator.requirements import normalize_requirements
from workflow_generator.framework import WorkflowFramework


def approved_definition(version="0.1.0"):
    definition = build_definition(normalize_requirements("Preserve source lineage.", source_ref="spec.md"), name="Registry Test")
    definition["metadata"]["version"] = version
    definition["metadata"]["status"] = "approved"
    return definition


def approval_for(definition):
    return {
        "approved_by": "test-reviewer",
        "approved_at": "2026-12-23T12:00:00Z",
        "approval_ref": "review-record:TEST-001",
        "definition_digest": definition_digest(definition),
    }


def test_register_retrieve_and_verify_immutable_version(tmp_path):
    registry = WorkflowRegistry(tmp_path)
    definition = approved_definition()
    result = registry.register(definition, approval_for(definition))
    assert result["status"] == "registered"
    envelope = registry.get(definition["metadata"]["id"])
    assert envelope["definition"] == definition
    assert registry.verify()["overall"] == "PASS"
    assert registry.list_definitions()[0]["digest"] == result["digest"]


def test_register_is_idempotent_for_identical_version(tmp_path):
    registry = WorkflowRegistry(tmp_path)
    definition = approved_definition()
    approval = approval_for(definition)
    first = registry.register(definition, approval)
    second = registry.register(definition, approval)
    assert first["status"] == "registered"
    assert second["status"] == "already_registered"


def test_same_version_cannot_be_overwritten(tmp_path):
    registry = WorkflowRegistry(tmp_path)
    definition = approved_definition()
    registry.register(definition, approval_for(definition))
    changed = copy.deepcopy(definition)
    changed["spec"]["purpose"] = "Changed content"
    with pytest.raises(RegistryError, match="different content"):
        registry.register(changed, approval_for(changed))


def test_new_version_must_increase_and_previous_is_linked(tmp_path):
    registry = WorkflowRegistry(tmp_path)
    first = approved_definition("1.0.0")
    registry.register(first, approval_for(first))
    old = approved_definition("0.9.0")
    with pytest.raises(RegistryError, match="strictly greater"):
        registry.register(old, approval_for(old))
    next_version = approved_definition("1.1.0")
    result = registry.register(next_version, approval_for(next_version))
    assert registry.list_definitions()[-1]["previous_version"] == "1.0.0"
    assert result["status"] == "registered"


def test_registration_requires_exact_approval_digest(tmp_path):
    registry = WorkflowRegistry(tmp_path)
    definition = approved_definition()
    approval = approval_for(definition)
    approval["definition_digest"] = "0" * 64
    with pytest.raises(RegistryError, match="exact canonical"):
        registry.register(definition, approval)


def test_registration_rejects_draft_and_activation(tmp_path):
    registry = WorkflowRegistry(tmp_path)
    draft = build_definition(normalize_requirements("A requirement."), name="Draft")
    with pytest.raises(RegistryError, match="marked approved"):
        registry.register(draft, approval_for(draft))
    active = approved_definition()
    active["spec"]["activation"]["enabled"] = True
    with pytest.raises(RegistryError, match="remain inactive"):
        registry.register(active, approval_for(active))


def test_framework_facade_uses_registry(tmp_path):
    framework = WorkflowFramework(tmp_path)
    definition = approved_definition()
    framework.register(definition, approval_for(definition))
    assert framework.retrieve(definition["metadata"]["id"])["definition"] == definition
    assert framework.registered(definition["metadata"]["id"])


def test_integrity_verification_detects_modified_object(tmp_path):
    registry = WorkflowRegistry(tmp_path)
    definition = approved_definition()
    registered = registry.register(definition, approval_for(definition))
    object_path = tmp_path / registered["object_path"]
    envelope = json.loads(object_path.read_text(encoding="utf-8"))
    envelope["definition"]["spec"]["purpose"] = "Tampered after registration"
    object_path.write_text(json.dumps(envelope), encoding="utf-8")
    report = registry.verify()
    assert report["overall"] == "FAIL"
    assert report["verified_versions"] == 0
    assert report["errors"]
