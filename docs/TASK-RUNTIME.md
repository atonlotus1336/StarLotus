# Local task runtime

For clients that handle multiple prompts in the same workspace, one interpreter can stay open. The default one-shot command still works. No service starts at login. Both setups keep the five levels and Auto.

## Connect a client

[Either] From the repository root or extracted Essentials directory, start a child process with private standard input and output pipes.

```text
python -IBS installer/lib/assistance.py --client codex --skills --stream
```

Send one UTF-8 JSON object per line, flush, and read one JSON line before sending the next request.

```json
{"task":"find the caller of price","level":"auto","used":240}
{"task":"validate the new boundary","level":"2"}
```

Read `plan.guidance` only for `status=ok`. A leading `[no-context]` returns `disabled`. Skip invalid requests. Discard the process on a timeout, client change, workspace change or kit update. Close stdin to exit. Replace the worker after 128 requests or an oversized line. Limit input to 64 KiB per line including the newline and 16 KiB per task. Set a timeout in the parent.

- Set the client, window, reply reserve, optional [code index](REPAIR-WORKFLOW.md#find-code-before-an-edit) and source root at launch. An explicit launch level is fixed. A request may raise the occupied token count.
- Each request reads preferences again. The process keeps up to 16 guidance plans keyed by digest and 16 scored excerpts in memory. Custom counters and supplied passages bypass plan caching. No model responses or model key/value state are cached.
- Indexed requests always rerank and check source hashes before reusing excerpts. Treat `lookup=stale` as a reason to refresh and recheck. Initial indexing parses files once, holding extracted rows until insertion. Later refreshes continue to parse only changed files.
- Within one draft review, identical bytes that passed built-in validators can skip repeated parsing. Source pinning, policy conditions and host regression controls still run. No review result authorizes a write.
- A host using one-shot hooks still pays startup on each prompt. Replaying the same client configuration does not prove a live editor has adopted a persistent process.

## Schedule local work

Use the [host API](../installer/lib/local_batch.py) for independent read-only tasks. Keep the default of one worker unless the local server and measured memory headroom support more. Host callbacks own qualification, exact installed model identity, local-only execution, timeouts and checks. Supply a total budget for the batch after reserving resources for the system and unrelated jobs. Account for resident weights and prompt buffers in per-slot estimates. Avoid counting the same running requests twice.

```python
from installer.lib import assistance
from installer.lib.local_batch import Capacity, LocalModel, run_batch
from installer.lib.task_session import Session

def run(tasks, args, approved_tag, budget, generate, verify):
    session = Session()
    models = [LocalModel(approved_tag, (1, 2), ram=2048, vram=0, slots=2)]
    return run_batch(
        tasks, models, lambda: Capacity(*budget()),
        lambda task: assistance.prepare(task, args, session=session),
        generate, verify, workers=2,
    )
```

Here `budget()` returns RAM MiB, VRAM MiB and concurrent slots. The example assumes a CPU model qualified for levels 1 and 2. Supply host measurements for each registration. The scheduler prefers lower expected latency among qualified models that fit. It refreshes the ceiling before each admission, lets existing calls finish if capacity shrinks and preserves input order. The limits are eight workers and 128 requests. Requests without a route return `capacity` or `unqualified`. A callback failure withholds the result without retry. Stop and reconcile if the host loses contact with an active batch.

`generate(tag, task, plan)` returns a draft. `verify(task, draft)` must return exactly `True`. Only use answers with status `ok`. Treat tasks and drafts as private. The numeric timing fields are safe to aggregate separately. Batch total time runs from batch submission through verification. Queue time includes waiting for other plans and slots. Stream timing covers planning and its lookup portion inside the child. Neither interface writes a metrics file.

## Measured results

The two Windows systems used the same source, with Python 3.12 on A and 3.11 on B. The baseline was the one-shot command at `8dc1785`. Measurements were taken during ordinary background activity, including tests. These small runs describe local overhead. Timing depends on machine load and interpreter startup.

### Guidance and indexing

[Either] Run `python -IBS modules/benchmarks/task_latency.py`. To compare with an earlier checkout, pass `--baseline` and the trusted path to its `installer/lib/assistance.py`.

All 360 paired plans were equal. Each client had five fixed levels and five Auto prompts, followed by the same ten requests again. The table shows median round-trip milliseconds per client. Each one-shot cell has 20 samples. Each warm cell has ten new requests that missed the plan cache. The candidate uses a private pipe.

| Client | A one-shot | A warm | B one-shot | B warm |
|---|---:|---:|---:|---:|
| Codex | 204.0 | 0.74 | 211.1 | 1.04 |
| Claude Code | 205.2 | 0.94 | 217.6 | 1.00 |
| Hermes | 204.5 | 0.98 | 207.7 | 0.92 |
| MOA | 201.6 | 0.77 | 205.4 | 0.96 |
| Pi | 220.6 | 0.71 | 214.9 | 1.05 |
| OpenCode | 207.2 | 0.75 | 206.5 | 0.90 |
| Cursor | 221.3 | 0.84 | 207.9 | 0.97 |
| Antigravity | 214.2 | 0.79 | 260.8 | 1.27 |
| DSH | 209.4 | 0.95 | 294.9 | 1.04 |

| Pooled median in ms | A | B |
|---|---:|---:|
| Launch plus first request, nine workers per system | 213.553 | 220.769 |
| One-shot | 211.168 | 214.006 |
| Warm, new | 0.812 | 1.009 |
| Warm, repeated | 0.730 | 0.841 |

Avoiding repeated startup accounts for most of the difference. A separate local adapter replay matched 91 event responses on each system, including Cursor session start. This was a replay of host hooks and client settings. No editor was driven interactively.

An index check used 24 generated Python files with 32 functions each. Seven alternating runs timed a new index, an unchanged refresh and a refresh after appending a comment to one file. Both versions reported 24, zero and one updated file respectively.

| Median ms, baseline to candidate | A | B |
|---|---:|---:|
| Build | 97.44 to 77.03 | 94.98 to 90.54 |
| Unchanged | 10.80 to 12.24 | 14.58 to 14.46 |
| One changed file | 25.81 to 18.69 | 28.56 to 32.55 |

Only initial parsing changed in the refresh path. The refresh results vary in both directions.

### Model work

[Either] Optional. Use an installed local Ollama tag and a trusted baseline checkout. Adjust the two-slot memory assumptions to fit the host before running. The command checks the local model digest before and after each trial. The harness names select client settings. All calls use the same loopback model.

```text
python -IBS modules/benchmarks/local_workload.py --model qwen3:1.7b --slots 2 --ram-mib 3072 --slot-mib 1536 --rounds 4 --repairs ../baseline/installer/lib/assistance.py --expressions ../baseline/installer/lib/assistance.py
```

The paired trial alternated order across nine client profiles, checking identical plans. Each profile received four Python range-length questions and two boundary fixes. Timing includes guidance, generation and verification. The checks evaluate the requested integer or apply an allowlisted operator to three test inputs. The model cannot supply executable code. The comparison uses a warm model, a fixed seed, temperature zero and a 32-token output limit.

| Final paired run | A one-shot | A warm | B one-shot | B warm |
|---|---:|---:|---:|---:|
| Expressions correct out of 36 | 27 | 27 | 31 | 32 |
| Median ms for all expressions | 712.2 | 520.8 | 415.8 | 193.2 |
| Median ms for the 27 pairs correct on both paths per system | 721.8 | 520.2 | 416.4 | 193.1 |
| Median generation alone in ms, all expressions | 512.0 | 520.1 | 189.5 | 192.4 |
| Fixes correct out of 18 | 4 | 5 | 0 | 0 |

The warm path had lower median expression latency for all nine profiles on each system. Startup savings explain the benefit. Generation itself was slightly slower. No repair pair passed on both paths in the final run. An earlier run of the same two fixes scored 5 and 5 on A, zero and zero on B. Identical prompts and a fixed seed did not ensure stable outputs. These are repeated examples with no evidence of improved autonomous repair.

The batch trial compared one and two outstanding requests to the same tag, with one warm-up batch then four rounds per setting in alternating order. Each batch used the same four range questions. On A, the median fell from 2,534 to 2,397 ms with 12/16 correct in each setting. On B, it fell from 795 to 747 ms with 16/16 correct in each. Two outstanding calls do not guarantee parallel execution inside the server. These small differences need replication under controlled load. Model routing across different hardware budgets was checked with simulated registrations. Only one real model was timed.

### Separate language experiment

The isolated experiment measures eight ASCII word cues in space-padded synthetic inputs. It includes fresh process startup, input, matching and output. It excludes the full selector, preferences, retrieval and model calls. Each language produced the expected bytes for every trial. One warm-up and nine timed runs per size rotated execution order. Both Linux environments used Python 3.12.3 and the same release binaries.

| System | Prompts | Python ms | Blood ms | Rust ms |
|---|---:|---:|---:|---:|
| A | 1 | 8.652 | 0.767 | 0.883 |
| A | 256 | 9.170 | 0.943 | 0.968 |
| A | 100,000 | 34.608 | 19.569 | 12.879 |
| B | 1 | 12.415 | 1.081 | 1.087 |
| B | 256 | 11.741 | 1.097 | 1.121 |
| B | 100,000 | 41.348 | 21.371 | 14.573 |

[WSL/bash] To repeat, use a new scratch directory with Blood 0.0.28 and Rust 1.75.0. Set `bench` to the absolute path of this checkout's `modules/benchmarks` directory.

```bash
blood new terms
cd terms
cp "$bench/terms.blood" main.blood
BLOOD_CPU=generic BLOOD_JOBS=2 blood build --release -o blood-trial
rustc -O "$bench/terms.rs" -o rust-trial
python3 -IBS "$bench/language_trial.py" ./blood-trial ./rust-trial
```

Blood and Rust were close on short inputs. Rust had the lowest median at 100,000 prompts. Neither compiler is needed by StarLotus. To justify a native dependency, first show a benefit on a complete task against the warm Python path.
