import json
from pathlib import Path


def test_all_json_schemas_are_well_formed():
    schema_dir = Path(__file__).parents[1] / "schemas"
    schema_files = sorted(schema_dir.glob("*.schema.json"))
    assert schema_files
    for schema_file in schema_files:
        schema = json.loads(schema_file.read_text(encoding="utf-8"))
        assert schema["$schema"] == "https://json-schema.org/draft/2020-12/schema"
        assert schema["type"] == "object"
