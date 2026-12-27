# recipe-miner — your skill library grows itself

**Recipe Miner** · [Understand](../../docs/parts/recipe-miner/README.md#understand) · [Install](../../docs/parts/recipe-miner/README.md#install) · [Configure](../../docs/parts/recipe-miner/README.md#configure)

<a href="../../docs/parts/figures/recipe-miner.webp">
  <picture>
    <source media="(max-width: 740px)" srcset="../../docs/parts/figures/recipe-miner-mobile.webp">
    <img src="../../docs/parts/figures/recipe-miner.webp" alt="How does a repair become a checklist? Several successful spreadsheet repairs used the same sequence. The proposed skill stays inactive until someone reviews and accepts it." width="100%">
  </picture>
</a>

**What it is:** a script that reads a finished agent session transcript and looks
for repeatable procedures — sequences of 3–6 related shell commands. When
it finds one, it drafts a *candidate* skill file into a staging folder.

**Why you'd want it:** you solve the same classes of problem repeatedly. Without
mining, that experience evaporates when the session ends; with it, every solved
problem is a potential reusable skill.

**The safety property (the important part):** the miner **never installs
anything**. It stages drafts; a human reviews and promotes them (or rejects them —
and a hash ledger remembers rejections so the same candidate is never proposed
twice). An agent that could teach itself skills unsupervised would be a hazard;
this one can only *suggest*.

## Install just this part

1. Copy `recipe-miner.py` anywhere and set two environment variables:
   - `SKILL_STAGING` — where candidate drafts land (any empty folder)
   - `SKILLS_STORE` — your existing skills folder (for duplicate detection)
2. Run it manually on any transcript to see what it finds:
   ```bash
   python recipe-miner.py /path/to/session-transcript.jsonl
   ```
3. To automate (Claude Code): register it as a `SessionEnd` hook in
   `settings.json` — it then quietly mines every session you finish.
4. Personalize the `GENERIC_TOKENS` list in the script (marked with an EDIT
   comment): add your own vault/user words so path fragments never become
   "procedure themes."

Review staged candidates on your own schedule; a candidate is just a markdown
draft until *you* decide it becomes a skill.

## When two sessions finish together

Use one staging directory on a filesystem that supports file locks and atomic
replacement. Each writer takes a lock while checking for duplicates, creating
drafts and replacing the ledger. A busy writer waits up to about ten seconds.
The small lock file can remain after the process exits. The operating system
releases the lock when the file closes.

Draft names include a sequence hash so two different procedures on the same
topic can coexist. If a write is interrupted after a draft is created, review
that folder before retrying. Keep the old ledger and any rejection decisions.
If the ledger cannot be read, the miner stops with exit code 1. Restore a
verified backup before trying again. The miner never installs a draft.
