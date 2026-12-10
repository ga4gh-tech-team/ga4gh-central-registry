from typing import Annotated

from fastapi import FastAPI, HTTPException, Path, Request
from fastapi.responses import JSONResponse

from app.models import (
    Error,
    MaturityLevel,
    Namespace,
    NamespaceList,
    SchemaList,
    SchemaRecord,
    SchemaVersionList,
    SchemaVersions,
)

app = FastAPI(
    title="GA4GH Schema Registry API",
    version="0.1.0",
    description="Browse and query versioned GA4GH JSON schemas.",
)

# --- Placeholder data; replace with a real store later ---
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
    )
]
VERSIONS = {
    ("GA4GH", "phenopackets"): [
        SchemaVersions(name="phenopackets", version="2.0.0", status="latest"),
    ]
}
DOCUMENTS = {
    ("GA4GH", "phenopackets", "2.0.0"): {
        "$schema": "https://json-schema.org/draft/2020-12/schema",
        "title": "Phenopacket",
        "type": "object",
    }
}

NOT_FOUND = {404: {"model": Error, "description": "Not found"}}
VERSION_PATTERN = SchemaVersions.model_fields["version"].metadata[0].pattern


def _filter(
    schemas: list[SchemaRecord],
    workstream: str | None,
    maintainers: str | None,
    maturity_level: MaturityLevel | None,
) -> list[SchemaRecord]:
    return [
        s
        for s in schemas
        if (workstream is None or s.workstream == workstream)
        and (maintainers is None or maintainers in (s.maintainers or []))
        and (maturity_level is None or s.maturity_level == maturity_level)
    ]


def _require_namespace(namespace: str) -> None:
    if not any(n.name == namespace for n in NAMESPACES):
        raise HTTPException(404, f"Namespace '{namespace}' not found.")


@app.get(
    "/schemas",
    operation_id="listSchemas",
    summary="Return all schemas with the queried properties.",
    response_model=SchemaList,
)
def list_schemas(
    workstream: str | None = None,
    maintainers: str | None = None,
    maturity_level: MaturityLevel | None = None,
):
    return SchemaList(
        results=_filter(SCHEMAS, workstream, maintainers, maturity_level)
    )


@app.get(
    "/namespaces",
    operation_id="listNamespaces",
    summary="Return all namespaces in the registry.",
    response_model=NamespaceList,
)
def list_namespaces():
    return NamespaceList(results=NAMESPACES)


@app.get(
    "/schemas/{namespace}",
    operation_id="listNamespaceSchemas",
    summary="Return all schemas for the given namespace.",
    response_model=SchemaList,
    responses=NOT_FOUND,
)
def list_namespace_schemas(
    namespace: str,
    workstream: str | None = None,
    maintainers: str | None = None,
    maturity_level: MaturityLevel | None = None,
):
    _require_namespace(namespace)
    in_namespace = [s for s in SCHEMAS if s.namespace == namespace]
    return SchemaList(
        results=_filter(in_namespace, workstream, maintainers, maturity_level)
    )


@app.get(
    "/schemas/{namespace}/{schema_name}",
    operation_id="listSchemaVersions",
    summary="Return all versions for the queried schema.",
    response_model=SchemaVersionList,
    responses=NOT_FOUND,
)
def list_schema_versions(namespace: str, schema_name: str):
    _require_namespace(namespace)
    versions = VERSIONS.get((namespace, schema_name))
    if versions is None:
        raise HTTPException(404, f"Schema '{namespace}/{schema_name}' not found.")
    return SchemaVersionList(results=versions)


@app.get(
    "/schemas/{namespace}/{schema_name}/{version}",
    operation_id="getJSONSchema",
    summary="Returns the JSON Schema document itself.",
    responses=NOT_FOUND,
)
def get_json_schema(
    namespace: str,
    schema_name: str,
    version: Annotated[str, Path(pattern=VERSION_PATTERN)],
) -> dict:
    _require_namespace(namespace)
    if version == "latest":
        record = next(
            (s for s in SCHEMAS if s.namespace == namespace and s.name == schema_name),
            None,
        )
        if record is None:
            raise HTTPException(404, f"Schema '{namespace}/{schema_name}' not found.")
        version = record.latest_version
    document = DOCUMENTS.get((namespace, schema_name, version))
    if document is None:
        raise HTTPException(
            404, f"Schema version '{namespace}/{schema_name}/{version}' not found."
        )
    return document


@app.exception_handler(HTTPException)
def http_error_handler(request: Request, exc: HTTPException) -> JSONResponse:
    """Return errors in the spec's Error shape: {message, status_code}."""
    error = Error(message=str(exc.detail), status_code=exc.status_code)
    return JSONResponse(status_code=exc.status_code, content=error.model_dump())
