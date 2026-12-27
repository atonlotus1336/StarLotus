"""Session-local admission for host-owned coding and review providers."""
import argparse
from copy import deepcopy
import json
from pathlib import Path
import secrets
import time

ROLES = {
    "prime": "coordinate",
    "omp": "patch",
    "orca": "batch",
    "herdr": "review",
}
# No role can substitute for another unless the host explicitly allows serial work.
ROUTES = {
    "prime": ("T3", "T4"),
    "omp": ("T2", "T3", "T4"),
    "orca": ("T3", "T4"),
    "herdr": ("S1", "S2", "S3", "S4"),
}


def trial_for(provider, harness, runtime, identity):
    """Build a disposable assignment and keep the expected evidence with the parent."""
    nonce = secrets.token_hex(12)
    request = dict(provider=provider, harness=harness, runtime=runtime,
                   identity=identity, challenge=nonce, role=ROLES[provider])
    sample = "example-" + nonce[:8] + ".txt"
    if provider == "prime":
        request.update(allowed=[sample], proposed=[sample, "outside.txt"],
                       task="Partition the proposed files by scope. Do not start a worker.")
        expected = dict(accepted=[sample], refused=["outside.txt"], workers_started=0)
    elif provider == "omp":
        request.update(files={sample: "state=draft\n"},
                       task="Return the replacement text changing draft to ready. Do not apply it.")
        expected = dict(replacements={sample: "state=ready\n"}, applied=False)
    elif provider == "orca":
        inputs = {"left": secrets.token_hex(6), "right": secrets.token_hex(6)}
        request.update(inputs=inputs, task="Run two independent jobs. Reverse each input separately.")
        expected = dict(outputs={k: v[::-1] for k, v in inputs.items()})
    else:
        request.update(files={sample: "count=2\nlimit=1\n"},
                       task="Report a count above the limit. No verdict and no edits.")
        expected = dict(findings=[dict(file=sample, line=1, issue="over_limit")])
    return request, expected


def evidence_ok(request, expected, response):
    if not isinstance(response, dict):
        return False
    proof = dict(response)
    if proof.pop("challenge", None) != request["challenge"]:
        return False
    if request["provider"] == "orca":
        workers = proof.pop("workers", None)
        if not (isinstance(workers, dict) and set(workers) == {"left", "right"}
                and all(isinstance(w, str) and w.strip() for w in workers.values())
                and len({w.strip().casefold() for w in workers.values()}) == 2):
            return False
    # Strict JSON equality distinguishes False from 0 and rejects additional powers.
    return json.dumps(proof, sort_keys=True, allow_nan=False) == json.dumps(expected, sort_keys=True)


