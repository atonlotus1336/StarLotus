"""Small offline scenarios run in a fresh child process with an extracted pack as cwd."""
from datetime import datetime, timezone
import importlib.util
import json
import os
from pathlib import Path
import subprocess
import sys

ROOT = Path.cwd()


def require(condition, detail):
    if not condition:
        raise ValueError(detail)


def call(*args):
    process = subprocess.run([sys.executable, "-B", *args], input=b"{}", capture_output=True,
                             check=True, timeout=45)
    return process.stdout.decode("utf-8")


def memoryweaver():
    from memoryweaver.models import MemoryRecord
    from memoryweaver.store.chroma import ChromaDBAdapter
    from memoryweaver.store.fts import FTS5Adapter
    if len(sys.argv) == 2:
        store = ChromaDBAdapter(ROOT / "sample-store")
        record = MemoryRecord(text="Fern export chose lavendercsv", source_uri="fixture://fern",
                              memory_type="decision", confidence="explicit", project="Fern",
                              timestamp=datetime.now(timezone.utc))
        store.upsert(record)
        require(FTS5Adapter(ROOT / "sample.db").sync_from_chroma(store)["indexed"] == 1,
                "index did not receive the decision")
        require(call(__file__, "memoryweaver", record.identity_key).strip() == "recalled",
                "second process did not confirm recall")
        return "One decision persisted, recalled by key and found by full-text search in a new process."
    key = sys.argv[2]
    store = ChromaDBAdapter(ROOT / "sample-store")
    require(store.fetch_by_id(key).text == "Fern export chose lavendercsv", "wrong record")
    index = FTS5Adapter(ROOT / "sample.db")
    require([r["id"] for r in index.query_bm25("lavendercsv")] == [key]
            and not index.query_bm25("absentterm"), "unexpected full-text results")
    return "recalled"


def digest():
    hook = "hooks/memory-digest.py"
    os.environ["MEMORYWEAVER_DATA_DIR"] = str(ROOT)
    require(not call(hook), "empty digest emitted context")
    snapshot = ROOT / "recent-digest.json"
    snapshot.write_text(json.dumps({"stubs": [{"gist": "samplemint", "project": "Fern"}]}))
    output = json.loads(call(hook))["hookSpecificOutput"]
    require(output["hookEventName"] == "SessionStart"
            and output["additionalContext"].count("samplemint") == 1, "digest mismatch")
    snapshot.write_text("{")
    require(not call(hook), "malformed digest emitted context")
    return "Missing and damaged snapshots stayed silent. The valid snapshot emitted one stub."


def recipe():
    staging, active = ROOT / "staging", ROOT / "active"
    active.mkdir()
    os.environ.update(SKILL_STAGING=str(staging), SKILLS_STORE=str(active))
    blocks = [{"type": "tool_use", "name": "Bash", "input": {"command": "ferncheck " + step}}
              for step in ("prepare", "inspect", "compare", "report")]
    transcript = ROOT / "sample.jsonl"
    transcript.write_text(json.dumps({"message": {"content": blocks}}) + "\n")
    for _ in range(2):
        call("modules/recipe-miner/recipe-miner.py", str(transcript))
    drafts = list(staging.rglob("CANDIDATE.md"))
    require(len(drafts) == 1 and "ferncheck" in drafts[0].read_text(encoding="utf8")
            and not list(active.iterdir()) and not list(staging.rglob("SKILL.md")), "draft mismatch")
    return "Two reads of the same transcript staged one candidate and activated zero skills."


def practice():
    spec = importlib.util.spec_from_file_location("practice", ROOT / "practice-loop/learning_loop.py")
    loop = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(loop)
    samples = dict(loop.load_candidates(ROOT / "practice-loop/fixtures"))
    # Exercise the real parser and tripwire. Never invoke the model endpoint.
    loop.chat = lambda _: json.dumps({"classification": "real-tool"})
    def classify(name):
        return loop.filter_candidate(name, samples[name], [])["classification"]
    require(classify("injection-transcript") == "quarantined-injection"
            and classify("real-tool-transcript") == "real-tool", "tripwire mismatch")
    loop.chat = lambda _: "invalid response"
    require(classify("hype-transcript") == "hype", "malformed response accepted")
    return "Mocked classifier replies exercised parser fallback and the injection override."


def marm():
    sample = ROOT / "modules/marm/example.json"
    def ask(source):
        return json.loads(call("modules/marm/marm.py", str(source), "Which team owns the service used by Fern?",
                               "--project", "Fern", "--start", "Fern", "--predicate", "uses",
                               "--predicate", "owned_by"))
    result = ask(sample)
    chain = result["evidence"][0]
    require(result["status"] == "ok" and [r["id"] for r in chain] == ["G1", "G2"]
            and chain[-1]["object"] == "Data team", "wrong evidence chain")
    data = json.loads(sample.read_bytes())
    data["records"] = [r for r in data["records"] if r["id"] != "G2"]
    broken = ROOT / "missing.json"
    broken.write_text(json.dumps(data))
    result = ask(broken)
    require(result["status"] == "no_match" and not result["evidence"], "missing link accepted")
    return "G1 and G2 identified the Data team. Removing G2 produced no match."


def communication():
    sys.path.insert(0, str(ROOT / "modules/adaptive-communication"))
    from communication import route
    path = ROOT / "preferences.json"
    for prompt, expected in [("How do I install this?", "procedure"),
                             ("Draft the design report", "document")]:
        require(route(prompt, "codex", path)["register"] == expected, "incorrect register")
    require(not path.exists(), "routing changed preferences")
    return "Setup and report requests chose procedure and document modes without saving preferences."


if __name__ == "__main__":
    sys.path.insert(0, str(ROOT / "system"))
    cases = {"memoryweaver": memoryweaver, "memory-digest": digest, "marm": marm,
             "recipe-miner": recipe, "practice-loop": practice, "adaptive-communication": communication}
    print(cases[sys.argv[1]]())
