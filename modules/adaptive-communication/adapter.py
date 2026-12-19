"""Optional host boundary. Style context stays separate from the SDK request."""
from __future__ import annotations

from communication import route


def prepare_reply(adapter, event, add_context, *, registry=None, judge=None):
    """Translate once and return an unmodified AdapterRequest to the caller.

    add_context must be a per-turn callback, never a permanent instruction writer.
    The host passes only its trusted user-submit event here.
    """
    request = adapter.translate_request(event)
    if request.operation == "message.submit" and request.payload.get("role") == "user":
        result = route(request.payload.get("content"), adapter.manifest.name, registry, judge=judge)
        if result["hint"]:
            add_context(result["hint"])
    return request
