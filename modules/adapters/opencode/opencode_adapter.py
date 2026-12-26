"""Translation-only OpenCode adapter for the universal orchestration bridge."""

from __future__ import annotations

from typing import Any

from starlotus_adapter import AdapterRequest, HarnessAdapter


HOOKS = {"chat.message", "event", "tool.execute", "lifecycle"}


class OpenCodeAdapter(HarnessAdapter):
    def translate_request(self, local_event: Any) -> AdapterRequest:
        expected = {"hook", "operation", "payload", "session_id", "session_state"}
        if not isinstance(local_event, dict) or set(local_event) != expected:
            raise ValueError("OpenCode event keys are not closed")
        if local_event["hook"] not in HOOKS:
            raise ValueError("OpenCode hook is not supported")
        return AdapterRequest(
            operation=local_event["operation"],
            payload=dict(local_event["payload"]),
            session_id=local_event["session_id"],
            session_state=local_event["session_state"],
        )

    def translate_response(self, envelope: dict[str, Any]) -> dict[str, Any]:
        return {
            "hook": "starlotus.response",
            "operation": envelope["operation"],
            "session": dict(envelope["session"]),
            "body": dict(envelope["payload"]),
            "provider_accounting": dict(envelope["provider_accounting"]),
            "context_attribution": envelope.get("context_attribution"),
            "error": envelope.get("error"),
        }

    def rollback_signal(self) -> dict[str, Any]:
        return {"status": "runtime-unchanged", "rollback_reference": "no-live-mutation"}
