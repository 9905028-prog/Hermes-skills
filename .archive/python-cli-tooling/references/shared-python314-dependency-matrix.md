# Shared macOS `python3` (3.14 framework) dependency baseline

The user's default `python3` = `/usr/local/bin/python3` -> `/Library/Frameworks/Python.framework/Versions/3.14`, no active venv. It is a **mixed-dependency** env: unrelated packages coexist and share numpy/requests/Pillow, so one install's transitive upgrade ripples into siblings.

## Constraint holders (re-probe with `pip check` — this drifts)
- lightrag-hku -> `numpy >=1.24, <2.0`
- arxiv -> `requests ~=2.32.0`  (= `>=2.32, <2.33`)
- exa-py -> `requests >=2.32.3`
- orphan wheels from aborted installs: `magika` wants `numpy>=2.1` on py3.13+, `pdfplumber` wants `Pillow>=12.2` (harmless if unimported)

## Safe shared baseline (satisfies lightrag + arxiv + exa-py together)
- `numpy == 1.26.4`
- `requests == 2.32.3`  <- only value inside the overlap of `[2.32.0, 2.33.0)` and `>=2.32.3`
- `Pillow == 12.1.0`

## Rule
Before any shared-env pip change, list the constraint holders involved and intersect their constraints to pick a version; never let a new tool's transitive deps decide the shared version. Keep user CLI tools in isolated venvs so their heavy deps never enter this env.
