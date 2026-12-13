#!/usr/bin/env bash
# publish-carousel.sh — 经 Upload-Post API 发布 6 张轮播图到抖音+Instagram
# 用法: ./publish-carousel.sh <slides目录>   (slides目录含 slide-1.jpg..slide-6.jpg, 可选 caption.txt)
# 凭证: UPLOADPOST_TOKEN + UPLOADPOST_USER (免费注册 https://upload-post.com, 文档 https://docs.upload-post.com)
# 行为: 缺凭证/缺图/接口失败 -> 明确报错 exit 1; 成功 -> 写 /tmp/carousel/post-info.json (request_id 等)
set -euo pipefail
DIR="${1:?用法: ./publish-carousel.sh <slides目录>}"

if [ -z "${UPLOADPOST_TOKEN:-}" ] || [ -z "${UPLOADPOST_USER:-}" ]; then
  echo "ERROR: 缺 UPLOADPOST_TOKEN / UPLOADPOST_USER 环境变量。" >&2
  echo "  免费注册: https://upload-post.com → 控制台 → API Keys" >&2
  echo "  用法: export UPLOADPOST_TOKEN=... UPLOADPOST_USER=..." >&2
  exit 1
fi

# 校验 6 张图
ph=()
for i in 1 2 3 4 5 6; do
  f="$DIR/slide-$i.jpg"
  if [ ! -f "$f" ]; then echo "ERROR: 缺 $f（需先跑 generate-slides.sh）" >&2; exit 1; fi
  ph+=("$f")
done

tmp="$(mktemp -d)"
trap 'rm -rf "$tmp"' EXIT

# 组 multipart: photos[] + 平台参数
args=()
for f in "${ph[@]}"; do args+=(-F "photos[]=@$f"); done
args+=(-F "platform[]=tiktok" -F "platform[]=instagram")
args+=(-F "auto_add_music=true" -F "privacy_level=PUBLIC_TO_EVERYONE" -F "async_upload=true")
[ -f "$DIR/caption.txt" ] && args+=(-F "caption=@$DIR/caption.txt")

res="$tmp/res.json"
code="$(curl -s -o "$res" -w '%{http_code}' -X POST "https://api.upload-post.com/api/upload_photos" \
  -H "Authorization: Bearer $UPLOADPOST_TOKEN" -H "X-User: $UPLOADPOST_USER" "${args[@]}")"

echo "HTTP $code"; cat "$res"; echo
if [ "$code" -ge 200 ] && [ "$code" -lt 300 ] && grep -q 'request_id' "$res"; then
  rid="$(python3 -c 'import json,sys;print(json.load(open(sys.argv[1])).get("request_id",""))' "$res" 2>/dev/null || echo "")"
  mkdir -p /tmp/carousel
  python3 - "$rid" <<PY
import json,sys,datetime,os
d={"request_id":sys.argv[1] or None,"user":os.environ.get("UPLOADPOST_USER"),"platforms":["tiktok","instagram"],
   "published_at":datetime.datetime.now().isoformat(),"status":"submitted"}
json.dump(d,open("/tmp/carousel/post-info.json","w"),indent=2)
print("WROTE /tmp/carousel/post-info.json")
PY
  echo "OK 发布已提交, request_id=$rid"
  exit 0
fi
echo "ERROR: 发布失败 (HTTP $code)。常见原因: 凭证无效 / 平台未授权 / 图片格式不符。" >&2
exit 1
