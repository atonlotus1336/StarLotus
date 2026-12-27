# One-shot repairs on five additional repositories

**Indexed retrieval found the changed file more often. Both methods solved one of 32 tasks.** The same edit passed on the same attrs issue. This study provides no evidence of a repair advantage.

[Case ledger](../modules/benchmarks/holdout_results.json) · [Earlier 30-issue comparison](PAIRED-ISSUES.md) · [Evidence overview](EVIDENCE.md)

## What the model saw

Both arms ran Qwen3 1.7B locally through Ollama. A task was the normalized subject of a historical change. The model saw up to three numbered, non-overlapping 18-line Python windows from the parent revision. The two rankings used the same package files, path and code tokens and up to 32 query terms. Keyword counted distinct shared terms. Indexed used the StarLotus MARM BM25 index. Method order alternated by issue.

Both arms got one request with seed 410, temperature zero, a 4,096-token context and a 112-token output cap. The model selected one visible line and proposed up to three replacement lines. No retries, hidden tests, reference edits, target labels or grading feedback were supplied. No operator chose which model answer to test. Both arms used the same edit restrictions. This isolates one retrieval decision. It does not exercise the complete Essentials setup, an interactive coding agent or multi-file repair.

## Results

| Project | Cases | File, keyword | File, indexed | Edit location, keyword | Edit location, indexed | Repairs, keyword / indexed |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| attrs | 8 | 6 | 7 | 4 | 5 | 1 / 1 |
| Flask | 5 | 3 | 4 | 1 | 3 | 0 / 0 |
| Jinja | 8 | 3 | 4 | 0 | 1 | 0 / 0 |
| Rich | 8 | 3 | 6 | 2 | 2 | 0 / 0 |
| Werkzeug | 3 | 1 | 1 | 0 | 0 | 0 / 0 |
| **Total** | **32** | **16** | **22** | **7** | **11** | **1 / 1** |

The file appeared only for indexed search on ten tasks and only for keyword on four. Both found it on twelve and both missed on six. The 18.75 percentage point difference is uncertain (two-sided exact paired sign test on the 14 disagreements, p = 0.18, treating tasks as independent). The five projects share conventions and some revisions share tests.

Across the 32 baselines, 37 target checks failed, 2,402 controls passed and 11 checks were skipped. Only the [attrs generator case](https://github.com/python-attrs/attrs/commit/3b0378dd66d33ebddb52be85b8c4aac6a914b1a2) passed with a model edit. A separate replay confirmed the failing base, passing reference and both passing proposals with matching edited-file hashes.

| Outcome | Keyword | Indexed |
| --- | ---: | ---: |
| Invalid proposal or syntax | 16 | 16 |
| Disallowed edit | 3 | 4 |
| No change | 3 | 2 |
| Incomplete test result | 1 | 0 |
| Unsolved without observed regression | 5 | 7 |
| At least one control regressed | 3 | 2 |
| Passed | 1 | 1 |
| Input tokens | 22,416 | 20,807 |
| Output tokens | 1,278 | 1,221 |

Only six keyword and seven indexed edits passed the proposal checks and changed the target file. Half of all responses failed basic proposal or syntax checks. A keyword edit caused a Flask teardown error, leaving that regression count unknown. Two generations reached the output limit. One transport timeout after 60 saved responses required a restart from the first missing response. No completed responses were replaced.

File coverage measures whether the three windows included the upstream implementation file. As an exploratory diagnostic, we checked whether a displayed line overlapped the upstream edit, anchoring a pure insertion to the preceding line. A match to a reference location is not necessary for a valid alternative fix. Token counts include all requests. They do not measure wall time or human review effort.

## Task selection and limits

The five projects were new to this repair comparison. Historical titles can hint at the answer and training exposure is unknown. Some tasks are feature changes. There are no newly filed private issues here. The operator had access to reference changes. One small model, one seed, task length limits and related revisions within each repository limit generalization. Do not pool these results with the GPT-OSS comparison.

The [selector](../modules/benchmarks/holdout_select.py) scans pinned non-merge history for small package changes and a changed test module. Calibration uses the same tests from the fix revision on both package versions. The base must fail at least one check and pass at least one control. The reference must pass the same checks with the same skip set. We took up to eight qualifying changes per repository. Five ambiguous Werkzeug validation or encoding tasks were excluded before inference by the [runner](../modules/benchmarks/holdout_runner.py). All 32 remaining cases count. Selection depends on platform, dependency compatibility and tests that may vary between runs.

The [scorer](../modules/benchmarks/holdout_score.py) checks hashes and prompt identity, rejects out-of-window or malformed edits and restricts new calls. The [Linux wrapper](../modules/benchmarks/holdout_sandbox.sh) runs one affected test module under a rootless user namespace, isolated network and restricted filesystem. Success requires every target and control to pass and skip status to remain stable. Missing results, changed test lists, timeouts, errors, disallowed proposals and unchanged code earn no success. A regression requires observing a previously passing check change status. Running a single module cannot establish whole-project safety.

## Reproduction

Use a disposable, credential-free Ubuntu 24.04 x86-64 VM with Python 3.12, Git, Bash, util-linux and unprivileged user namespaces. Inspect sources and tests first. Isolation reduces exposure and does not guarantee safety for arbitrary code. Use a fresh private directory under `/tmp` on native Linux storage. The runner contacts only the local Ollama endpoint. Check the recorded weights digest before starting. No model or upstream source is bundled.

[WSL/bash] From the repository root, with the pinned local model already installed

```bash
set -eu
d=$(mktemp -d /tmp/starlotus-study.XXXXXXXX)
mkdir "$d/mirrors"
python3 -m venv "$d/env"
python3 -I -S -B - "$d" <<'PY'
import json, pathlib, subprocess, sys
sys.path.insert(0, "modules/benchmarks")
from holdout_select import PROJECTS
root = pathlib.Path(sys.argv[1])
report = json.loads(pathlib.Path("modules/benchmarks/holdout_results.json").read_text())
(root / "packages.txt").write_text("\n".join(report["packages"]) + "\n")
for name, (repo, pin, _) in PROJECTS.items():
    mirror = root / "mirrors" / (name + ".git")
    subprocess.run(["git", "init", "--bare", str(mirror)], check=True)
    subprocess.run(["git", "-C", str(mirror), "fetch", "--no-tags", "--depth=1150",
                    "https://github.com/" + repo + ".git", pin], check=True)
PY
"$d/env/bin/python" -m pip install --only-binary=:all: -r "$d/packages.txt"
python3 -I -S -B modules/benchmarks/holdout_select.py "$d"
python3 -I -S -B modules/benchmarks/holdout_runner.py "$d"
python3 -I -S -B modules/benchmarks/holdout_score.py "$d"
```

Compare the freeze digest and task IDs before comparing scores. If they differ, report a new cohort. The public ledger records revisions, hashes and outcome summaries. Reproduction requires fresh inference. A deterministic seed cannot guarantee identical output across runtimes.
