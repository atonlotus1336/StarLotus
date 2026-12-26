"""Host policy for one-use local capabilities. Never expose this object to workers."""
from .contracts import LedgerError, TERMINAL
from .local import LocalBroker, LocalTool


class CapabilityBroker:
    """An explicit allowlist for one job. Targets carry versioned tool names."""

    def __init__(self, ledger, job_id, tools: dict[str, LocalTool], *, allowed=()):
        self.ledger = ledger
        self.job_id = job_id
        self.allowed = frozenset(allowed)
        if not self.allowed.issubset(tools):
            raise LedgerError("policy refers to an unknown tool")
        self._broker = LocalBroker(ledger, {k: tools[k] for k in self.allowed})

    def _check(self, alias):
        if alias not in self.allowed or self.ledger.get(self.job_id)["status"] in TERMINAL:
            raise LedgerError("tool or job refused")

    def approve(self, alias, arguments):
        self._check(alias)
        return self._broker.grant(self.job_id, alias, arguments)

    def revoke(self, request_id):
        with self.ledger._connect() as db:
            changed = db.execute("UPDATE local_grants SET claimed=1 WHERE request_id=? "
                                 "AND job_id=? AND claimed=0", (request_id, self.job_id))
            if changed.rowcount != 1:
                raise LedgerError("no open grant for this job")
            self.ledger._event(db, self.job_id, "revoked", {"request_id": request_id})

    def call(self, request_id, alias, arguments):
        self._check(alias)
        return self._broker.dispatch(request_id, self.job_id, alias, arguments)
