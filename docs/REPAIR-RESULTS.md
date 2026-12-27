# Autonomous repair on 100 historical Python changes

**Revised Essentials passed 28 of 300 attempts. Keyword search passed 19, and original Essentials passed 37.** The revised policy produced fewer invalid replies and submitted fewer patches that broke existing checks. Its estimated gain over keyword was 3.00 percentage points, with a 95% interval from −1.67 to +8.00. This comparison leaves the accuracy question open.

A separate conditional-retry experiment passed 36 attempts with four observed regressions. We designed it after seeing the rerun and reused its first proposals. That makes it a candidate for a new trial on unseen issues.

[Recompute the scores](#check-the-numbers-offline) · [Read the repair workflow](REPAIR-WORKFLOW.md) · [Compare earlier evidence](EVIDENCE.md)

## What was tested

Each policy faced the same 100 historical changes in 14 public Python projects, once per model. A row of 300 attempts therefore covers 100 issues. Multiple models can solve the same issue. Each model had up to two calls with a 1,600-token output limit per call, up to five source windows, and one contiguous edit in a single file. The standalone two-file command has a different scope.

The runner supplied historical change titles and excerpts from the parent revision. It checked candidate edits against parent tests when available. Three issues had no usable parent checks. After selection, the runner used a separate test suite from the fix revision for the affected module. Passing required fixing all initial failures, preserving all passing tests and retaining the skip set. Rejected, withheld and unscored attempts earned zero successes. The tests cannot establish whole-project correctness.

The projects and issues were selected for development. Some changes had been seen in earlier trials. The models may have encountered the public code before. No external reviewer independently replicated these results.

## Main rerun

All three policies used fresh calls. The primary comparison was revised Essentials versus keyword. Original Essentials was the second control. The 900 attempts used 1,800 replies.

| Policy | GPT-OSS 120B | GLM 5.3 Flash | Gemma 4 31B | Passed / 300 | Distinct issues / 100 | Invalid replies / 600 | Regressions / graded patches |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Keyword | 5 | 9 | 5 | 19 | 10 | 229 | 35 / 149 |
| Original Essentials | 13 | 13 | 11 | 37 | 19 | 195 | 50 / 187 |
| Revised Essentials | 9 | 10 | 9 | 28 | 15 | 141 | 3 / 161 |

Original Essentials uses literal identifier matches and BM25. Revised Essentials keeps those source windows, checks the proposed edit, and gives more specific feedback on the second call. It withholds edits when passing parent tests are lost or the parent tests cannot be evaluated. The new prompt, validation, and selection rule changed together.

An invalid reply can be empty, malformed, outside the shown lines or syntactically unusable. A second proposal can recover from the first. The final attempt was classified invalid 95 times for keyword, 73 for original Essentials and 46 for revised Essentials. Restricted operations and unchanged proposals have separate counts.

Revised Essentials had 91 attempts without a parsed proposal and withheld another 48 after parsing. The regression status of those 139 attempts is unknown. Keyword had 151 unknown and original Essentials had 113. Withholding more edits can lower observed regression counts. A passing parent test is also an imperfect guide when an intended fix changes behavior.

## Conditional retry follow-up

The [retry experiment](../modules/benchmarks/essentials_retry.py) kept the original Essentials first response when it passed validation and parent checks. It requested one correction after a rejection when controls were available. The follow-up reused 300 responses and requested 188 new ones. Nine first responses lacked a usable control suite and went unevaluated.

| Policy | GPT-OSS 120B | GLM 5.3 Flash | Gemma 4 31B | Passed / 300 | Distinct issues / 100 | Invalid final attempts | Regressions / graded patches |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Conditional retry | 10 | 14 | 12 | 36 | 19 | 47 | 4 / 164 |

The first proposal accounted for 27 successes and the correction for nine. The remaining 136 attempts outside the graded set still counted toward the 300 attempts. The 36 successes versus keyword's 19 correspond to an 89.5% relative gain from a low baseline, or **5.67 percentage points**. This fell short of the proposed ten-point target. Of 479 evaluated replies, 146 were invalid. The proposed ceiling was 5%.

## Earlier six-policy study

This first run used the same issue set and 1,800 attempts. The reference policy showed initial file windows in path order. It represents a limited baseline. The full configuration added possible dependency links, eligible prior lessons and a smaller-edit preference. It passed one fewer attempt than keyword. Differences in keyword performance between runs illustrate why the comparisons use controls from the same run.

| Policy | Passed / 300 | Distinct issues / 100 | Regressions / graded patches |
| --- | ---: | ---: | ---: |
| Initial file windows | 0 | 0 | 0 / 15 |
| Keyword | 26 | 13 | 32 / 158 |
| BM25 | 33 | 16 | 46 / 182 |
| Original Essentials | 36 | 16 | 45 / 194 |
| Dependency | 23 | 11 | 45 / 171 |
| Full | 25 | 13 | 39 / 173 |

## Paired comparisons

Each win means only the first policy passed on that issue and model. Ties include joint failures. The intervals use 5,000 bootstrap samples of whole issues, grouping all three models within each issue. They do not account for selecting projects, testing multiple policies or designing a new policy after seeing results.

| Comparison | Wins | Losses | Ties | Change in percentage points | 95% interval |
| --- | ---: | ---: | ---: | ---: | ---: |
| Initial full vs keyword | 12 | 13 | 275 | −0.33 | −5.00 to +4.33 |
| Rerun revised vs keyword | 19 | 10 | 271 | +3.00 | −1.67 to +8.00 |
| Rerun revised vs original | 7 | 16 | 277 | −3.00 | −6.67 to +0.67 |
| Follow-up vs rerun keyword | 25 | 8 | 267 | +5.67 | +1.00 to +10.67 |
| Follow-up vs rerun original | 5 | 6 | 289 | −0.33 | −3.33 to +2.33 |

## Check the numbers offline

[PowerShell or bash] From the repository root with Python 3.11 or newer

```
python -I -S -B modules/benchmarks/verify_outcomes.py
```

The [verifier](../modules/benchmarks/verify_outcomes.py) checks the [CSV](../modules/benchmarks/repair_outcomes.csv) digest, validates one record per scheduled combination, and recomputes the counts and paired intervals. It uses only the standard library. The issue numbers are stable ordinals across studies. The first and second columns of proposal outcomes distinguish parsed, invalid, restricted and unchanged responses. An unused slot means the runner stopped before calling the model again.

The public table contains categorical outcomes only. It permits an audit of the arithmetic. Recreating proposals or independently verifying tests would require the source snapshots, task manifest, environments and captures. The maintainers replayed the passing patches locally against the same tests. All 143 passing attempts in the initial run, 84 in the rerun and 36 in the follow-up passed again. Repeated trials on the same issues and shared responses cannot be pooled as independent evidence.

## Prospective study status

The [frozen conditional-retry protocol](PROSPECTIVE-RETRY.md) compares conditional retry with keyword search and includes a keyword control with matched retries. On 27 December 2026 the screening snapshot contained 74 candidates and zero accepted issues. The target is 60 accepted issues per language. No prospective repair score or independent replication is available. The 300 historical attempts above cannot fill the 300 places.

## Provider timing checks

A separate host integration exercise ran two small independent repairs per batch. Both parallel batches passed both fixture checks in one environment. The comparison reused validated serial baselines. Times below are elapsed seconds rounded to one decimal place.

| Lane | Serial native | Parallel Orca | Parallel checks passed |
| --- | ---: | ---: | ---: |
| T3 | 80.0 | 388.2 | 2 / 2 |
| T4 | 80.7 | 151.2 | 2 / 2 |

Both parallel runs took longer. In another environment worker sign-in prevented completion in both lanes. These are maintainer observations from an upstream host with different verification conditions. The fixtures overlap and the timings cannot establish a general speed or repair advantage. The public pack tests check the handoff rules offline. They do not reproduce these live timings.