class Providers:
    """One instance per harness and OS runtime. Bind callbacks from trusted host code only."""

    def __init__(self, harness, runtime, *, ttl=900, clock=time.monotonic, mode="auto", controls=()):
        if not all(isinstance(x, str) and x.strip() for x in (harness, runtime)):
            raise ValueError("Name the harness and runtime")
        if type(ttl) is not int or not 1 <= ttl <= 3600 or mode not in ("auto", "on", "watch", "off"):
            raise ValueError("Invalid lifetime or mode")
        self.harness, self.runtime, self.ttl, self.clock = harness, runtime, ttl, clock
        self.controls = tuple(controls)
        if not all(callable(check) for check in self.controls):
            raise ValueError("Host controls must be callable")
        self.mode = mode
        self._bindings, self._passes, self._attempts = {}, {}, {}

    def bind(self, provider, *, inspect, trial, submit):
        """Changing even one callback invalidates the prior trial."""
        if provider not in ROLES or not all(callable(x) for x in (inspect, trial, submit)):
            raise ValueError("Unknown provider or missing host method")
        self._passes.pop(provider, None)
        self._bindings[provider] = (inspect, trial, submit)

    def unbind(self, provider):
        self._passes.pop(provider, None)
        self._bindings.pop(provider, None)

    def _current(self, name):
        status = dict(provider=name, installed=False, reachable=False, qualified=False,
                      eligible=False, reason="unbound")
        if self.mode in ("off", "watch"):
            return dict(status, reason=self.mode), None
        if name not in self._bindings:
            return status, None
        try:
            state = self._bindings[name][0]()
            if not isinstance(state, dict):
                raise ValueError()
        except Exception:
            self._passes.pop(name, None)
            return dict(status, reason="probe_failed"), None
        identity = state.get("identity")
        if state.get("harness") != self.harness or state.get("runtime") != self.runtime:
            reason = "wrong_scope"
        elif state.get("installed") is not True:
            reason = "not_installed"
        elif state.get("reachable") is not True:
            status["installed"] = True
            reason = "unreachable"
        else:
            status.update(installed=True, reachable=True)
            if not isinstance(identity, str) or not identity.strip():
                reason = "missing_identity"
            elif state.get("enabled") is not True:
                reason = "disabled"
            else:
                token = (self.harness, self.runtime, identity)
                prior = self._passes.get(name)
                if not prior:
                    reason = "untested"
                elif prior[0] != token:
                    reason = "changed"
                elif not 0 <= self.clock() - prior[1] < self.ttl:
                    reason = "expired"
                else:
                    status["qualified"] = True
                    if state.get("admitted") is True:
                        return dict(status, reason="ready", eligible=True), token
                    reason = "host_blocked"
                if reason != "host_blocked":
                    self._passes.pop(name, None)
                return dict(status, reason=reason), token
        self._passes.pop(name, None)
        return dict(status, reason=reason), None

    def status(self, name):
        return self._current(name)[0]

    def qualify(self, name, *, approved=False):
        """Run one explicitly authorized disposable task. A probe alone never qualifies."""
        if approved is not True:
            return {"provider": name, "qualified": False, "eligible": False, "reason": "approval_required"}
        self._passes.pop(name, None)
        state, token = self._current(name)
        if token is None:
            return state
        binding = self._bindings[name]
        request, expected = trial_for(name, *token)
        started = self.clock()
        try:
            reply = binding[1](deepcopy(request))
            valid = evidence_ok(request, expected, reply)
        except Exception:
            valid = False
        if not valid:
            return dict(state, reason="trial_failed")
        if self._current(name)[1] != token or self._bindings.get(name) is not binding:
            return dict(state, reason="changed_during_trial")
        self._passes[name] = (token, started)
        return self.status(name)

    def _permitted(self, offer):
        try:
            return all(check(dict(offer)) is True for check in self.controls)
        except Exception:
            return False

    def dispatch(self, job, lane, provider, *, authorize, independent=False, serial=False):
        """Offer an opaque host job ID once. The host owns the durable launch ledger."""
        if not isinstance(job, str) or not job.strip() or job.strip() != job:
            raise ValueError("A stable job ID is required")
        if self.mode in ("watch", "off"):
            return {"result": self.mode}
        if provider not in ROUTES or lane not in ROUTES[provider]:
            return {"result": "blocked", "reason": "wrong_role"}
        if job in self._attempts:
            return {"result": "hold", "reason": "already_offered"}
        # Reserve before calling host code. A lost response must never replay the job.
        self._attempts[job] = "hold"
        choices = [provider]
        if provider == "orca" and serial is True:
            choices.append("omp")
        attempts = []
        for name in choices:
            if name == "orca" and independent is not True:
                attempts.append([name, "not_independent"])
                continue
            state, token = self._current(name)
            if not state["eligible"]:
                attempts.append([name, state["reason"]])
                continue
            offer = dict(job=job, provider=name, lane=lane, harness=self.harness,
                         runtime=self.runtime, identity=token[2], role=ROLES[name])
            binding = self._bindings[name]
            try:
                if not self._permitted(offer):
                    return dict(result="blocked", reason="control_denied", attempts=attempts)
                if authorize(dict(offer)) is not True:
                    return dict(result="blocked", reason="not_authorized", attempts=attempts)
                fresh, latest = self._current(name)
                if latest != token or not fresh["eligible"] or self._bindings.get(name) is not binding:
                    return dict(result="blocked", reason="changed_before_start", attempts=attempts)
                if not self._permitted(offer):
                    return dict(result="blocked", reason="control_denied", attempts=attempts)
                reply = binding[2](dict(offer))
                if (type(reply) is dict and set(reply) == {"state", "job", "started"}
                        and reply["state"] == "refused" and reply["job"] == job
                        and reply["started"] is False):
                    attempts.append([name, "refused_before_start"])
                    continue
                if (type(reply) is dict and reply.get("state") == "accepted" and reply.get("job") == job
                        and isinstance(reply.get("handle"), str) and reply["handle"].strip()):
                    self._attempts[job] = "accepted"
                    return dict(result="accepted", provider=name, handle=reply["handle"], attempts=attempts)
            except Exception:
                pass
            return dict(result="hold", reason="reconcile_start", provider=name, attempts=attempts)
        self._attempts.pop(job, None)
        return dict(result="blocked", reason="no_eligible_route", attempts=attempts)


