# Windows Path Duality: `~/.hermes/` vs `~/AppData/Local/hermes/`

> **Date**: 2026-08-02
> **Root cause**: On Windows with git-bash, `~` expands to `C:\Users\<user>`, but there are TWO important directories.

## The Two Paths

| Path | Full Windows Path | Purpose |
|------|-------------------|---------|
| `~/.hermes/` | `C:\Users\<user>\.hermes\` | Legacy/user-local scripts, some subagents write here |
| `~/AppData/Local/hermes/` | `C:\Users\<user>\AppData\Local\hermes\` | **HERMES_HOME** — cron scheduler resolves scripts here |

## Which Path Does Cron Use?

The cron scheduler resolves relative script names (e.g., `cron_script.py`) against **`HERMES_HOME/scripts/`**, which is `~/AppData/Local/hermes/scripts/`.

Scripts written to `~/.hermes/scripts/` are **invisible** to the cron scheduler.

## Diagnosis

```bash
# Check user-local scripts
ls -la ~/.hermes/scripts/cron_*.py

# Check HERMES_HOME scripts
ls -la ~/AppData/Local/hermes/scripts/cron_*.py

# Check HERMES_HOME value
python -c "import os; print(os.environ.get('HERMES_HOME', 'not set'))"
```

## Mitigation

1. **Always write scripts to both locations** when using `write_file` or subagents:
   - `~/AppData/Local/hermes/scripts/` for cron (relative path resolution)
   - `~/.hermes/scripts/` for user access (legacy path)

2. **When creating cron scripts via subagent**, explicitly specify the full Windows path:
   ```python
   # In subagent context, use the full path
   write_file(path="C:\\Users\\Administrator\\AppData\\Local\\hermes\\scripts\\cron_script.py", content="...")
   ```

3. **When debugging "Script not found"**, check both directories:
   ```bash
   diff <(ls ~/.hermes/scripts/) <(ls ~/AppData/Local/hermes/scripts/)
   ```

4. **Sync scripts** after creation:
   ```bash
   cp ~/.hermes/scripts/foo.py ~/AppData/Local/hermes/scripts/
   # or
   cp ~/AppData/Local/hermes/scripts/foo.py ~/.hermes/scripts/
   ```

## Why This Happens

Subagents and some Hermes tools default to `~/.hermes/` because it's the shorter, more common path. But the cron scheduler (which runs as a subprocess of the Gateway) uses `HERMES_HOME` which is set to `~/AppData/Local/hermes/`. This mismatch causes "Script not found" errors even when the file exists.