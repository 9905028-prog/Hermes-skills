# Hermes Cron Job Behavior Reference

Session-specific details for Hermes cron job execution patterns.

---

## `hermes cron run` Behavior

**Important**: `hermes cron run <job_id>` does NOT execute immediately. It triggers the job to run on the **next scheduler tick**.

```bash
hermes cron run 9e1a1296f6d8
# Output: "Triggered job: 每日新闻摘报 (9e1a1296f6d8)"
#           "Next run: 2026-06-21T13:23:50.186858+08:00"
#           "It will run on the next scheduler tick."
```

The job will not produce output until the scheduler processes it. For immediate execution, the job would need a `--now` flag (not currently available).

### Cron Job Status Check

```bash
hermes cron list
# Shows all jobs with status, last run, next run, delivery status
```

### Cron Job Output Location

Cron job outputs are stored in:
```
~/.hermes/cron/output/
```

---

## Non-Interactive Cron Commands

### `hermes sessions prune -y`

The `-y` flag enables non-interactive pruning (auto-confirm):

```bash
hermes sessions prune --older-than 30 -y
# Output: "Pruned 0 session(s)."
```

Without `-y`, the command prompts for confirmation and may timeout.

---

## Configuration Location

Hermes cron jobs are configured in:
```
~/.hermes/config.yaml
```

Job definitions are stored in the scheduler, not in a separate file. Use `hermes cron list` to inspect.

---

## Lessons Learned

1. **`hermes cron run` is not immediate**: It schedules the job for the next tick. Don't wait for immediate output.

2. **`hermes cron list` is the primary inspection tool**: Shows all jobs with detailed status.

3. **Output directory exists but may be empty**: `~/.hermes/cron/output/` stores outputs, but only after jobs complete.

4. **`-y` flag for non-interactive**: Use `-y` for any cron-related commands that might prompt for confirmation.