"""Structural validation for the versioned USMS formal-test catalogue."""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CATALOGUE_PATH = ROOT / "formal-verification" / "test-catalogue.json"
ALLOWED_STATUSES = {"implemented", "partially_implemented", "catalogue", "planned"}


def load_catalogue() -> dict:
    return json.loads(CATALOGUE_PATH.read_text(encoding="utf-8"))


def validate_catalogue(catalogue: dict) -> list[str]:
    errors: list[str] = []
    categories = {item.get("id") for item in catalogue.get("categories", [])}
    seen: set[str] = set()
    for test in catalogue.get("tests", []):
        test_id = test.get("id", "<missing>")
        if test_id in seen:
            errors.append(f"duplicate test id: {test_id}")
        seen.add(test_id)
        if test.get("category") not in categories:
            errors.append(f"{test_id}: unknown category {test.get('category')!r}")
        if test.get("implementation_status") not in ALLOWED_STATUSES:
            errors.append(f"{test_id}: invalid implementation status")
        for field in ("title", "intent", "expected_result", "verification_layer"):
            if not isinstance(test.get(field), str) or not test[field].strip():
                errors.append(f"{test_id}: missing or empty {field}")
    for category in catalogue.get("categories", []):
        document = ROOT / "formal-verification" / category.get("document", "")
        if not document.is_file():
            errors.append(f"missing category document: {category.get('document')}")
    return errors


def main() -> int:
    errors = validate_catalogue(load_catalogue())
    if errors:
        raise SystemExit("\\n".join(errors))
    print(f"Validated {len(load_catalogue()['tests'])} formal test definitions.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
