# Git Stash Cleanup — Old Autostash Entries

## When to Use
After a major upgrade (e.g., v0.23.x → v1.0.0), stale autostash entries may accumulate. Run `git stash list` to find them. They are usually auto-reset by `git reset --hard HEAD` during upgrade, so verify before deleting.

## Procedure
1. `git stash list` — confirm target entry exists.
2. If present, run `git stash drop ` to remove.
3. If not found (it was dropped by `git reset --hard`), no further action needed.
4. After `git reset --hard HEAD`, stash list clears automatically.
5. `git clean -fd` removes untracked files (test scripts, temp reports, backups).

## Pitfalls
- Stash names contain timestamps (`hermes-update-autostash-YYYYMMDD-HHMMSS`). Do not delete by name blindly.
- Old autostash entries may hold partial workspace snapshots; only delete if confirmed no local modifications remain.
- Long-lived remnants (>7 days) consume disk space and confuse future runs.

## Verification
- `git stash list` → empty.
- `git status --short` → no modified tracked files (except intentional ones).
- `hermes --version` → no `.dirty` suffix.