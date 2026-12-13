# Config Drift Diagnosis for Cron Jobs

## Problem
Cron jobs fail with:
```
RuntimeError: Skipped to prevent unintended spend: global inference config drifted
since this job was created (model 'X' -> 'Y'), and this job is unpinned.
```

## Root Cause
Hermes has a safety mechanism: when a cron job has `model: null, provider: null`
(unpinned) and the global inference config changes (e.g. main model changed from
`X` to `Y`), the scheduler skips the job to prevent unexpected API spending.

**Also caught**: A job with an explicitly set `model` but `provider: "custom"` is
still treated as unpinned when the custom provider no longer exists or has changed.
The scheduler compares `provider_snapshot` + `model_snapshot` against current
config; if they diverge, the job is skipped regardless of whether `model` field is
filled. So "provider=custom" is effectively the same as "unpinned".

**Critical insight**: This is NOT a push failure — the job never even executes.
The cron list will show `last_status: error` with `execution_success: false` and
`execution_error` containing the config drift message.

## Diagnosis Steps
1. `cronjob action=list` → check `model` and `provider` fields
2. If either is `null`, the job is unpinned
3. If `provider` is `"custom"` — also effectively unpinned (custom provider snapshot mismatch)
4. Compare with a working job to get the correct model/provider

## Fix — via cronjob tool (preferred)
```bash
cronjob action=update job_id=<JOB_ID> provider=sensenova-flash model=sensenova-6.7-flash-lite
```

Note: in some Hermes builds the cronjob tool's `update` action rejects model/provider fields entirely ("No updates provided" error) and only accepts one job at a time. When that happens, use the CLI below.

## Fix — via CLI (bulk updates)
`hermes cron edit` takes model/provider flags directly and is safe to loop over job IDs — the preferred path for re-pinning many jobs after a main-model upgrade:
```bash
for id in <id1> <id2> ...; do
  hermes cron edit "$id" --model "<new-model>" --provider "<provider>"
done
```
CLI edits land in `jobs.json` immediately (scheduler re-reads each tick, no restart needed). Verify by reading `jobs.json` back (model/provider fields per job) — `hermes cron list` output may not show the model line, so trust jobs.json over the pretty print.

## Fix — via direct jobs.json edit (fallback when cronjob tool is not available)
Cron jobs are stored in `~/.hermes/cron/jobs.json`. Each job entry has
`model` and `provider` fields. Edit directly using Python:
```python
job['model'] = 'sensenova-6.7-flash-lite'
job['provider'] = 'sensenova-flash'
```
The scheduler re-reads `jobs.json` on each tick, so no Hermes restart is needed.

**Windows path note**: Python's `os.getcwd()` returns a Windows native path like
`C:\Users\Administrator\workspace`. The cron directory also resolves correctly
when referenced with a raw string: `r'C:\Users\Administrator\AppData\Local\hermes\cron\jobs.json'`.

## Prevention
- **Always pin model/provider on job creation**: `cronjob action=create ... --model X --provider Y`
- **Audit existing jobs**: Any job with `model: null` or `provider: "custom"` is at risk
- **Don't rely on global config for cron jobs**: Global config may change at any time

## Pin vs unpin — the 429 tradeoff (see SKILL.md Failure Mode #30)
Pinning buys determinism but DISABLES the global `fallback_providers` chain: a pinned job on a quota-limited primary dies on 429 with no failover. Unpinning (`model/provider/base_url=None`) makes the job follow the main model AND inherit the chain with eager 429 failover, at the cost of the drift-skip risk above. Choose per fleet decision: pin when the primary is reliable; unpin when the primary's quota is a recurring 429 source. This reference's "Prevention" rules assume the pin-everything fleet; they are NOT the fallback path.

## Common Scenarios
- 2026-07-04: main model changed `sensenova-6.7-flash-lite` → `glm-4-flash`.
  Three cron jobs affected; only `03e8cceb2e0b` (股市复盘) was pinned and worked.
- 2026-08-02: main model changed `sensenova-6.7-flash-lite` → `deepseek-v4-flash`.
  Four cron jobs affected: 3 with `model=null` + 1 with `provider=custom` (每日早报).
  All 7 jobs subsequently pinned uniformly to `sensenova-flash`.

## Re-pinning after a main-model upgrade
When the main model is upgraded and verified stable, re-pin ALL cron agent jobs to the new model in one batch — including jobs that currently work on the older pinned model. Rationale:
- Same provider channel, no extra cost; fewer distinct models = smaller failure surface, easier diagnosis
- Jobs pinned to an older model version silently pin their whole execution (instruction following, tool-call budget) to older behavior
- Free-pool models (openrouter `:free` variants) pinned onto cron jobs share daily quotas with the fallback chain and 429 under load — a pinned free model on a scheduled job is a latent silent-skip; prefer the verified primary
- no_agent script-only jobs have `model: null` by design — do NOT re-pin them; they need no LLM

Decision table:
| Job type | Action |
|----------|--------|
| Agent job on older pinned model | Re-pin to new verified primary |
| Agent job on free-pool/openrouter model | Re-pin to new verified primary |
| Agent job unpinned (model=null) | Pin to new verified primary |
| no_agent script job | Leave as-is (model=None is correct) |

Execute: `hermes cron edit <id> --model <new> --provider <p>` per job (loop), then verify every job's model/provider in `jobs.json`.
