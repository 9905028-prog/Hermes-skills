# 模型响应速度测试流程

## 适用场景

用户要求测某模型（Agnes / DeepSeek / Sensenova / OpenRouter 等）的 API 响应速度。

## 前置条件

- provider 已在 `~/.hermes/config.yaml` 配置（api_key + base_url）
- 模型名在 `/v1/models` 列表中（先确认，防 404）

## 步骤

### 1. 获取 API key

```bash
source ~/.hermes/scripts/keychain-env.sh
echo $HERMES_AGNES_30_KEY  # 或对应 provider 的 key 变量
```

> keychain 项存为 `service=hermes.secrets` + `account=<VAR_NAME>`。
> 不要用 `security find-generic-password -s <keyname>`（查不到）。

### 2. 模型列表确认

```bash
curl -s "https://api.agnes-ai.cn/v1/models" \
  -H "Authorization: Bearer $HERMES_AGNES_30_KEY" \
  | python3 -c "import sys,json; print([m['id'] for m in json.load(sys.stdin).get('data',[])])"
```

### 3. 多次请求测延迟（推荐 10 次）

```bash
latencies=()
for i in $(seq 1 10); do
  start=$(date +%s%N)
  curl -s -X POST "https://api.agnes-ai.cn/v1/chat/completions" \
    -H "Content-Type: application/json" \
    -H "Authorization: Bearer $API_KEY" \
    -d '{"model":"agnes-3.0-flash","messages":[{"role":"user","content":"hi"}],"max_tokens":5}' \
    > /dev/null 2>&1
  end=$(date +%s%N)
  latencies+=($(( (end - start) / 1000000 )))
  echo "请求$i: ${latencies[$((i-1))]}ms"
done
```

### 4. 统计

```bash
sorted=($(printf '%s\n' "${latencies[@]}" | sort -n))
n=${#sorted[@]}
echo "最快: ${sorted[0]}ms | 最慢: ${sorted[$((n-1))]}ms"
# 中位数
if [ $((n % 2)) -eq 0 ]; then
  mid=$((n / 2))
  echo "中位数: $(( (sorted[$((mid-1))] + sorted[$mid]) / 2 ))ms"
else
  echo "中位数: ${sorted[$((n / 2))]}ms"
fi
# 均值
sum=0; for l in "${latencies[@]}"; do sum=$((sum + l)); done
echo "平均值: $((sum / n))ms"
```

## 判读标准

| 中位数 | 判读 |
|--------|------|
| <1s | 快 |
| 1-3s | 正常 |
| 3-5s | 偏慢，可接受 |
| >5s 或波动 >10s | 不稳定，生产需 fallback |

## 长文本测试（可选）

```bash
curl -s -X POST ".../chat/completions" \
  -H "Authorization: Bearer $API_KEY" \
  -d '{"model":"agnes-3.0-flash","messages":[{"role":"user","content":"写一篇500字短文"}],"max_tokens":1000}'
```

记录生成 500 字耗时，判断长上下文吞吐。

## 实测数据（2026-11-02）

- **Agnes 3.0 flash**：中位数 3.76s / 均值 5.77s / 最快 605ms / 最慢 28.4s。约 40% 请求 >5s，波动大。
- 长文本（593字）：6.3s。
- 可用模型列表：agnes-2.5-flash, agnes-2.5-pro, agnes-2.5-pro-alpha, agnes-2.5-pro-beta, agnes-3.0-flash。

> 数据会变，重测优先于引用旧值。
