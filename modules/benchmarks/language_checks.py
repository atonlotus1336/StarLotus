"""Run reviewed, dependency-free source and test pairs in pinned rootless Linux containers."""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import tempfile

# Local image IDs (linux/amd64), never remote names for execution.
IMAGES = {
    "Python": ("89566be1960185b4cdb3d5c2173d134ad681de75909305f41d554cfeca76aa13",
               "source.py", "test.py", "python -B -S test.py"),
    "JavaScript/TypeScript": ("c96c11305a41cdebda62f4480db5a0603f737cb7eca27bd4646fd4d6496784b8",
                              "source.mjs", "test.mjs", "node --test test.mjs"),
    "Go": ("ebe4e0721205a049b6806724e1ccb05c99e334b1dc1f59e0729b31130bce3aed",
           "source.go", "source_test.go", "GOPROXY=off go test source.go source_test.go"),
    "Rust": ("657a0afa845621c92e5fbe5bbcfdd0f38fc8ac517bf12c4bc3e6a440813d7b82",
             "source.rs", "test.rs", "rustc --edition 2021 --test test.rs -o /tmp/check && /tmp/check"),
    "C#": ("5e56dd94b4c204b3200bed961df592f0e4643ded54f021814d9eb6ab8c264e73",
           "Source.cs", "Program.cs", "set --; for f in /usr/share/dotnet/packs/Microsoft.NETCore.App.Ref/*/ref/net8.0/*.dll; "
           "do set -- \"$@\" \"-r:$f\"; done; "
           "dotnet /usr/share/dotnet/sdk/*/Roslyn/bincore/csc.dll -nologo -out:Check.dll \"$@\" *.cs && "
           "dotnet Check.dll"),
}

PROJECT = json.dumps({"runtimeOptions":{"tfm":"net8.0","framework":{
    "name":"Microsoft.NETCore.App","version":"8.0.0"}}})


def checksum(text):
    return hashlib.sha256(text.encode()).hexdigest()


def check(language, source, tests):
    """No access to a checkout, network, user profile or mutable test tree."""
    image, filename, spec, cmd = IMAGES[language]
    if not all(isinstance(t,str) and 0 < len(t.encode()) <= 500_000 for t in (source, tests)):
        raise ValueError("require bounded UTF-8 inputs")
    if os.geteuid() == 0 or subprocess.check_output(
            ["podman","info","--format","{{.Host.Security.Rootless}}"],
            timeout=20).strip() != b"true":
        raise ValueError("rootless Podman required")
    with tempfile.TemporaryDirectory() as folder:
        # Only two reviewed inputs and a constant runtime definition are mounted.
        path = Path(folder)
        for name, text in [(filename,source),(spec,tests),("Check.runtimeconfig.json",PROJECT)]:
            (path/name).write_text(text,encoding="utf8")
            (path/name).chmod(0o444)
        path.chmod(0o755)
        command = ["podman","run","--rm","--pull=never","--network=none","--read-only",
                   "--cap-drop=all","--security-opt=no-new-privileges","--pids-limit=128",
                   "--memory=1g","--cpus=1","--user=65534","--workdir=/tmp","--timeout=100",
                   "--tmpfs=/tmp:rw,exec,nosuid,nodev,size=700m","--env=HOME=/tmp",
                   "--env=DOTNET_CLI_TELEMETRY_OPTOUT=1","--env=DOTNET_NOLOGO=1",
                   "--env=DOTNET_PROCESSOR_COUNT=1","--env=GOMAXPROCS=1",
                   "--volume="+folder+":/case:ro","--entrypoint=/bin/sh", image,
                   "-ec","cp /case/* /tmp/; "+cmd]
        with tempfile.TemporaryFile() as log:
            proc = subprocess.run(command,stdout=log,stderr=subprocess.STDOUT,timeout=125)
            log.seek(0)
            output = log.read(262145)
    if len(output)>262144 or proc.returncode not in (0,1,101):
        raise RuntimeError("test process unavailable, exit "+str(proc.returncode))
    return dict(language=language, image=image, source=checksum(source), tests=checksum(tests),
                passed=proc.returncode==0, output=hashlib.sha256(output).hexdigest(),
                marker=b"STARLOTUS_TARGET_FAILED" in output)


def calibrate(language, base, reference, target, control):
    """Require an actual assertion failure plus an unaffected control on the base."""
    if base == reference or target == control:
        raise ValueError("no discriminating change")
    results = [check(language,code,suite) for code in (base,reference) for suite in (target,control)]
    if ([x["passed"] for x in results] != [False,True,True,True] or not results[0]["marker"]):
        raise ValueError("expected red target, green control, then both green")
    return results


def grade(language, candidate, target, control, receipts):
    if (len(receipts)!=4 or [r["passed"] for r in receipts]!=[False,True,True,True]
            or not receipts[0]["marker"] or any(r["image"]!=IMAGES[language][0]
            or r["language"]!=language or r["tests"]!=checksum((target,control)[i%2])
            for i,r in enumerate(receipts))):
        raise ValueError("wrong environment or checks")
    result = [check(language,candidate,suite) for suite in (target,control)]
    return dict(success=all(r["passed"] for r in result),regression=not result[1]["passed"],checks=result)


def smoke():
    fixtures={
        "Python": ("def step(n): return n+0",
            "from source import step\nassert step(2)==3, 'STARLOTUS_TARGET_FAILED'",
            "from source import step\nassert step(1)>0"),
        "JavaScript/TypeScript": ("export function step(n){return n+0;}",
            "import {step} from './source.mjs'; if (step(2)!==3) throw Error('STARLOTUS_TARGET_FAILED');",
            "import {step} from './source.mjs'; if(typeof step(0)!=='number') throw Error();"),
        "Go": ("package calc\nfunc step(n int) int {return n+0}",
            'package calc\nimport "testing"\nfunc TestT(t *testing.T){if step(2)!=3{t.Error("STARLOTUS_TARGET_FAILED")}}',
            'package calc\nimport "testing"\nfunc TestC(t *testing.T){if step(1)<=0{t.Fail()}}'),
        "Rust": ("pub fn step(n:i32)->i32 {n+0}",
            'mod source;\n#[test] fn target(){assert!(source::step(2)==3,"STARLOTUS_TARGET_FAILED");}',
            'mod source;\n#[test] fn control(){assert!(source::step(1)>0);}'),
        "C#": ("public class Calc {public static int Step(int n)=>n+0;}",
            'if(Calc.Step(2)!=3){System.Console.WriteLine("STARLOTUS_TARGET_FAILED");return 1;} return 0;',
            'return Calc.Step(1)>0 ? 0 : 1;')
    }
    for language,(base,target,control) in fixtures.items():
        reference=base.replace("n+0","n+1")
        print(language,flush=True)
        results=calibrate(language,base,reference,target,control)
        print(json.dumps(results),flush=True)


if __name__=="__main__":
    smoke()
