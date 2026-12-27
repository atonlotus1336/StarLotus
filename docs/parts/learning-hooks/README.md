# Learning Hooks

[All parts](../README.md) · Adaptive communication · **Pack**

[Understand](#understand) · [Install](#install) · [Configure](#configure)

<a name="understand"></a>

## How can I practice a little while I work?

**What it is**

Learning Hooks adds a short practice card beneath a finished chat answer. Pick the subject, how often to show a card and how much detail to include. A connected assistant can rotate through your own lessons without sending your conversation to a teaching service.

**How it upgrades your harness**

Suppose you want to learn a Japanese word while working on a project. You can read the answer first, then see a word, pronunciation and example sentence. When you need a JSON file for a workflow, the host sends it through unchanged. You can skip practice for a reply without turning the feature off.

<a href="../figures/learning-hooks.webp">
  <picture>
    <source media="(max-width: 740px)" srcset="../figures/learning-hooks-mobile.webp">
    <img src="../figures/learning-hooks.webp" alt="An ordinary finished answer can receive one lesson. Code, exact output and skipped replies pass through unchanged." width="100%">
  </picture>
</a>

### A lesson in context

> The draft is ready for review.
>
> **Learning break · Japanese · 本 (book)**<br>
> Reading: ほん (hon)<br>
> Japanese: 本を読みます。<br>
> Furigana: ほん を よみます。<br>
> Romaji: Hon o yomimasu.<br>
> WORD BY WORD: hon 本 (book) · o を (direct object) · yomimasu 読みます (read)<br>
> Meaning: I read a book.

Choose the compact style to keep only the heading under the answer. The second sample deck teaches computing concepts on alternate eligible replies. Both samples are small starting points you can replace.

### What should I expect?

| Situation | Result |
| --- | --- |
| A finished prose reply on a scheduled turn | One card follows the original answer. |
| You choose skip for this reply | The answer stands alone. |
| The reply is code, data, an approval request or an exact quotation | The host leaves it unchanged. |
| The lesson file is missing or invalid | The original answer remains available. |

### Try it locally

Open the extracted folder containing `modules`. On Windows click the address bar, enter `powershell` and press Enter. On Linux or macOS open a terminal in that folder.

[PowerShell or bash]

    python -B modules/learning-hooks/lessons.py --demo

Compare `lesson`, `next_card`, `skipped` and `structured`. The demonstration uses sample text only.

## Install

### Download a language

| Language | Download | Cards | Deck files |
|---|---|---:|---:|
| Japanese | `japanese.zip` | 3,055 | 38 |
| Esperanto | `esperanto.zip` | 1,000 | 10 |
| Brazilian Portuguese | `portuguese.zip` | 1,000 | 10 |

The decks are optional downloads. On the public repository page, select commit `e66aa84` and open `modules/learning-hooks/decks`. Choose a ZIP and download the raw file. In a full Git clone you can also export the three original archives together.\n\n[PowerShell or bash]\n\n    git archive --format=zip --output=../language-decks.zip e66aa8450a80293442b5a701b6e9b586a375bac1 modules/learning-hooks/decks

Extract the language ZIP and start with `01.json`. Keep the included README and attribution files with the cards.

The Japanese ZIP includes dictionary and sentence credits. Some cards have vocabulary and readings only where the example pair could not be verified against the source export.


On the repository home page choose **Code**, then **Download ZIP**. Extract it and open a terminal in the folder containing `installer`. Replace the project path to preview the change.

[PowerShell or bash]

    python -B installer/integrate.py --project "../my-project" --part learning-hooks

Review the proposed files. Repeat with `--apply --yes` to install. Guidance defaults to `auto`. An assistant must connect the final reply callback to display cards. Use the standalone filter if you have a custom host.

## Configure

Choose a file from a [premade language ZIP](#download-a-language) or start with the [Japanese sample](../../../modules/learning-hooks/example.json) or [computing sample](../../../modules/learning-hooks/concepts.json). Keep your chosen deck in a location that your host can read. Set `every` to 1 for each eligible reply or 3 for turns 1, 4, 7 and so on. Select `compact` or `full`. Follow the [host setup guide](../../../modules/learning-hooks/README.md) to check the file and bind the callback.

Use `--mode watch` on the installation command to observe eligible events without adding text or `--mode off` to disable the hook. Send the chosen mode to your host. For a one-time skip use the host's skip control or the filter's `--skip` flag.

## Check the result

Ask for ordinary prose, then request exact JSON. The first can include a card. The JSON must match the original bytes. Keep other footer extensions disabled for the same response.

## Remove it

Disconnect the callback or remove the pack from the host's selected list. Preview the installation command with `--remove` and apply it after review. The pack keeps no reply history or progress database.
