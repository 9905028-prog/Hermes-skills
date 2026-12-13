# SkillClaw v0.4.0 — Installation Experience (2026-06-05)

## Environment
- OS: Windows 10 with git-bash (MSYS2-based bash)
- Python: 3.11.15 via pip
- Network: GitHub blocked, PyPI slow (China network conditions)

## Key Techniques Learned

### 1. GitHub Mirror Access
When `git clone https://github.com/AMAP-ML/SkillClaw.git` times out:
```bash
# Use gh-proxy mirror
curl -L "https://gh-proxy.com/https://github.com/AMAP-ML/SkillClaw/archive/refs/heads/main.zip" -o skillclaw.zip
unzip skillclaw.zip
# Result: SkillClaw-main/
```
Other mirrors that failed: `gitclone.com`, `hub.fastgit.xyz`.

### 2. PyPI Speed Fix
When pip install times out downloading dependencies:
```bash
pip config set global.index-url https://pypi.tuna.tsinghua.edu.cn/simple
```
This made all subsequent `pip install` commands fast.

### 3. Windows Path Handling (Critical)
The `write_file` tool in git-bash mangles `/c/Users/...` paths into `C:\c\Users\...`. 
**DO NOT use `write_file` for paths under `/c/Users/Administrator/`** — use one of:
- `python -c` inline script with `os.path.expanduser('~')`
- Terminal heredoc (`python << 'EOF' ... EOF`)
- Shell command that uses the MSYS path directly (e.g., `echo > path`)

### 4. SkillClaw ConfigStore Reads Nested Dict
`ConfigStore.load()` returns a nested dict structure, NOT flat YAML:
```yaml
# Correct (nested):
llm:
  provider: custom
  api_key: ""
skills:
  enabled: true
  dir: ~/.hermes/skills

# Wrong (flat):
llm_provider: custom
llm_api_key: ""
skills_dir: ~/.hermes/skills
```

### 5. SkillClaw Has No Pre-Installed Example Skills
The repo ships with zero example `SKILL.md` files. You must create your own under `~/.hermes/skills/<name>/SKILL.md` or configure `skills.dir` in config.

### 6. SkillClaw SKILL.md Format
Compatible with OpenClaw/MetaClaw format:
```yaml
---
name: my-skill
description: "When to use. When NOT to use."
metadata:
  skillclaw:
    category: coding
    emoji: "🔧"
    version: "1.0.0"
---
```
Categories: general, coding, research, data_analysis, security, communication, automation, agentic, productivity, common_mistakes

### 7. Minimum Viable Config for Single-User Local Loop
```yaml
claw_type: hermes
skills:
  enabled: true
  dir: ~/.hermes/skills
proxy:
  port: 30000
sharing:
  enabled: true
  backend: local
  local_root: ~/.skillclaw/local-share
prm:
  enabled: false
```

### 8. Startup Verification
```bash
skillclaw start --daemon
skillclaw status                 # Should show "running"
curl http://127.0.0.1:30000/healthz  # Should return {"ok":true}
tail ~/.skillclaw/skillclaw.log  # Look for "loaded N skills"
```

## What Works
- ✅ Client proxy: captures sessions, injects skills into prompts
- ✅ Skills loaded via SkillManager: SKILL.md in skills directory
- ✅ Dashboard: sync + serve for visualization
- ✅ Local sharing: sessions stored in local directory

## What Requires LLM API Key
- ❌ Evolve server (skillclaw-evolve-server): needs LLM credentials for session summarization/evolution
- ❌ PRM scoring: needs a PRM model endpoint