"""Minimal translation interface implemented by a harness adapter."""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Any

from .manifest import HarnessManifest


SESSION_STATES = {"new", "active", "detached", "closed", "failed"}


@dataclass(frozen=True)
class AdapterRequest:
    operation: str
    payload: dict[str, Any]
    session_id: str
    session_state: str

    def __post_init__(self) -> None:
        if (
            not isinstance(self.operation, str)
            or not self.operation
            or not isinstance(self.payload, dict)
            or not isinstance(self.session_id, str)
            or not self.session_id
            or self.session_state not in SESSION_STATES
        ):
            raise ValueError("adapter request is invalid")


class HarnessAdapter(ABC):
    """Translation-only surface; all orchestration decisions remain in the core."""

    def __init__(self, manifest: HarnessManifest):
        self.manifest = manifest
        self._ready = False

    def initialize(self, config_reference: str, data_reference: str) -> dict[str, Any]:
        """Only the manifest's own references can initialize this translator."""
        self._ready = False
        if (config_reference, data_reference) != (self.manifest.config_reference, self.manifest.data_reference):
            raise ValueError("adapter references do not match the validated manifest")
        self._ready = True
        return dict(self.readiness_signal(), runtime_changed=False)

    def shutdown(self, reason: str) -> dict[str, Any]:
        self._ready = False
        return {"status": "closed", "reason": reason, "runtime_changed": False}

    def readiness_signal(self) -> dict[str, Any]:
        return {"status": "translation-ready" if self._ready else "inactive",
                "host_verified": False, "provider_calls": 0}

    @abstractmethod
    def translate_request(self, local_event: Any) -> AdapterRequest:
        """Translate one harness-local event into a shared operation request."""

    @abstractmethod
    def translate_response(self, envelope: dict[str, Any]) -> Any:
        """Translate one shared response envelope into the harness-local form."""

    @abstractmethod
    def rollback_signal(self) -> dict[str, Any]:
        """Report the harness-local rollback reference and state only."""
