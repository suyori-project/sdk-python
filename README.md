# Suyori Python SDK

> **Status:** Pre-alpha prototype (`0.x`, contracts unfrozen) — paused pending Milestone 1. Covers only a small subset of contract messages (JSON-only), drops chunked request bodies, and is **not yet wire-compatible** with `core`'s binary `application/proto` plugin calls (returns HTTP 415). See [issue #1](https://github.com/suyori-project/sdk-python/issues/1) and the [Suyori Roadmap](https://github.com/orgs/suyori-project/projects/1).

Official Python 3.11+ SDK (`suyori-sdk` / `suyori_sdk`) for building [Suyori](https://github.com/suyori-project) plugins and ConnectRPC clients, dual-licensed under `MIT OR Apache-2.0`.

- **Zero mandatory runtime dependencies** — built purely on the Python standard library (`urllib`, `http.server`, `hashlib`, `secrets`, `json`, `dataclasses`).
- **v1 ProtoJSON contracts** — strict enums (including all 16 plugin categories), contract dataclasses, and `to_proto_json` / `from_proto_json` helpers pinned to [`suyori-project/contracts`](https://github.com/suyori-project/contracts) (`contracts.lock`).
- **Typed ConnectRPC JSON clients** — `SuyoriClient` strictly scoped to all 7 `suyori.api.v1.*` Public API services, and a strictly separated read-only `OpsClient` for all 7 `suyori.ops.v1.OpsService` RPCs.
- **Plugin runtime & live conformance harness** — `ManifestBuilder`, `PluginLifecycle`, threaded `PluginServer`, and `assert_plugin_conformance`.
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
    report = assert_plugin_conformance(server.base_url)
    print(report.manifest.id, report.health.state)
```

## Client Quickstart

```python
from suyori_sdk import OpsClient, SuyoriClient, generate_pkce_pair

pkce = generate_pkce_pair()
client = SuyoriClient("http://127.0.0.1:8080")
providers = client.auth.list_auth_providers()

ops = OpsClient("http://127.0.0.1:8081")
overview = ops.get_system_overview()
```

## Development & Validation

```bash
python3 -m compileall -q src tests
PYTHONPATH=src python3 -m unittest discover -s tests -v
```

## Documentation & Contributing

- Plugin authoring guide: [`suyori-project/docs`](https://github.com/suyori-project/docs/blob/main/developers/plugins.md).
- Contribution guidelines: [CONTRIBUTING.md](https://github.com/suyori-project/.github/blob/main/CONTRIBUTING.md).
