# Project Extensions

[Understand](../../docs/parts/project-extensions/README.md#understand) · [Install](../../docs/parts/project-extensions/README.md#install) · [Configure](../../docs/parts/project-extensions/README.md#configure)

Use this pack to check a named set of inputs in a single enrolled project. You can ship the checkers separately. Run the demonstration in an extracted pack with Python 3.11 or later.

[PowerShell or bash]

    python -IB modules/project-extensions/extensions.py --demo
    python -IB modules/project-extensions/extensions.py --self-test

<a href="../../docs/parts/figures/project-extensions.webp">
  <picture>
    <source media="(max-width: 740px)" srcset="../../docs/parts/figures/project-extensions-mobile.webp">
    <img src="../../docs/parts/figures/project-extensions.webp" alt="Project A reports a missing page 2 between pages 1 and 3. Project B stays outside the selection." width="100%">
  </picture>
</a>

## Connect a host

1. Install this selection with the full kit’s project installer under your own account. The standalone ZIP includes the checks and guide. The full installer manages project enrollment.
2. Load the selected project rules. Keep the trusted kit outside the project. Supply the absolute path to its `extensions.py` and the installed project root. Pass arguments separately through a process API with shell expansion disabled.
3. Use one of the three flags below with explicitly selected inputs. The checker imports only the built-in checks from its own folder. It never runs project code or loads third-party extensions.
4. Parse the JSON result. Return the finding and location to the user. Keep any edit or delivery step separate.

| Option | Accepted inputs | Reading the result |
| --- | --- | --- |
| `--pages` | One flat folder with up to 10,000 entries. PNG, JPEG, JPG and WebP names such as `001.png`, `p2.jpg`, `page-03.webp` or `Page 4.jpeg`. | Positive numbers up to four digits. Only names are checked. Up to 50 examples per issue, plus total counts. Other filenames count as ignored. A folder with no matches produces a finding. |
| `--renpy` | Explicit .rpy files. Include both ends of a direct jump or call. | The line-based check handles simple ASCII labels and local labels beneath a global label. It skips common Python blocks, screen calls and expressions. Multiline text, complex parameters and generated targets can mislead it. Review the first 100 findings and total count. |
| `--json` | Explicit .json files. | Syntax errors include a line and column. Duplicate keys at any nesting depth and nonstandard constants produce a file-level finding. |

For text, supply 1–32 different UTF-8 files, up to 2 MiB each and 8 MiB combined. Use relative paths within the project. Avoid links, junctions, hard links, leading dots and parent traversal. Use a stable workspace while reading files. The project selection is a workflow control. Run untrusted projects in a separate sandbox.

## Interpret a run

- Exit 0 means the check found no issues. The demo and self-test also use 0 on success.
- Exit 1 means there are findings. Input and line numbers start at 1. Reports omit file contents.
- Exit 2 means no completed check. Look for `watch`, `off` or `blocked`. Invalid command syntax prints usage.

The launcher reads the installer receipt under `~/.starlotus/projects` for the exact root. It verifies both script hashes against the recorded pack and honors the quietest target setting. A current account preference may restrict it further. Reinstall or refresh from a matching trusted kit after upgrading or moving a project. Copying instructions to another project does not enroll it.

The checker itself writes no project files. Installation and removal manage the project instructions and account receipt. Hosts that need a separate review step can also select Project Review.
