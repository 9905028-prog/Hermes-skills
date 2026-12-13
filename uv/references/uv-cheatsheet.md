# uv Cheatsheet

## Common Commands

| Task | Command |
|------|---------|
| Check uv version | `uv --version` |
| Self‑update uv | `uv self update` |
| Install Python 3.12 | `uv python install 3.12` |
| List available Python versions | `uv python list --available` |
| Add runtime dependency | `uv add requests` |
| Add dev dependency | `uv add --group dev ruff` |
| Sync environment (install lockfile) | `uv sync` |
| Clean global cache | `uv cache clean` |

## Project Structure

- `pyproject.toml` – project metadata, dependencies, tool config.
- `uv.lock` – locked dependency versions (auto‑generated).
- `.venv/` – virtual environment created by `uv sync` (do not commit).

## Pitfalls Recap

- Forgetting `uv self update` before CI → stale version.
- Mixing `pip` and `uv` → lockfile drift.
- Missing `$HOME/.local/bin` in PATH → "command not found".
- Not cleaning cache after uv upgrade → slow installs.
