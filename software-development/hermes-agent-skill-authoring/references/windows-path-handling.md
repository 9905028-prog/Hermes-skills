# Windows git-bash Path Handling

## The Problem
When using `write_file` tool on Windows in git-bash (MSYS2), paths starting with `/c/Users/Administrator/...` get mangled:
```python
# What you write:
write_file(path="/c/Users/Administrator/.hermes/skills/my-skill/SKILL.md", content="...")
# What actually happens:
# File written to: C:\c\Users\Administrator\.hermes\skills\my-skill\SKILL.md  ← WRONG!
```

This is because git-bash's MSYS layer translates `/c/Users/...` to `C:\Users\...` internally, but the write_file tool's path resolution adds another transformation on top, resulting in double-prefixing.

## The Fix
**NEVER use `write_file` for paths under `/c/Users/Administrator/`** when writing skill files. Instead, use one of:

### Option A: Python inline script (reliable)
```bash
python -c "
import os
d = os.path.expanduser('~/.hermes/skills/my-skill')
os.makedirs(d, exist_ok=True)
with open(os.path.join(d, 'SKILL.md'), 'w') as f:
    f.write('skill content here')
"
```

### Option B: Python heredoc in terminal (good for long content)
```bash
python << 'PYEOF'
import os
path = os.path.expanduser('~/.hermes/skills/my-skill/SKILL.md')
os.makedirs(os.path.dirname(path), exist_ok=True)
content = """---\nname: my-skill\n---\n\nbody"""
with open(path, 'w') as f:
    f.write(content)
print(f'Written: {path}')
PYEOF
```

### Option C: Use absolute Windows path with write_file
```yaml
# write_file will resolve correctly
path: C:\Users\Administrator\.hermes\skills\my-skill\SKILL.md
```

## Also Works
- `skill_manage(action='create')` — uses the right path internally
- `skill_manage(action='write_file')` with a path like `references/...` under an existing skill — uses the skill directory correctly
- `terminal` with `python -c` and `os.path.expanduser('~')` — reliable

## Test to Verify Path
```python
import os
# Should return C:\Users\Administrator\...
print(os.path.expanduser('~/.hermes/skills'))
```