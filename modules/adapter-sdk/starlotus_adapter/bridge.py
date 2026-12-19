"""Universal bridge from harness-local events to the shared orchestration core."""

from __future__ import annotations

from dataclasses import dataclass
from functools import lru_cache
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
from typing import Any, Protocol

from .adapter import AdapterRequest, HarnessAdapter
from .manifest import HarnessManifest, ManifestError
from .negotiation import NegotiatedHarness, negotiate_harness


_ROUTER = Path(__file__).resolve().parents[2] / "adaptive-communication" / "communication.py"


@lru_cache(maxsize=1)
def _load_router(path: Path):
    # Load only the module installed beside this SDK, never a same-named host package.
    spec = spec_from_file_location("_starlotus_reply_router", path)
    if spec is None or spec.loader is None:
        raise ImportError("Reply router unavailable")
    module = module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.route


def _reply_hint(name: str, request: AdapterRequest, response: dict[str, Any]) -> str:
    if (request.operation != "message.submit" or request.payload.get("role") != "user"
            or response.get("kind") != "response" or response.get("payload", {}).get("accepted") is not True):
        return ""
    try:
        if not _ROUTER.is_file() or _ROUTER.is_symlink() or _ROUTER.parent.is_symlink():
            return ""
        return _load_router(_ROUTER)(request.payload.get("content"), name)["hint"]
    except (ImportError, OSError, SyntaxError, ValueError):
        return ""  # Optional style guidance must not block an accepted message.


class CorePort(Protocol):
    policy: Any
    handlers: dict[str, Any]

    def handle(self, envelope: dict[str, Any]) -> dict[str, Any]: ...


@dataclass(frozen=True)
class BridgeResult:
    local_response: Any
    envelope: dict[str, Any]
    provider_accounting: dict[str, Any]
    context_attribution: dict[str, Any] | None
    reply_hint: str = ""


class UniversalHarnessBridge:
    """Creates canonical envelopes while keeping adapters translation-only."""

    CORE_CAPABILITIES = {"streaming", "tools", "skills", "mcp", "memory", "retrieval"}

    def __init__(self, *, manifest: HarnessManifest, adapter: HarnessAdapter, core: CorePort):
        if adapter.manifest.fingerprint != manifest.fingerprint:
            raise ManifestError("MANIFEST_MISMATCH", "adapter and bridge manifests differ")
        self.manifest = manifest
        self.adapter = adapter
        self.core = core
        self.negotiated: NegotiatedHarness = negotiate_harness(
            manifest,
            core_protocol_versions=tuple(core.policy.protocol_versions),
            core_operations=set(core.handlers),
            core_capabilities=self.CORE_CAPABILITIES,
        )
        self._sequence = 0

    def dispatch(self, local_event: Any) -> BridgeResult:
        translated = self.adapter.translate_request(local_event)
        return self._dispatch_request(translated)

    def initialize(self, *, session_id: str) -> BridgeResult:
        self.adapter.initialize(self.manifest.config_reference, self.manifest.data_reference)
        return self._dispatch_request(
            AdapterRequest(
                operation="lifecycle.initialize",
                payload={"manifest": self.manifest.name, "supported_versions": list(self.manifest.protocol_versions)},
                session_id=session_id,
                session_state="new",
            )
        )

    def shutdown(self, *, session_id: str, reason: str) -> BridgeResult:
        result = self._dispatch_request(
            AdapterRequest(
                operation="lifecycle.shutdown",
                payload={"reason": reason},
                session_id=session_id,
                session_state="active",
            )
        )
        self.adapter.shutdown(reason)
        return result

    def _dispatch_request(self, translated: AdapterRequest) -> BridgeResult:
        if translated.operation not in self.negotiated.operations:
            raise ManifestError("OPERATION_NOT_NEGOTIATED", "adapter requested an unavailable operation")
        self._sequence += 1
        envelope: dict[str, Any] = {
            "protocol_version": self.negotiated.protocol_version,
            "message_id": f"bridge-{self._sequence:08d}",
            "kind": "request",
            "operation": translated.operation,
            "harness": {
                "name": self.manifest.name,
                "version": self.manifest.harness_version,
                "adapter_version": str(self.manifest.adapter_sdk_version),
            },
            "session": {"id": translated.session_id, "state": translated.session_state},
            "payload": dict(translated.payload),
            "extensions": {"manifest_fingerprint": self.manifest.fingerprint},
        }
        if self.manifest.authentication is not None:
            envelope["authentication"] = dict(self.manifest.authentication)
        response = self.core.handle(envelope)
        accounting = response.get("provider_accounting")
        if not isinstance(accounting, dict):
            raise RuntimeError("shared core omitted provider accounting")
        local_response = self.adapter.translate_response(response)
        hint = _reply_hint(self.manifest.name, translated, response)
        if hint and isinstance(local_response, dict):
            local_response = {**local_response, "reply_hint": hint}
        return BridgeResult(
            reply_hint=hint,
            local_response=local_response,
            envelope=response,
            provider_accounting=dict(accounting),
            context_attribution=response.get("context_attribution"),
        )
