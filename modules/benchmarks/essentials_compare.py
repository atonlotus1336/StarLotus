"""Repeat the development comparison on reviewed public Python mirrors with equal call budgets."""
import argparse
from collections import Counter
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import autonomous as agent
import autonomous_study as study
import essentials_repair as revised
from autonomous_study import sha

POLICIES = ("keyword", "essentials", "revised")


def design(jobs, version):
    # Filter one fixed randomized schedule before inference. Never choose on outcomes.
    plan = study.freeze(jobs, "development")
    plan["schedule"] = [[fix, model, "revised" if arm=="full" else arm]
                        for fix, model, arm in plan["schedule"] if arm in {"keyword","essentials","full"}]
    plan["primary"] = ["revised", "keyword"]
    plan["secondary"] = ["revised", "essentials"]
    paths = [HERE/name for name in ("essentials_compare.py","essentials_repair.py","autonomous.py",
             "autonomous_study.py","holdout_runner.py","holdout_select.py","holdout_score.py",
             "holdout_sandbox.sh","repair_trial.py","history.py")]
    paths += list((HERE.parent/"marm").glob("*.py"))
    plan.update(runtime=version, projects=sha(agent.PROJECTS),
                code={p.name:sha(p.read_text(encoding="utf8")) for p in sorted(paths)})
    return plan


def summary(plan, rows):
    expected = {tuple(k) for k in plan["schedule"]}
    results = {}
    digest = sha(plan)
    for row in rows:
        key = tuple(row["key"])
        if (key in results or key not in expected or row["plan"] != digest
                or len(row["calls"]) != plan["calls"] or type(row["success"]) is not bool
                or row["success"] != (row["status"]=="success")
                or (row["success"] and (row["regressions"]!=0 or not row.get("patch")))):
            raise ValueError("invalid attempt")
        results[key] = row
    if len(results) != len(expected):
        return dict(complete=False, observed=len(rows), missing=len(expected)-len(rows))
    metrics = {}
    for arm in POLICIES:
        items = [x for k,x in results.items() if k[2]==arm]
        metrics[arm] = dict(attempts=len(items), passed=sum(x["success"] for x in items),
            issues=len({x["key"][0] for x in items if x["success"]}),
            selected=sum("patch" in x for x in items),
            regressed=sum(bool(x["regressions"]) for x in items),
            unknown=sum(x["regressions"] is None for x in items),
            invalid_calls=sum(c["status"]=="invalid" for x in items for c in x["calls"]),
            submitted_on_target=sum(x.get("on_target",False) for x in items),
            target_visible=sum(x["target_in_context"] for x in items),
            statuses=dict(Counter(x["status"] for x in items)),
            tokens=sum(x["tokens"] for x in items), seconds=round(sum(x["seconds"] for x in items),1),
            by_model={m:sum(x["success"] for x in items if x["key"][1]==m) for m in study.MODELS})
    return dict(complete=True, development_only=True, plan=digest, results=sha(rows),
                metrics=metrics, primary=study.paired(results,*plan["primary"]),
                secondary=study.paired(results,*plan["secondary"]))


def verify(row, captures):
    key = row["key"]
    total = 0
    for i, call in enumerate(row["calls"]):
        response = json.loads((captures/(sha(key)+f"-{i}.json")).read_bytes())
        if (sha(response)!=call["receipt"] or response["model"]!=call["served"]
                or response["model"] not in {key[1],key[1].replace("-cloud","").removesuffix(":cloud")}):
            raise ValueError("unexpected capture")
        total += response["tokens"]
    if total != row["tokens"]:
        raise ValueError("token count drift")
    if "patch" in row and set((captures/(sha(key)+".choice")).read_text().splitlines())!={row["patch"]}:
        raise ValueError("patch drift")


def compare(root, folder, approved=False):
    jobs = json.loads((root/"tasks.json").read_bytes())
    agent.PROJECTS.update(json.loads((root/"projects.json").read_bytes()))
    marker = folder/"plan.json"
    if approved:
        folder.mkdir(mode=0o700,parents=True,exist_ok=True)
        folder.chmod(0o700)
        for sub in ("captures","results"):
            (folder/sub).mkdir(exist_ok=True)
        plan = design(jobs,agent.request(11434,"version")["version"])
        if not marker.exists():
            with marker.open("x") as out:
                json.dump(plan,out,indent=2)
    else:
        plan = design(jobs,json.loads(marker.read_bytes())["runtime"])
    if plan!=json.loads(marker.read_bytes()):
        raise ValueError("locked experiment changed")
    by_fix = {j["fix"]:j for j in jobs}
    captures = folder/"captures"
    rows = []
    for key in plan["schedule"]:
        dest = folder/"results"/(sha(key)+".json")
        if not dest.exists():
            if not approved:
                continue
            fix, model, arm = key
            job = by_fix[fix]
            control = folder/("control-"+fix+".json")
            if not control.exists():
                visible = agent.tree(root,dict(job,fix=job["base"]))
                before = agent.run(root,job,visible) if job["test"] in visible else None
                with control.open("x") as out:
                    json.dump(before,out)
            if arm=="revised":
                row = revised.trial(root,job,model,captures,plan)
            else:
                row = agent.trial(root,job,model,arm,captures,plan,"")
            verify(row,captures)
            with dest.open("x") as out:
                json.dump(row,out)
            print(len(rows)+1, "of", len(plan["schedule"]),flush=True)
        row = json.loads(dest.read_bytes())
        if row["key"]!=key:
            raise ValueError("attempt mismatch")
        verify(row,captures)
        rows.append(row)
    return summary(plan,rows)


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("root",type=Path)
    cli.add_argument("output",type=Path)
    cli.add_argument("--public-source-approved",action="store_true",
                     help="run or resume hosted inference on approved public sources")
    args=cli.parse_args()
    print(json.dumps(compare(args.root.resolve(),args.output.resolve(),args.public_source_approved),indent=2))
