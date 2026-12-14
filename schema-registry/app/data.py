"""Registry contents served by the API.

Mostly placeholder data for now: replace with a real store later.
"""

import json
import pathlib

from app.models import MaturityLevel, Namespace, SchemaRecord, SchemaVersions

# JSON Schema documents are stored as schemas/{namespace}/{schema_name}/{version}.json,
# mirroring the /schemas/{namespace}/{schema_name}/{version} endpoint.
SCHEMAS_DIR = pathlib.Path(__file__).resolve().parent.parent / "schemas"


def _load_schema(namespace: str, schema_name: str, version: str) -> dict:
    path = SCHEMAS_DIR / namespace / schema_name / f"{version}.json"
    return json.loads(path.read_text())


# Placeholder data; replace with a real store later
NAMESPACES = [
    Namespace(
        name="GA4GH",
        server_url="https://example1.com/schemas",
        contact_url="https://www.ga4gh.org/",
    )
]
SCHEMAS = [
    SchemaRecord(
        name="phenopackets",
        namespace="GA4GH",
        latest_version="2.0.0",
        maintainers=["Jane Doe", "John Smith"],
        workstream="Clinical/Phenotypic Data Capture",
        maturity_level=MaturityLevel.normative,
    ),
    SchemaRecord(
        name="vrs",
        namespace="GA4GH",
        latest_version="1.2.0",
        workstream="Genomic Knowledge Standards",
    ),
]
VERSIONS = {
    ("GA4GH", "phenopackets"): [
        SchemaVersions(name="phenopackets", version="2.0.0", status="latest"),
    ],
    ("GA4GH", "vrs"): [
        SchemaVersions(name="vrs", version="1.2.0", status="latest"),
    ],
}
DOCUMENTS = {
    ("GA4GH", "phenopackets", "2.0.0"): {
        "$schema": "https://json-schema.org/draft/2020-12/schema",
        "title": "Phenopacket",
        "type": "object",
    },
    # Real schema - not a placeholder
    ("GA4GH", "vrs", "1.2.0"): _load_schema("GA4GH", "vrs", "1.2.0"),
}
