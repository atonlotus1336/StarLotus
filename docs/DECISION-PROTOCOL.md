# Do citations change a coding decision?

Freeze this design and the workspace reader before choosing issues. The primary endpoint is whether the first implementation file a model selects is one the upstream fix changed. Count all 30 reports in each condition, including invalid or missing choices. This is a file selection experiment. A correct location alone earns no repair credit.

## Eligibility

Use newly evaluated closed public Python reports opened after the recorded model tags. Use original issue titles and parent trees, never a supplied target or the solution in a prompt. Search metadata alone does not count as an attempt. Screen prior public and private evaluation records, including the unpublished editor trials. Exclude previously investigated issues, reused revisions, security or credential work, ambiguous fix links, documentation-only changes and unsupported source. Require a verifiable upstream change, a linked test change and at least five Python source files. Use at least three repositories, at most ten issues per repository, ordered by increasing source diff size then commit ID within each repository. Rotate repositories for diversity. Record exclusions and freeze the selected list before inference. Public code may appear in model training.

## Comparison

Use GPT-OSS 120B and Gemma 4 31B through the subscription. Rotate the three conditions across issue and model. All receive the same issue, bounded source path list and ordinary literal search matches. Stock uses that alone. Keyword adds excerpts ranked by literal issue terms. Essentials adds the opt-in workspace results, including citations and possible callers when available. Cap either supplement at 4,096 UTF-8 bytes. Record where choices change, including losses. Use temperature zero, seed 107, context 8,192 and a maximum of 1,600 output tokens per call.

Allow one file decision and one ordinary Python edit proposal using the chosen source, without graded feedback. Record unusable choices and rejected edits. Use isolated upstream pytest checks where the original fails a new check and the reference passes while controls stay green. Report eligibility, passes, regressions and unavailable grading separately. Do not extrapolate from limited checks to full task completion. No retries after observing outcomes. Retain prompt and response digests, tokens and elapsed times locally. No private source or historical session text goes to models.

Report matched wins and losses and a paired 95% percentile interval for the Essentials minus keyword file selection rate. Resample whole issues with both models together 10,000 times using seed 107. Compare stock separately. Recompute results from recorded replies on a second system without sending duplicate requests. Do not treat scripted trials as host adoption or independent validation.
