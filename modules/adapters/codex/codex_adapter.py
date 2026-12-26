"""Translation-only Codex adapter for the universal orchestration bridge."""

from __future__ import annotations

from typing import Any

from starlotus_adapter import AdapterRequest, HarnessAdapter


NOTIFICATIONS = {"thread", "turn", "item", "event", "lifecycle"}


class CodexAdapter(HarnessAdapter):
    def translate_request(self, local_event: Any) -> AdapterRequest:
        if not isinstance(local_event, dict) or set(local_event) != {"notification", "operation", "input", "thread"}:
            raise ValueError("Codex event keys are not closed")
        thread = local_event["thread"]
        if local_event["notification"] not in NOTIFICATIONS or not isinstance(thread, dict) or set(thread) != {"id", "state"}:
            raise ValueError("Codex notification or thread is not supported")
        return AdapterRequest(
            operation=local_event["operation"], payload=dict(local_event["input"]),
            session_id=thread["id"], session_state=thread["state"],
        )

    def translate_response(self, envelope: dict[str, Any]) -> dict[str, Any]:
        return {
            "type": "starlotus.orchestration.result", "operation": envelope["operation"],
            "thread": dict(envelope["session"]), "result": dict(envelope["payload"]),
            "provider_accounting": dict(envelope["provider_accounting"]),
            "context_attribution": envelope.get("context_attribution"), "error": envelope.get("error"),
        }

    def rollback_signal(self) -> dict[str, Any]:
        return {"status": "runtime-unchanged", "rollback_reference": "no-live-mutation"}
