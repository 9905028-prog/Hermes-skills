# 核验 Hermes 是否最新（git fetch 挂死时的可靠通道）

适用：用户问「现在是什么版本 / 是不是最新」。本地版本用 §1.17 的 `git describe --tags` + `git log -1 --format='%H %cs'`；是否最新用下面的通道核验。

## 权威核验：GitHub compare API 走 Clash 代理

```bash
cd ~/.hermes/hermes-agent
python3 -c "
import requests
p={'http':'http://127.0.0.1:7897','https':'http://127.0.0.1:7897'}
d=requests.get('https://api.github.com/repos/NousResearch/hermes-agent/compare/'+open('/dev/stdin').read().strip()+'...main',proxies=p,timeout=25,headers={'User-Agent':'hermes-check'}).json()
print(d.get('status'),'ahead=',d.get('ahead_by'),'behind=',d.get('behind_by'))
" <<< "$(git rev-parse HEAD)"
# 输出 identical / ahead=0 / behind=0 = 本地 HEAD 即上游 main 最新
```

判读：`status=identical` → 最新；`status=behind` → 落后 `behind_by` 个 commit；`status=diverged` → 本地有未推送改动。

## 陷阱

- **`git fetch` 在代理已配的情况下仍会挂死，别当「代理没开」**：本机 `http.proxy=127.0.0.1:7897` 已设、7897 探活 OK，`git fetch official` 仍 90s 超时；同一代理下 python `requests` 同源 25s 内成功。判「是否最新」走 compare API，不依赖 `git fetch`，也不因 fetch 超时就断言「代理挂了」。
- **`web_extract` 拉 GitHub API 会截断 JSON**：`/commits/main`、`/compare/...` 只在 head+tail 窗口留前几段，`status`/`ahead_by`/`behind_by` 落在被省略的中间段。结构化 JSON 一律用 python `requests` 走 7897 代理，别用 `web_extract`。
- **`hermes --version` 的 "Up to date" 是本地缓存判断**：作参考不作准，权威结论以 compare API 为准。
- **macOS 无 `timeout` 命令**（GNU coreutils 未装）：git 挂死时别用 `timeout 100 git fetch`，直接走 compare API 或改用 python 子进程超时。
- **`git remote` 名不固定**：官方 remote 可能叫 `official`/`origin`/`upstream`，先 `git remote -v` 确认；用 GitHub compare API 时无需 remote，直接以官方仓库路径为准。
