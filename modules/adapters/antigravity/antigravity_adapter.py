"""Translation-only Antigravity adapter for the universal orchestration bridge."""

from __future__ import annotations

from typing import Any

from starlotus_adapter import AdapterRequest, HarnessAdapter


COMMANDS = {"print", "session", "tool", "lifecycle"}


class AntigravityAdapter(HarnessAdapter):
    def translate_request(self, local_event: Any) -> AdapterRequest:
        if not isinstance(local_event, dict) or set(local_event) != {"command", "operation", "arguments", "session"}:
            raise ValueError("Antigravity event keys are not closed")
        session = local_event["session"]
        if local_event["command"] not in COMMANDS or not isinstance(session, dict) or set(session) != {"id", "state"}:
            raise ValueError("Antigravity command or session is not supported")
        return AdapterRequest(
            operation=local_event["operation"],
            payload=dict(local_event["arguments"]),
            session_id=session["id"],
            session_state=session["state"],
        )

    def translate_response(self, envelope: dict[str, Any]) -> dict[str, Any]:
        return {
            "format": "starlotus.orchestration.result",
            "operation": envelope["operation"],
            "session": dict(envelope["session"]),
            "result": dict(envelope["payload"]),
            "provider_accounting": dict(envelope["provider_accounting"]),
            "context_attribution": envelope.get("context_attribution"),
            "error": envelope.get("error"),
        }

    def rollback_signal(self) -> dict[str, Any]:
        return {"status": "runtime-unchanged", "rollback_reference": "no-live-mutation"}
