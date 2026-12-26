"""Export one offline component from the verified worker pack or source tree."""
import argparse
import hashlib
import io
import json
from pathlib import Path
from zipfile import ZipFile, ZipInfo

ROOT = Path(__file__).resolve().parent
NOTICES = ("LICENSE", "THIRD-PARTY-NOTICES.md", "PRIVATE-DISTRIBUTION.md")
COMMON = {"worker_port/contracts.py", "worker_port/local.py", "COMPONENTS.md"}
GIT = {"worker_port/__init__.py", "worker_port/git_snapshot.py",
       "worker_port/worker_transport.py", "requirements.txt",
       "worker_port/schemas/remote-worktree-receipt.schema.json",
       "worker_port/schemas/external-status-event.schema.json"}
CHOICES = {
    "transport": GIT | {"verify.py"},
    "broker": {"worker_port/broker.py"},
    "verifier": GIT | {"worker_port/verifier.py"},
    "runtime": GIT | {"worker_port/runtime.py", "worker_port/broker.py", "worker_port/usage.py"},
    "mcp": {"worker_port/mcp.py", "worker_port/usage.py"},
    "usage": {"worker_port/usage.py"},
}


def bundle(component, root=ROOT):
    names = COMMON | CHOICES[component]
    if component != "transport":
        names |= {"check_components.py", "demo.py"}
    source = json.loads((root / "PROVENANCE.json").read_bytes())
    pins = source["component_sha256"]
    files = {}
    for name in sorted(names | set(NOTICES)):
        path = (root.parents[1] if name in NOTICES else root) / name
        content = path.read_bytes()
        if hashlib.sha256(content).hexdigest() != pins[name]:
            raise ValueError("Source changed: " + name)
        files[name] = content
    if component == "transport":
        files["PROVENANCE.json"] = (root / "PROVENANCE.json").read_bytes()
    if not GIT.issubset(names):
        files["worker_port/__init__.py"] = b'"""StarLotus standalone component."""\n'
        files["requirements.txt"] = b"# Standard library only\n"
    test = "verify.py" if component == "transport" else "check_components.py"
    install = ("Use Git and Python 3.11+. In a virtual environment run "
               "`python -m pip install -r requirements.txt`." if GIT.issubset(names)
               else "Use Python 3.11+. Only its standard library is required.")
    files["START.md"] = (f"# StarLotus {component}\n\n{install}\n\n"
                         f"[PowerShell or bash]\n\n    python -B {test}\n\n"
                         "Run from the extracted folder. Keep this folder as a unit. "
                         "See [the component guide](COMPONENTS.md) for examples and limits. "
                         "The full demo requires the combined pack.\n").encode()
    selection = {"component": component, "sha256": {
        name: hashlib.sha256(data).hexdigest() for name, data in sorted(files.items())}}
    files["component.json"] = json.dumps(selection, indent=2, sort_keys=True).encode()
    output = io.BytesIO()
    with ZipFile(output, "w") as archive:
        for name, content in sorted(files.items()):
            info = ZipInfo("starlotus-" + component + "/" + name)
            info.create_system = 3
            info.external_attr = 0o644 << 16
            archive.writestr(info, content)
    return output.getvalue()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("component", choices=CHOICES)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--apply", action="store_true")
    args = parser.parse_args()
    payload = bundle(args.component)
    if args.apply:
        with args.output.open("xb") as output:
            output.write(payload)
    print("Exported" if args.apply else "Preview", args.output, hashlib.sha256(payload).hexdigest())
