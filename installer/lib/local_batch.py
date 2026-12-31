"""Admission control for independent, read-only requests to host-approved local models."""
from concurrent.futures import FIRST_COMPLETED, ThreadPoolExecutor, wait
from dataclasses import dataclass
from time import perf_counter_ns


@dataclass(frozen=True)
class Capacity:
    """Total usable budget for this batch, after host reservations, in MiB and slots."""
    ram: int
    vram: int
    slots: int

    def __post_init__(self):
        if any(type(n) is not int or n < 0 for n in (self.ram, self.vram, self.slots)):
            raise ValueError("Invalid resource budget")


@dataclass(frozen=True)
class LocalModel:
    """A host registration, never populated from a prompt. Costs are per request."""
    tag: str
    levels: tuple
    ram: int
    vram: int
    slots: int = 1
    expected_ms: int = 1000

    def __post_init__(self):
        Capacity(self.ram, self.vram, self.slots)
        if (not isinstance(self.tag, str) or not self.tag.strip() or not self.ram or not self.slots
                or not isinstance(self.levels, tuple) or not self.levels
                or any(type(n) is not int or not 1 <= n <= 5 for n in self.levels)
                or type(self.expected_ms) is not int or self.expected_ms <= 0):
            raise ValueError("Invalid local registration")


def run_batch(tasks, models, capacity, plan, generate, verify, *, workers=1):
    """Plan serially. Dispatch independent jobs only. Never retry an uncertain result.

    The trusted host owns model identity, locality, timeouts, and verification.
    capacity() can lower the total ceiling between admissions. Callback errors
    during generation or verification withhold that result.
    """
    if type(workers) is not int or not 1 <= workers <= 8 or not 1 <= len(tasks) <= 128:
        raise ValueError("Choose 1-128 requests and 1-8 workers")
    if not models or any(not isinstance(m, LocalModel) for m in models):
        raise ValueError("Register local models first")
    ordered = sorted(models, key=lambda m: (m.expected_ms, m.ram, m.vram, m.tag))
    if len({m.tag for m in ordered}) != len(ordered):
        raise ValueError("Duplicate model")
    start = perf_counter_ns()
    results = [None] * len(tasks)
    pending, active = [], {}
    for i, task in enumerate(tasks):
        before = perf_counter_ns()
        guidance = plan(task)
        level = guidance["level"]
        if type(level) is not int or level not in range(1, 6) or guidance.get("lookup") == "stale":
            raise ValueError("Invalid or stale plan")
        elapsed = perf_counter_ns() - before
        pending.append((i, task, guidance, level, elapsed))

    def finish(index, status, planning, model=None, generation=0, validation=0, answer=None):
        total = perf_counter_ns() - start
        results[index] = dict(status=status, model=model, answer=answer,
                              timing=dict(plan_ns=planning, generation_ns=generation,
                                          verification_ns=validation, total_ns=total,
                                          queue_ns=total-planning-generation-validation))

    def execute(job, model):
        i, task, guidance, _, planning = job
        before = perf_counter_ns()
        try:
            reply = generate(model.tag, task, guidance)
        except Exception:
            finish(i, "generation_error", planning, model.tag, perf_counter_ns()-before)
            return
        after = perf_counter_ns()
        try:
            passed = verify(task, reply) is True
            status = "ok" if passed else "rejected"
        except Exception:
            passed, status = False, "verification_error"
        finish(i, status, planning, model.tag, after-before, perf_counter_ns()-after,
               reply if passed else None)

    with ThreadPoolExecutor(max_workers=workers) as pool:
        while pending or active:
            while pending and len(active) < workers:
                cap = capacity()
                if not isinstance(cap, Capacity):
                    raise ValueError("Missing host budget")
                running = tuple(active.values())
                if len(running) >= cap.slots:
                    break
                ram = cap.ram - sum(m.ram for m in running)
                vram = cap.vram - sum(m.vram for m in running)
                choice = next(((job, m) for job in pending for m in ordered
                               if job[3] in m.levels and running.count(m) < m.slots
                               and m.ram <= ram and m.vram <= vram), None)
                if choice is None:
                    break
                job, model = choice
                pending.remove(job)
                active[pool.submit(execute, job, model)] = model
            if not active:
                for i, _, _, level, elapsed in pending:
                    status = "capacity" if any(level in m.levels for m in models) else "unqualified"
                    finish(i, status, elapsed)
                break
            done, _ = wait(active, return_when=FIRST_COMPLETED)
            for future in done:
                future.result()
                del active[future]
    return results
