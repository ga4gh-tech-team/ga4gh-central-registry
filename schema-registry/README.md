# GA4GH Schema Registry
This is an API that enables browsing and access to GA4GH schemas in a standardized JSON format.

## Installation (dev mode)
To run the application:
1. Install [uv](https://github.com/astral-sh/uv) if needed.
2. Clone parent repo: [ga4gh-central-registry](https://github.com/ga4gh-tech-team/ga4gh-central-registry)
3. Run the following:
```
cd schema-registry
uv sync
uv run fastapi dev app/main.py
```

## Development
The specification for the Schema registry is defined in `openapi.yaml`. `models.py` is generated automatically from this specification using [datamodel-code-generator](https://github.com/datamodel-code-generator/datamodel-code-generator).
```
uv run datamodel-codegen
```
Make sure to run this command every time you modify the OpenAPI spec.