"""Isolated session, activation, rollback, memory, and telemetry state."""

from __future__ import annotations

import hashlib
import json
import re
from threading import RLock
from collections import defaultdict
from typing import Any

from .errors import CoreError
from .policy import CorePolicy


class CoreState:
    def __init__(self, *, source_hashes=None, resolve_approval=None, promotion_checks=None):
        self.source_hashes = source_hashes
        self.resolve_approval = resolve_approval
        self.promotion_checks = dict(promotion_checks or {})
        self._lock = RLock()
        self._used_approvals = set()
        self._used_points = set()
        self._latest = {}
        self.sessions: dict[str, dict[str, Any]] = {}
        self.activation: dict[str, str] = defaultdict(lambda: "inactive")
        self.rollback_points: dict[str, tuple[str, str]] = {}
        self.memory: dict[str, list[Any]] = defaultdict(list)
        self.telemetry: list[dict[str, Any]] = []
        self.mcp_connections: set[str] = set()

    def _verify(self, payload, policy):
        # All three dependencies are bound by the embedding host, never by the caller.
        try:
            sources = dict(self.source_hashes())
            if not sources or not all(isinstance(k, str) and k and isinstance(v, str)
                                      and re.fullmatch("[a-f0-9]{64}", v) for k, v in sources.items()):
                return False
            gates = sorted(policy.required_promotion_gates)
            expected = {k: payload[k] for k in ("profile", "previous_state", "requested_state",
                                                "approval_reference", "rollback_reference")}
            expected.update(policy=policy.fingerprint, sources=sources, checks=dict.fromkeys(gates, True))
            approved = self.resolve_approval(payload["approval_reference"])
            if self.receipt(approved) != self.receipt(expected):
                return False
            for gate in gates:
                if self.promotion_checks[gate](json.loads(json.dumps(expected))) is not True:
                    return False
            return dict(self.source_hashes()) == sources
        except Exception:
            return False

    def transition_activation(self, payload: dict, policy: CorePolicy) -> dict:
        with self._lock:
            return self._transition(dict(payload), policy)

    def _transition(self, payload, policy):
        profile = payload["profile"]
        previous = payload["previous_state"]
        requested = payload["requested_state"]
        if previous not in policy.activation_states or requested not in policy.activation_states:
            raise CoreError("ACTIVATION_STATE_INVALID", "Activation state is invalid.")
        if self.activation.get(profile, "inactive") != previous:
            raise CoreError("ACTIVATION_STATE_STALE", "Previous activation state does not match.")
        if requested == "production" and not policy.production_activation_allowed:
            raise CoreError("PRODUCTION_ACTIVATION_DISABLED", "Production activation is disabled.")
        if not payload.get("approval_reference"):
            raise CoreError("APPROVAL_REQUIRED", "Activation requires an approval reference.")
        if not policy.required_promotion_gates.issubset(set(payload.get("gates", []))):
            raise CoreError("PROMOTION_GATES_INCOMPLETE", "Activation gates are incomplete.")
        rollback_reference = payload["rollback_reference"]
        approval = payload["approval_reference"]
        if not all(isinstance(v, str) and v.strip() for v in (approval, rollback_reference)):
            raise CoreError("APPROVAL_REQUIRED", "Approval and rollback references must be nonempty.")
        if rollback_reference in self._used_points or approval in self._used_approvals:
            raise CoreError("ACTIVATION_REPLAY", "References cannot be reused.")
        # A disconnected adapter may exercise the isolated shadow simulation only.
        simulated = (previous == "inactive" and requested == "shadow"
                     and self.source_hashes is None and self.resolve_approval is None
                     and not self.promotion_checks)
        if not simulated and not self._verify(payload, policy):
            raise CoreError("ACTIVATION_UNVERIFIED", "Current host approval and passing checks required.")
        self._used_points.add(rollback_reference)
        self._used_approvals.add(approval)
        old = self._latest.get(profile)
        self.rollback_points.pop(old, None)
        self._latest[profile] = rollback_reference
        self.rollback_points[rollback_reference] = (profile, previous)
        self.activation[profile] = requested
        return {"state": requested, "activated": not simulated, "scope": "IN_MEMORY_ONLY"}

    def rollback(self, payload: dict) -> dict:
        with self._lock:
            return self._rollback(payload)

    def _rollback(self, payload: dict) -> dict:
        reference = payload["rollback_reference"]
        point = self.rollback_points.get(reference)
        if point is None:
            raise CoreError("ROLLBACK_NOT_FOUND", "Rollback reference is not available.")
        profile, previous = point
        if payload["target_state"] != previous:
            raise CoreError("ROLLBACK_TARGET_INVALID", "Rollback target differs from the saved state.")
        del self.rollback_points[reference]
        del self._latest[profile]
        self.activation[profile] = previous
        return {
            "restored_state": previous,
            "verification": {"status": "IN_MEMORY_ONLY", "profile": profile, "external_verified": False},
        }

    @staticmethod
    def receipt(value: Any) -> str:
        encoded = json.dumps(value, sort_keys=True, separators=(",", ":")).encode()
        return hashlib.sha256(encoded).hexdigest()