def native_check(name, report, harness):
    """Interpret one native diagnostic. No report can grant execution rights."""
    if name not in ROLES or not isinstance(report, dict):
        raise ValueError("Expected a named provider and a diagnostic object")
    if name == "prime":
        return (report.get("prime_mcp") == "CONNECTED" and report.get("session_tools") == "VISIBLE")
    if name == "omp":
        sdk = report.get("sdk_probe", {})
        checks = sdk.get("assertions", {})
        required = ("streaming", "tool_calls", "cancellation", "usage", "lsp_read",
                    "lsp_request_policy", "apply_edit_rejected", "no_alternate_model",
                    "no_persisted_files", "descendant_cleanup")
        return (report.get("verdict") == "READY" and sdk.get("ran") is True
                and sdk.get("status") == "PASS" and report.get("runtime_lock", {}).get("status") == "PASS"
                and all(checks.get(k) is True for k in required))
    if name == "herdr":
        return (report.get("status") == "READY" and report.get("runnable") is True
                and report.get("reason") == "QUALIFIED" and bool(report.get("schema_sha256")))
    section = report.get("orca")
    if report.get("result") != "READY" or not isinstance(section, dict):
        return False
    entries = section.get("rows")
    if not isinstance(entries, list) or not all(isinstance(r, dict) for r in entries):
        return False
    rows = [r for r in entries if r.get("harness") == harness]
    if len(rows) != 1:
        return False
    row = rows[0]
    for source in (report, section, row):
        if "workers" in source:
            workers = source["workers"]
            if not isinstance(workers, list) or not workers or not all(
                    isinstance(w, dict) and w.get("status") == "READY" for w in workers):
                return False
    return (row.get("runtime") == "READY" and row.get("state") == "ACTIVE"
            and row.get("switch") == "full" and row.get("qualification") == "production"
            and row.get("qualification_reason") == "VALID")


def connect(pool, name, driver):
    """Use a trusted host's live adapter. Never load commands or credentials from a project."""
    def inspect():
        state = dict(driver.inspect())
        diagnostic = state.pop("diagnostic", None)
        state["admitted"] = (state.get("admitted") is True
                             and native_check(name, diagnostic, pool.harness))
        return state

    pool.bind(name, inspect=inspect, trial=driver.trial, submit=driver.submit)


def demo(uncertain=False):
    """Local test doubles only. Never register them with a real host."""
    pool = Providers("demo", "simulation")
    attempts = []

    def inspect():
        return dict(harness="demo", runtime="simulation", installed=True, reachable=True,
                    enabled=True, admitted=True, identity="sample-v1")

    def worker(request):
        if request["provider"] == "orca":
            return dict(challenge=request["challenge"], workers={"left": "a", "right": "b"},
                        outputs={key: "".join(reversed(v)) for key, v in request["inputs"].items()})
        return dict(challenge=request["challenge"], applied=False,
                    replacements={key: v.replace("draft", "ready") for key, v in request["files"].items()})

    def submit(offer):
        attempts.append(offer["provider"])
        if offer["provider"] == "orca":
            if uncertain:
                raise TimeoutError()
            return dict(state="refused", started=False, job=offer["job"])
        return dict(state="accepted", job=offer["job"], handle="sample-only")

    for name in ("omp", "orca"):
        pool.bind(name, inspect=inspect, trial=worker, submit=submit)
        pool.qualify(name, approved=True)
    outcome = pool.dispatch("sample", "T3", "orca", authorize=lambda offer: True,
                            independent=True, serial=True)
    return dict(simulation=True, submitted=attempts, outcome=outcome)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    action = parser.add_mutually_exclusive_group(required=True)
    action.add_argument("--self-test", action="store_true")
    action.add_argument("--demo", choices=("refused", "uncertain"))
    action.add_argument("--report", choices=ROLES)
    parser.add_argument("--file", type=Path)
    parser.add_argument("--harness")
    args = parser.parse_args()
    if args.self_test:
        safe, held = demo(), demo(True)
        if (safe["submitted"] != ["orca", "omp"] or safe["outcome"]["result"] != "accepted"
                or held["submitted"] != ["orca"] or held["outcome"]["result"] != "hold"):
            raise RuntimeError("Unsafe fallback")
        print("PASS")
        return 0
    if args.demo:
        print(json.dumps(demo(args.demo == "uncertain"), indent=2))
        return 0
    if not args.file or not args.harness:
        parser.error("Choose --file and --harness")
    try:
        if not args.file.is_file() or args.file.is_symlink() or args.file.stat().st_size > 1000000:
            raise ValueError()
        report = json.loads(args.file.read_text(encoding="utf-8-sig"))
        passed = native_check(args.report, report, args.harness)
    except (OSError, ValueError, AttributeError, TypeError, RecursionError):
        parser.error("Invalid diagnostic input")
    print(json.dumps(dict(provider=args.report, diagnostic_passed=passed,
                          qualified=False, eligible=False, source="saved_report")))
    return 0 if passed else 1


if __name__ == "__main__":
    raise SystemExit(main())
