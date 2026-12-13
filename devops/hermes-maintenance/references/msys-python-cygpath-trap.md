# MSYS Python: config.yaml path trap

## Problem

In MSYS/git-bash heredoc Python, a `~/.hermes/config.yaml` path written as
`/c/Users/Administrator/AppData/Local/hermes/config.yaml` resolves to
`C:\c\Users\Administrator\AppData\Local\hermes\config.yaml`
(an extra `c\` prefix) → `FileNotFoundError`.

Root cause: MSYS rewrites `/c/` → `C:\`, but native Windows Python
re-interprets the remaining leading `/` as root of the c drive again.

## Fix — always pass MSYS path through `cygpath -w` before `open()`

```python
import subprocess
msys = '/c/Users/Administrator/AppData/Local/hermes/config.yaml'
win  = subprocess.check_output(['cygpath', '-w', msys], text=True).strip()
with open(win) as f:
    ...
```

Or via env var:

```python
import os, subprocess
path = os.path.join(os.environ['HERMES_HOME'], 'config.yaml')
win  = subprocess.check_output(['cygpath', '-w', path], text=True).strip()
```

## Symptom checklist

- `FileNotFoundError` on a path that `ls` confirms exists in MSYS
- Path in traceback shows `C:\c\Users\...` (double-drive)
- `ls /c/Users/.../config.yaml` succeeds but `open('/c/Users/.../config.yaml')` fails

## Why this matters in model-switching

When verifying a model switch (config write ✓ ≠ model reachable), you often
need to read `config.yaml` to extract the provider's `base_url` and `api_key`
for a direct API probe. Without `cygpath`, the probe script itself fails first.