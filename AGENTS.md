# Repository Instructions (`sdk-python`)

## Scope
Official Python SDK (`suyori-sdk` / `suyori_sdk`) providing v1 ProtoJSON contract models, RFC 7636 PKCE helpers, redacted secret file loading, typed ConnectRPC JSON clients (`SuyoriClient`, read-only `OpsClient`), a ConnectRPC `PluginServer`, and a live conformance harness aligned with `suyori-project/contracts`.

## Rules
- Preserve `MIT OR Apache-2.0` licensing and keep mandatory runtime dependencies strictly empty (Python 3.11+ standard library only).
- Keep `SuyoriClient` strictly scoped to the 7 `suyori.api.v1.*` Public API services and keep `OpsClient` strictly read-only (`suyori.ops.v1.OpsService` allowlist only).
- Never place server domain policies (sync conflict resolution, release ranking, playback guardrails) in the SDK; keep helpers focused on wire contracts, lifecycle, transport, and conformance.
- Never log, format, or expose secret values in error messages, `__repr__`, or `__str__`.
- Remain strictly protocol-generic; never reference private repositories or non-generic third-party providers.

## Validation & Workflow
- Run `PYTHONPATH=src python3 -m unittest discover -s tests -v` and `python3 -m compileall -q src tests` before pushing.
- Sign commits (`git commit -S`) and keep history linear against protected `main`.
