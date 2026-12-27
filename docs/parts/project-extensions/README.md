# Project Extensions

[All parts](../README.md) · Infrastructure and automation · **Pack**

[Understand](#understand) · [Install](#install) · [Configure](#configure)

<a name="understand"></a>

## Did every page make it into the export?

**What it is**

Project Extensions gives your assistant three small tools for checking work before you share it. Choose a comic export folder, a set of Ren’Py scripts or a few JSON files. The tool reports possible mistakes and leaves the originals alone.

**How it upgrades your harness**

Suppose you export a chapter twice. A count of three files looks right, but the folder holds page 1 and two copies of page 3. Your assistant can now point out both the missing page and the duplicate. You can fix the export, run the same check again and see whether the warning clears. Another project stays independent, even if its folders have the same names.

<a href="../figures/project-extensions.webp">
  <picture>
    <source media="(max-width: 740px)" srcset="../figures/project-extensions-mobile.webp">
    <img src="../figures/project-extensions.webp" alt="Project A reports a missing page 2 between pages 1 and 3. Project B stays outside the selection." width="100%">
  </picture>
</a>

### Pick a check

| When you ask | What it can tell you | What still needs your judgment |
| --- | --- | --- |
| Did I skip a comic page? | Which page numbers repeat or are missing from 1 through the highest number present. | Check the final page against the intended length. Review the artwork yourself. |
| Where does this Ren’Py scene lead? | Which direct jumps and calls lack a matching label in the files you chose, and where labels repeat. | Include all relevant scripts before editing. Use the engine to test dynamic branches. |
| Can my tool read these JSON files? | Which file has broken syntax, a repeated key or an invalid numeric constant. | Confirm the fields and values match your application. |

### Try it without a project

From the repository home page choose **Code** then **Download ZIP**. Extract the ZIP. Open the folder containing `installer`. On Windows click the folder address bar, type `powershell` and press Enter. On macOS or Linux open a terminal there. Use Python 3.11 or later.

[PowerShell or bash]

    python -IB modules/project-extensions/extensions.py --demo

The sample finds a missing page 2, a jump outside the selection and a repeated JSON key. It needs no account, images or game engine.

## Install

From that same folder, replace `../my-project` with the path to one existing project. Start with a preview.

[PowerShell or bash]

    python -B installer/integrate.py --project "../my-project" --part project-extensions

Review the proposed instructions. Repeat with `--apply --yes` to install. The default is `auto`. Reload the project instructions in your assistant. If you selected a generic host, attach the generated instructions yourself. A host needs permission to run local commands to call these tools.

## Configure

Choose one check per run. Use paths relative to the selected project. Replace the example names with your own.

[PowerShell or bash]

    python -IB modules/project-extensions/extensions.py --project "../my-project" --pages exports
    python -IB modules/project-extensions/extensions.py --project "../my-project" --renpy game/start.rpy game/end.rpy
    python -IB modules/project-extensions/extensions.py --project "../my-project" --json data/config.json

Use `auto` for relevant prompts, `on` for standing guidance, `watch` to observe interest without inspecting files or `off` to disable. No mode runs a background scan. To change modes, preview the following command and repeat with `--apply --yes`.

[PowerShell or bash]

    python -B installer/integrate.py --project "../my-project" --part project-extensions --mode watch

## Check the result

A result of `clear` covers only the selected inputs. For `findings`, match input 1 to the first file you supplied. Correct the source yourself and repeat the command. A result of `blocked` means the check could not run. Verify the selected root, pack version and paths in the [tool reference](../../../modules/project-extensions/README.md).

## Remove it

Preview removal below. Add `--apply --yes` after review. Your other selections and creative files remain in place.

[PowerShell or bash]

    python -B installer/integrate.py --project "../my-project" --part project-extensions --remove
