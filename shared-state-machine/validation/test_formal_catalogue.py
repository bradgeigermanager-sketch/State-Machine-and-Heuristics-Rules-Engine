"""Regression tests for the machine-readable formal verification catalogue."""
import json
from pathlib import Path

import jsonschema

from validate_formal_catalogue import CATALOGUE_PATH, ROOT, load_catalogue, validate_catalogue

SCHEMA_PATH = ROOT / "formal-verification" / "schemas" / "formal-test-catalogue.schema.json"


def test_catalogue_passes_structural_and_reference_validation():
    assert validate_catalogue(load_catalogue()) == []


def test_catalogue_conforms_to_its_json_schema():
    schema = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
    jsonschema.validate(load_catalogue(), schema)


def test_test_ids_are_unique_and_category_documents_exist():
    catalogue = load_catalogue()
    ids = [item["id"] for item in catalogue["tests"]]
    assert len(ids) == len(set(ids))
    for category in catalogue["categories"]:
        assert (CATALOGUE_PATH.parent / category["document"]).is_file()


def test_catalogue_has_expected_coverage():
    catalogue = load_catalogue()
    assert len(catalogue["categories"]) == 11
    assert len(catalogue["tests"]) == 128
    assert {item["id"] for item in catalogue["tests"]} >= {
        "PL-001", "TV-001", "FO-001", "SM-001", "IN-001",
        "TR-001", "PO-001", "EV-001", "TL-001", "AD-001", "IX-001",
    }
