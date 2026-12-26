# Troubleshoot a local installation

Use the same Python environment as the installer. Work from a trusted copy of
the full kit. These checks use a disposable configuration.

[PowerShell or bash]

    python -B installer/lib/native_demo.py
    python -B installer/verify-lifecycle.py

The demo should list three tools, cite G1 and G2, recover the saved decision
after a restart, refuse a disconnected tool call and restore the original
settings. It deliberately leaves live host verification false.

| Symptom | Check | Recovery |
| --- | --- | --- |
| Missing SQLite FTS5 | Build the [example](LOCAL-INTEGRATIONS.md#build-and-inspect-a-snapshot). | Choose a Python 3.11+ interpreter with FTS5. |
| A search returns no hits | Check the project name, indexed inputs and active record state. | Try direct index search. After changes, rebuild under a fresh name. |
| The server probe passes but the tool is missing | Confirm the client uses the selected config and trusts the project. | Reload the client and inspect its tool list. |
| Prompt evidence is absent | Check the resolved directory, prompt length and opt-out prefix. | Preview the [selector](AUTOMATIC-CONTEXT.md). |
| A host file changed after attachment | Compare the current file to the reviewed settings. | Keep the rollback directory intact. Resolve the conflicting edits before detaching. |
| A draft fails verification | Inspect the source hash, independent policy and worker result. | Submit a fresh draft. Keep the policy outside the project. |

Before escalating, save the failing command, exit status, platform and client
version. Omit credentials, config contents, raw prompts and private paths.
