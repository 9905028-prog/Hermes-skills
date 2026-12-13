---
name: searxng-selfhost
description: Self-host SearXNG search infrastructure. Covers Docker and pip-based deployment, public instance discovery, troubleshooting common installation issues (VC++ Build Tools on Windows), and service monitoring with watchdog scripts.
category: infrastructure
version: 1.0.0
---

# SearXNG Self-Hosting

> **版本**: v1.1.0 · 2026-07-15 结构优化

---

## 🔴 检查点设计

| 阶段 | 检查点 | STOP 条件 |
|------|--------|----------|
| 部署前 | CP-1: 公共实例可达性测试 | 任何公共实例返回 HTTP 200 → 无需自托管，直接结束 |
| 安装前 | CP-2: VC++ Build Tools 检查 | `pip install lxml` 失败 → 先装 Build Tools 或改用 `--only-binary` |
| 部署后 | CP-3: 健康检查验证 | curl 验证 /search 端点返回 200 + 有效 JSON |
| 运行中 | CP-4: Watchdog 服务监控 | 进程缺失 → 自动重启并记录日志 |

---

## 🔴 失败模式编码

| 失败场景 | 触发信号 | 应对策略 |
|----------|----------|----------|
| Docker pull 超时 | `docker: Error response from daemon` | 重试或换国内镜像源 |
| pip lxml 编译失败 | `Microsoft Visual C++ 14.0 or greater is required` | 安装 VC++ Build Tools 或 `pip install lxml --only-binary :all:` |
| 公共实例全部 000 | 所有测试返回 000 | 网络限制，必须自托管 |
| Watchdog 无法启动 | `Permission denied` / `port in use` | 检查端口占用，`netstat -an \| grep 8888` |
| settings.yml 配置错误 | 实例启动后搜索无结果 | 检查 engine 配置和 safesearch 设置 |

---

## 🚫 反例与黑名单

| 禁止操作 | 正确做法 |
|----------|----------|
| 直接 pip install 不先测试公共实例 | 先跑 Public Instance Testing Pattern |
| Windows 上用 pip 不装 Build Tools | 优先 Docker，或预装 VC++ Build Tools |
| 无 watchdog 直接长期运行 | 配 cron + watchdog 脚本 |
| 未设 SEARXNG_URL 就调用技能 | `hermes config set SEARXNG_URL` |

---

## 验证清单

- [ ] 公共实例可达性测试完成
- [ ] Docker/pip 部署成功，curl 返回 200
- [ ] `settings.yml` 配置已定制
- [ ] Watchdog 脚本已部署并测试重启逻辑
- [ ] `SEARXNG_URL` 环境变量已设置
- [ ] 端到端搜索测试通过

---

## 🔄 标准工作流

```
1. [CP-1] 测试公共实例 → 可用则跳过自托管
2. [CP-2] 选择部署方式：Docker（推荐）/ pip
3. 安装 → 配置 settings.yml
4. [CP-3] 健康检查验证
5. [CP-4] 部署 Watchdog + cron 定时监控
```

---

# Deploy and maintain a self-hosted SearXNG instance for privacy-respecting meta-search.

## When to Use

- Public SearXNG instances are unreachable from your network
- You need full control over search engines and configuration
- You want a reliable, always-available search backend for agent workflows

## Deployment Options

### Option 1: Docker (Recommended)

```bash
docker run -d -p 8888:8080 \
  -v $(pwd)/searxng:/etc/searxng \
  searxng/searxng:latest
```

Then set:
```bash
SEARXNG_URL=http://localhost:8888
```

### Option 2: pip Install (Windows Caveat)

```bash
pip install searx
```

**⚠️ Windows Pitfall**: `searx` depends on `lxml`, which requires **Microsoft Visual C++ Build Tools** to compile on Windows. If you see:
```
error: Microsoft Visual C++ 14.0 or greater is required.
```

**Fix**: Install Visual C++ Build Tools:
1. Download: https://visualstudio.microsoft.com/visual-cpp-build-tools/
2. Install "C++ 生成工具" (C++ Build Tools)
3. Re-run `pip install searx`

**Alternative**: Use pre-built wheels:
```bash
pip install lxml --only-binary :all:
pip install searx
```

## Configuration

After installation, configure `settings.yml`:
- Enable/disable search engines
- Set safesearch level
- Configure rate limiting
- Set UI theme and branding

Then run:
```bash
searx-run
```

## Public Instance Testing Pattern

Before self-hosting, test if any public instances are reachable:

```bash
# Test multiple instances
for url in "https://searx.funami.tech" "https://searx.tiekoetter.com" "https://search.bus-hit.me"; do
  echo -n "[$url] "
  curl -s --max-time 5 -o /dev/null -w "%{http_code}" "${url}/search?q=test&format=json&limit=1"
  echo ""
done
```

**Expected outcomes**:
- `200` → Instance is reachable
- `000` → Connection failed (network blocked or instance down)
- Other codes → Instance exists but may block queries

## Service Monitoring (Watchdog Pattern)

For long-running services, use a watchdog script that checks and restarts on failure:

```bash
#!/usr/bin/env bash
# watchdog pattern: check process, start if missing

LOG_DIR="$HOME/.hermes/cron/skillclaw-logs"
mkdir -p "$LOG_DIR"

check_process() {
    ps aux | grep -v grep | grep -q "$1"
}

if ! check_process "searx"; then
    echo "[$(date)] Starting SearXNG..." >> "$LOG_DIR/searx.log"
    nohup searx-run >> "$LOG_DIR/searx.log" 2>&1 &
fi
```

Schedule via cron for automatic recovery:
```
hermes cron create "5m" "Check and restart SearXNG if down" --script searx-watchdog.sh
```

## Verification

After deployment, verify the instance works:

```bash
curl -s "${SEARXNG_URL}/search?q=python&format=json&limit=3" | python -c "
import json, sys
data = json.load(sys.stdin)
for r in data.get('results', [])[:3]:
    print(f\"- {r['title']}\")
    print(f\"  {r['url']}\")
"
```

## Troubleshooting

| Problem | Likely Cause | Fix |
|---------|-------------|-----|
| `lxml` build fails on Windows | Missing VC++ Build Tools | Install from Microsoft, or use `--only-binary :all:` |
| Public instances return HTTP 000 | Network blocks foreign IPs | Self-host locally |
| Empty search results | Instance blocks certain queries | Check `settings.yml` engine config |
| Slow responses | Public instance overloaded | Self-host or find less-loaded instance |
| `SEARXNG_URL` not set | Missing env var | `hermes config set SEARXNG_URL http://localhost:8888` |

## Pitfalls

- **Always test public instances first** — self-hosting is unnecessary if a reachable public instance exists
- **Docker is preferred on Windows** — avoids VC++ Build Tools dependency entirely
- **Set `SEARXNG_URL` before using the skill** — `searxng-search` skill requires this env var
- **Use watchdog for production** — services can crash; automatic restart prevents downtime
- **Public instances may go down** — self-hosting provides reliability

## References

- Official docs: https://docs.searxng.org/
- Public instances: https://searx.space/
- GitHub: https://github.com/searxng/searxng
---

## 版本历史

| 版本 | 日期 | 变更 |
|------|------|------|
| 1.1.0 | 2026-07-15 | 补充检查点/失败模式/黑名单/验证清单/版本历史 |

