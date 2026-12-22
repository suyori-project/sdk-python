# Suyori Python SDK

> **Status:** Alpha (`0.x`, contracts unfrozen). Supports both `application/json` and binary `application/proto` ConnectRPC unary RPCs, bounded `Transfer-Encoding: chunked` request decoding, an ASGI 3.0 adapter (`PluginASGIApp`), and generated v1 models/descriptors covering all 23 enums, 309 messages, 26 services, and 118 RPCs pinned in `contracts.lock`. Live end-to-end verification against a running `suyori-core` container is tracked in Milestone 9 on the [Suyori Roadmap](https://github.com/orgs/suyori-project/projects/1).

Official Python 3.11+ SDK (`suyori-sdk` / `suyori_sdk`) for building [Suyori](https://github.com/suyori-project) plugins and ConnectRPC clients, dual-licensed under `MIT OR Apache-2.0`.

- **Zero mandatory runtime dependencies** — built purely on the Python standard library (`http.server`, `urllib`, `struct`, `hashlib`, `secrets`, `json`, `dataclasses`, `asyncio`).
- **Full v1 Protobuf contracts & binary wire codec** — reproducible codegen (`scripts/generate.py`) pinned to [`suyori-project/contracts`](https://github.com/suyori-project/contracts) (`contracts.lock`), generating typed `StrEnum`s, dataclasses, and wire descriptors for all 23 enums, 309 messages, 26 services, and 118 RPCs, plus a stdlib Protobuf v3 binary codec (`encode_proto_message` / `decode_proto_message`) supporting `google.protobuf.Timestamp`, `Struct`, and `FieldMask`.
- **Typed ConnectRPC clients (`JSON` and `proto`)** — `SuyoriClient` strictly scoped to the 7 `suyori.api.v1.*` Public API services, and a strictly separated read-only `OpsClient` for the 7 `suyori.ops.v1.OpsService` RPCs, plus `connect_unary_json` and `connect_unary_proto`.
- **Plugin runtime, ASGI adapter & conformance harness** — `ManifestBuilder`, `PluginLifecycle`, threaded `PluginServer` (dual `application/json` + `application/proto`, bounded RFC 9112 chunked transfer decoding with HTTP 413 overflow protection), `PluginASGIApp` (`server.asgi_app`), and `assert_plugin_conformance` (with `use_proto=True` support).
- **Security primitives** — redacted `SecretStr` + `read_secret_file` (`file://` URI support) and RFC 7636 PKCE S256 (`generate_pkce_pair`).

## Installation

```bash
pip install -e .
```

## Plugin Quickstart

```python
from suyori_sdk import (
    HealthReport,
    ManifestBuilder,
    MediaDomain,
    PluginCategory,
    PluginLifecycle,
    PluginServer,
    assert_plugin_conformance,
)


class ExampleMetadataPlugin(PluginLifecycle):
    def __init__(self) -> None:
        self._manifest = (
            ManifestBuilder("example-metadata", "Example Metadata", "0.1.0", "MIT OR Apache-2.0")
            .category(PluginCategory.METADATA)
            .domain(MediaDomain.ANIME)
            .egress_host("api.example.invalid")
            .build()
        )

    def manifest(self):
        return self._manifest

    def health_check(self) -> HealthReport:
        return HealthReport.healthy("ok")


plugin = ExampleMetadataPlugin()
with PluginServer(plugin, host="127.0.0.1", port=0) as server:
    server.register_rpc(
        "suyori.plugin.v1.MetadataPluginService",
        "GetMetadataCapabilities",
        lambda _req: {
            "capabilities": {
                "supportedDomains": [MediaDomain.ANIME.value],
                "supportsSearch": True,
            }
        },
    )
    report_json = assert_plugin_conformance(server.base_url)
    report_proto = assert_plugin_conformance(server.base_url, use_proto=True)
    print(report_json.manifest.id, report_proto.health.state)
```

## Client Quickstart

```python
from suyori_sdk import OpsClient, SuyoriClient, generate_pkce_pair

pkce = generate_pkce_pair()
client = SuyoriClient("http://127.0.0.1:8080", use_proto=True)
providers = client.auth.list_auth_providers()

ops = OpsClient("http://127.0.0.1:8081")
overview = ops.get_system_overview()
```

## Regenerating Contracts

```bash
python3 scripts/generate.py --contracts-dir ../contracts
python3 scripts/generate.py --contracts-dir ../contracts --check
```

## Development & Validation

```bash
python3 -m compileall -q src tests scripts
PYTHONPATH=src python3 -m unittest discover -s tests -v
ruff check src tests scripts
mypy src scripts
```

## Documentation & Contributing

- Plugin authoring guide: [`suyori-project/docs`](https://github.com/suyori-project/docs/blob/main/developers/plugins.md).
- Contribution guidelines: [CONTRIBUTING.md](https://github.com/suyori-project/.github/blob/main/CONTRIBUTING.md).
