# Multi-Language Keyword Matching

> 2026-07-05 fix: scanning script only matched Chinese keywords, causing English-titled skills (e.g. `devops/cron-job-patterns`) to be falsely reported as P0/P1.

## Problem

The scanning script (from `skill-audit-patterns.md`) only used Chinese keywords to match each dimension:
- Checkpoints: `🔴`
- Failure modes: `失败模式`
- Blacklist: `🚫`
- Verification checklist: `验证清单`
- Version history: `版本历史`

Skills using English section headers (e.g. `Checkpoint Design`, `Failure Mode Encoding`) were all falsely reported as missing.

## Fix

Each dimension MUST match both Chinese and English keywords:

```python
import re

CHECKS = {
    'frontmatter': (re.compile(r'^---'), None),
    'checkpoints': (re.compile(r'🔴|检查点|Checkpoint|checkpoint', re.IGNORECASE), None),
    'failure_modes': (re.compile(r'失败模式|Failure Mode|failure mode', re.IGNORECASE), None),
    'blacklist': (re.compile(r'🚫|黑名单|Blacklist|blacklist|Anti-pattern|anti-pattern', re.IGNORECASE), None),
    'verification': (re.compile(r'验证清单|Verification Checklist|verification checklist|Checklist|checklist', re.IGNORECASE), None),
    'version_history': (re.compile(r'版本历史|Version History|version history', re.IGNORECASE), None),
    'soft_language': (re.compile(r'建议|可以考虑|灵活把握'), 'count'),
}
```

## Verification

- For each skill, output both Chinese-hit count and English-hit count
- If EITHER language matches → dimension is present
- Only when BOTH languages fail to match → dimension is missing

## Impact

- v1 scan: 76 skills → 1 P0, 2 P1, 4 P2 (due to Chinese-only matching)
- v2 scan (after fix): P0/P1 count significantly reduced; only truly missing skills flagged
- `devops/cron-job-patterns`: false positive P0 → actually has all elements (English headers)