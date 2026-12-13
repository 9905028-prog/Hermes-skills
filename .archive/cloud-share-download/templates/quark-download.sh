#!/bin/bash
# Quark Share Downloader Template
# Usage: ./quark-download.sh <share_id> [file_id] [password]

# 配置
USER_AGENT="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
REFERER="https://pan.quark.cn/"
ORIGIN="https://pan.quark.cn"
COOKIE_FILE="/tmp/quark_cookies.txt"

# 参数
SHARE_ID="$1"
FILE_ID="$2"  # 可选，如果URL中包含文件ID
PASSWORD="$3" # 可选，分享密码

if [ -z "$SHARE_ID" ]; then
    echo "Usage: $0 <share_id> [file_id] [password]"
    exit 1
fi

# 清理之前的cookie
rm -f "$COOKIE_FILE"

# 第一步：获取初始cookie
echo "Step 1: Getting initial cookie..."
curl -s -c "$COOKIE_FILE" \
     -H "User-Agent: $USER_AGENT" \
     -H "Referer: $REFERER" \
     -H "Origin: $ORIGIN" \
     "https://pan.quark.cn/s/$SHARE_ID" > /dev/null

if [ ! -s "$COOKIE_FILE" ]; then
    echo "Failed to get initial cookie"
    exit 1
fi

# 第二步：尝试获取文件详情（无密码）
echo "Step 2: Trying to get file details without password..."
DETAIL_URL="https://drive-pc.quark.cn/1/clouddrive/share/sharepage/detail?share_id=$SHARE_ID"
if [ -n "$FILE_ID" ]; then
    DETAIL_URL="$DETAIL_URL&fid=$FILE_ID"
fi

RESPONSE=$(curl -s -b "$COOKIE_FILE" \
               -H "User-Agent: $USER_AGENT" \
               -H "Referer: $REFERER" \
               -H "Origin: $ORIGIN" \
               "$DETAIL_URL")

echo "Response: $RESPONSE"

# 检查是否需要密码或stoken
if echo "$RESPONSE" | grep -q "missing pwd_id or stoken"; then
    echo "Need pwd_id or stoken..."
    
    # 第三步：获取stoken
    echo "Step 3: Getting stoken..."
    TOKEN_RESPONSE=$(curl -s -X POST "$COOKIE_FILE" \
                       -H "Content-Type: application/json" \
                       -H "User-Agent: $USER_AGENT" \
                       -H "Referer: $REFERER" \
                       -H "Origin: $ORIGIN" \
                       -d "{\"share_id\":\"$SHARE_ID\",\"pwd_id\":\"$PASSWORD\"}" \
                       "https://drive-pc.quark.cn/1/clouddrive/share/sharepage/token")
    
    echo "Token response: $TOKEN_RESPONSE"
    
    # 提取stoken（假设响应格式）
    STOKEN=$(echo "$TOKEN_RESPONSE" | grep -o '"stoken":"[^"]*"' | cut -d'"' -f4)
    
    if [ -z "$STOKEN" ]; then
        echo "Failed to get stoken"
        exit 1
    fi
    
    # 第四步：使用stoken获取详情
    echo "Step 4: Getting file details with stoken..."
    DETAIL_URL="$DETAIL_URL&stoken=$STOKEN"
    RESPONSE=$(curl -s -b "$COOKIE_FILE" \
                   -H "User-Agent: $USER_AGENT" \
                   -H "Referer: $REFERER" \
                   -H "Origin: $ORIGIN" \
                   "$DETAIL_URL")
    
    echo "Final response: $RESPONSE"
else
    echo "No password needed, got details directly:"
    echo "$RESPONSE"
fi

# 这里应该解析RESPONSE获取下载URL并下载文件
# 具体实现取决于API的返回格式
echo "Download URL parsing and file download would go here."
echo "Response contains: $RESPONSE"
