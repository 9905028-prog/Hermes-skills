#!/bin/bash
# net_ab_bench.sh — 直连 vs 代理 批量 A/B 连通性对比（用户要稳定性数据时用）
# 用法: bash net_ab_bench.sh <url> <次数> [proxy]
# 例:   bash net_ab_bench.sh https://api.openrouter.ai/api/v1/models 50 http://127.0.0.1:7897
# 输出: /tmp/net_bench/direct.csv /tmp/net_bench/proxy.csv
#   字段格式: idx,http|starttransfer|total（http 与延迟用 | 分隔，逗号只分隔 idx）
# 解析坑: 勿用 csv.DictReader 按逗号解析——http 字段会变成 "1,200" 导致误判全失败。
#   正确解析: line.split(',')[1].split('|')。详见 clash-verge-rev-client.md「直连 vs 代理 A/B 批量对比」
URL="${1:?用法: $0 <url> <次数> [proxy]}"
N="${2:-30}"
PROXY="${3:-http://127.0.0.1:7897}"
OUTDIR="/tmp/net_bench"
mkdir -p "$OUTDIR"
DIRECT="$OUTDIR/direct.csv"
PROXYF="$OUTDIR/proxy.csv"
echo "idx,http,starttransfer,total" > "$DIRECT"
echo "idx,http,starttransfer,total" > "$PROXYF"

echo "[$(date '+%F %T')] 直连 $N 次开始 (--noproxy)"
for i in $(seq 1 "$N"); do
  R=$(curl -s -o /dev/null -w "%{http_code}|%{time_starttransfer}|%{time_total}" --max-time 20 --noproxy "*" "$URL" 2>/dev/null)
  echo "$i,$R" >> "$DIRECT"
done
echo "[$(date '+%F %T')] 直连完成，代理 $N 次开始 (-x $PROXY)"

for i in $(seq 1 "$N"); do
  R=$(curl -s -o /dev/null -w "%{http_code}|%{time_starttransfer}|%{time_total}" -x "$PROXY" --max-time 20 "$URL" 2>/dev/null)
  echo "$i,$R" >> "$PROXYF"
done
echo "[$(date '+%F %T')] 全部完成"
echo "done" > "$OUTDIR/DONE"
echo "结果: $DIRECT / $PROXYF"
# 统计示例（python3）:
# python3 -c "
# import statistics
# def st(p,label):
#   rows=[]
#   for ln in open(p).read().strip().split('\n')[1:]:
#     parts=ln.split(','); r=parts[1].split('|')
#     rows.append((int(parts[0]), int(r[0]), float(r[1]), float(r[2])))
#   succ=[r for r in rows if r[1]==200]; fail=[r[0] for r in rows if r[1]!=200]
#   print(f'{label}: 成功{len(succ)}/{len(rows)} 失败{len(fail)} {fail}')
#   if succ:
#     t0=[r[2] for r in succ]; tot=[r[3] for r in succ]
#     print(f'  首字节 avg{statistics.mean(t0):.2f} med{statistics.median(t0):.2f} | 总 avg{statistics.mean(tot):.2f} med{statistics.median(tot):.2f}')
# st('/tmp/net_bench/direct.csv','直连'); st('/tmp/net_bench/proxy.csv','代理')
# "
