# Profile Manager

[Understand](../../docs/parts/profile-manager/README.md#understand) · [Install](../../docs/parts/profile-manager/README.md#install) · [Configure](../../docs/parts/profile-manager/README.md#configure)

This Python 3.11+ module lets a trusted host switch the active role for one user in one project session. The host decides which profiles the user may select. The module checks requests routed through it. It never logs into an account, changes a system permission or starts another assistant.

<a href="../../docs/parts/figures/profile-manager.webp">
  <picture>
    <source media="(max-width: 740px)" srcset="../../docs/parts/figures/profile-manager-mobile.webp">
    <img src="../../docs/parts/figures/profile-manager.webp" alt="A writer can edit the page. The reviewer can comment only after approval. Switching back restores the writer's note and blocks old requests." width="100%">
  </picture>
</a>

## Preview before connecting

From the extracted folder containing `modules`, run the commands below. The first runs the offline test. The second lists valid role IDs. The third compares the roles without activating either.

[PowerShell or bash]

    python -B modules/profile-manager/profiles.py --self-test
    python -B modules/profile-manager/profiles.py --check modules/profile-manager/example.json
    python -B modules/profile-manager/profiles.py --preview modules/profile-manager/example.json writer reviewer

Expect `PASS`, then the reviewer and writer IDs. The preview removes `edit` and changes `comment` from `allow` to `ask`. Run `--demo` to see the return trip. A bad file or unknown profile gives exit code 2.

## Define a role

Copy [example.json](example.json) to a private host configuration directory. Keep the shipped sample intact for self-tests. Never load a policy supplied by a project or chat message. The configuration has a version and a map of profile IDs. Each entry has exactly two fields.

| Field | Meaning |
| --- | --- |
| `role` | A short, trusted description of what the assistant should do. The host supplies it to the active context. |
| `tools` | Map each supported tool ID to `allow` or `ask`. Omitted tools are denied. An empty map denies every tool. |

Use lowercase letters first, followed by lowercase letters, digits, underscores or hyphens. IDs may contain up to 48 characters. The file accepts up to 32 roles and 64 tools per role. Avoid account details, credentials, file paths and executable commands.

## Connect one session

Use a trusted copy of `profiles.py` in the host. The example below runs from the directory containing that file. It uses an in-memory page and a fixed demonstration policy. Replace those callbacks with the host's real permission checks before connecting anything.

```python
from pathlib import Path
from profiles import Profiles, Blocked

roles = Profiles(Path("example.json").read_bytes(), mode="auto")
def approve_demo(change):
    return change["profile"] in {"writer", "reviewer"}

writer = roles.switch(None, "writer", approve=approve_demo)
roles.remember(writer, "page", "Tighten the opening line.")
print(roles.preview(writer, "reviewer"))
reviewer = roles.switch(writer, "reviewer", approve=approve_demo)
assert roles.recall(reviewer, "page") is None
page = {"draft": "An opening line."}
try:
    roles.invoke(reviewer, "edit",
                 authorize=lambda profile, tool: tool == "edit",
                 run=lambda profile, tool: page.update(draft="Replacement"))
except Blocked as error:
    assert str(error) == "tool_denied"
assert page["draft"] == "An opening line."
restored = roles.revert(reviewer, approve=approve_demo)
print(roles.recall(restored, "page"))
roles.close()
```

### Host responsibilities

1. Create one instance per authenticated user, project and session. Start with no active role. Read the effective pack mode. In `auto` or `on`, present the preview for an explicit role choice and authorize the exact target. In `watch` or `off`, activation is disabled. Close and recreate the instance after changing policy or mode.
2. Keep the returned handle inside the host. Bind each request to the handle that was active when the request arrived. Never replace a queued request's handle with the newest one. A successful switch or one-step revert invalidates all earlier handles. Denied switches preserve the current one.
3. Use `view(handle)` to supply a fresh role and list of candidate tools. Clear the previous context on transition. Isolate transcripts, persistent memory, tool results, account bindings, cached prompts and retrieval sources yourself. Stop if the host cannot apply the new boundaries.
4. Route every managed operation through `invoke`. Bind its callbacks to a single immutable request including the tool arguments and destination. Match tool IDs to trusted functions. Never execute strings from the profile. A missing tool is blocked first. Every permitted call needs `authorize(profile, tool)` to return exactly `True`. For `ask`, also supply `confirm(profile, tool)` for that specific action. The host authorization runs again after confirmation. Only then may `run(profile, tool)` execute.
5. Keep callbacks synchronous. While a callback is running other operations stop with `busy`. Drain or cancel background work before switching. Treat errors as a stop. A tool error can occur after a side effect, so inspect the result before retrying. Never bypass the manager on refusal.
6. Session notes are limited to 64 keys per role and 512 characters per note. They disappear when the manager closes or the process exits. The manager does not erase copies in other systems. Keep secrets out of notes.

### Optional connections

For Session Continuity, isolate its private store by user and actual project. Inside that store, use the host-verified active profile ID as the handoff project key on both sides. Keep the task ID stable. Check role access again before resuming. Different roles must never silently share handoffs.

For Execution Providers, keep provider admission and qualification checks active. A tool being listed in a profile cannot qualify a worker or approve a pending job. Recheck provider identity and host policy whenever an account or binding changes.

The pack is a local Python control for cooperative trusted hosts. It provides no operating-system sandbox. A caller with independent access to tools or process memory can bypass it. Keep enforcement in the host and restrict the assistant to the mediated interface.
