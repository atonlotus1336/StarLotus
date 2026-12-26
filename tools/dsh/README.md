# Check a DeepSeek Harness search

Use this from the full StarLotus checkout or full bundle. Python 3.11+
with SQLite FTS5 is enough for the offline check. Run commands from the
StarLotus root.

## Start offline

[PowerShell or bash]

    python -I -S -B tools/dsh/verify.py

The check builds a disposable Fern index, starts the read-only server over
stdio, lists tools and requests `spreadsheets`. Expect `mode` to be
`offline`, `attempts` to contain `pass`, and a citation for `D-17` with the
SHA-256 of [the input file](../../modules/marm/example.json). This stage
requires no client, model, credentials or network.

## Use a dedicated headless profile

Only run live checks with a trusted runtime, profile and authorized model
account. Model usage is subject to your provider's terms and charges.
The check uses your current DeepSeek Harness home and the provider selected
by your settings. It never installs packages, registers a persistent MCP
server or switches providers. The client can retain ordinary session logs.

Tested with Node 22.23.1 and both `@deepseek-ai/dsh` and
`@deepseek-ai/dsh-mcp-client` at `0.1.2-alpha.4`. Point `--live` at the
trusted npm directory containing `node_modules` with those packages and
their dependencies. The CLI must support the base and headless bundles.
The [launcher](launch.mjs) checks both versions and the plugin's exact
digest. In this build, accessing a missing root during unscoped server
registration can prevent startup. The loader supplies a shared key in
memory, keeping duplicate checks and cleanup active. It leaves package
files alone and refuses a different plugin build.

Choose a fresh profile in your existing DSH home, for example
`profiles/starlotus-check`. Keep other MCP servers out of this profile.
Do not overwrite an existing profile. The tested profile used these three
files. It inherited the authorized account from the existing home.

**package.json**

```json
{
  "name": "dsh-profile-starlotus-check",
  "private": true,
  "dependencies": {"@deepseek-ai/dsh-mcp-client": "0.1.2-alpha.4"},
  "dsh": {"profile": {
    "bundles": ["@deepseek-ai/dsh-base", "@deepseek-ai/dsh-headless"],
    "patchReload": "startup"
  }}
}
```

**cordis.yml**

```yaml
[]
```

**cordis.patch.yml**

```yaml
- id: skill-filesystem
  config:
    includeDefaultRoots: false
    customSkillDirs: []
```

[PowerShell or bash]

    python -I -S -B tools/dsh/verify.py --live ../dsh-runtime --profile starlotus-check

This opens one headless session and adds a temporary MCP registration.
The model receives an explicit request for `mcp__starlotus__star_search`.
The server accepts only the selected query and returns the first ID and
digest. Other client tools may still be available under your own profile
permissions. This is a functional check for a trusted client, not a sandbox
or an adversarial audit.

## Check your own snapshot

Use an [existing index](../../docs/LOCAL-INTEGRATIONS.md#build-and-inspect-a-snapshot)
from the same kit. The project must match. Use a short phrase containing
words, spaces or hyphens. Check the answer offline first.

[PowerShell or bash]

    python -I -S -B tools/dsh/verify.py --database ../trial-state/fern.db --project Fern --query spreadsheets

Add the same `--live` and `--profile` options to run through the model.
Only do this if the query, record ID and digest may be shared with the
provider. A local lookup determines the expected citation. It cannot
satisfy the live check. A missing local hit stops before any model call.

## Read the result

| Outcome | Meaning |
| --- | --- |
| `pass` | Exactly one matching StarLotus call returned the right citation and the final text contained only that ID and full digest. |
| `no_call` | No StarLotus invocation was observed. Even a correct-looking answer fails. |
| `unexpected_call` | The server observed a refused, mismatched or duplicate invocation. |
| `wrong_citation` | The answer omitted or altered the required fields, or included extra text. |
| `launcher_error` or `sign_in_required` | Check the pinned runtime and profile. Use the provider's sign-in flow when required. |

Failures exit nonzero. By default the check never retries. Add
`--retry-miss` to authorize one more session only after `no_call`.
Both outcomes remain in `attempts`. A retry success is a recovery.
See [observations and limits](../../docs/BENCHMARKS.md). To remove the
optional setup, retire just the dedicated profile you created. The check
uses a temporary working directory and requires no global hook.
