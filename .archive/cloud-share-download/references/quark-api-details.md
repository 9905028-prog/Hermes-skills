# Quark Cloud Share API Details (from session 2026-05-25)

## 观察到的API端点
1. 主页获取cookie: `https://pan.quark.cn/s/<share_id>`
   - 返回的HTML包含初始页面和JavaScript加载器
   - 重要Cookie: `ctoken`（用于后续请求）

2. 分享详情API: `https://drive-pc.quark.cn/1/clouddrive/share/sharepage/detail`
   - 必要参数: `share_id` (字符串)
   - 可选参数: `fid` (文件ID), `pwd_id` (密码ID, 可空), `stoken` (安全令牌)
   - 常见错误响应:
     ```json
     {"status":400,"code":14001,"message":"Bad Parameter: [guest missing pwd_id or stoken]"}
     ```

3. 获取安全令牌API: `https://drive-pc.quark.cn/1/clouddrive/share/sharepage/token`
   - 方法: POST
   - 必要参数: `share_id` (字符串), `pwd_id` (字符串, 可空)
   - 常见错误响应:
     ```json
     {"status":404,"code":41006,"message":"分享不存在"}
     ```
   - 注意: 此端点可能仅接受POST，GET会返回405 Method Not Allowed

## 请求头建议
基于本次会话的试验，以下请求头提高成功率:
- `User-Agent`: Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36
- `Referer`: https://pan.quark.cn/
- `Origin`: https://pan.quark.cn
- `Content-Type`: application/json (针对POST请求)

## 测试中的具体参数
在尝试访问分享 `https://pan.quark.cn/s/2868ae03f647#/share/docpdf/9c0aead2b25c4ccc83b421e30a745e18` 时:
- `share_id`: 2868ae03f647
- `fid`: 9c0aead2b25c4ccc83b421e30a745e18 (来自URL哈希部分)

## 未解决的问题
尽管尝试了多种组合，API consistently 返回需要 pwd_id 或 stoken，表明:
1. 分享可能设置了访问密码（需要正确的 pwd_id）
2. 或者需要先从分享页面执行JavaScript获取动态生成的 stoken
3. 或者分享链接本身需要特定的上下文（如已登录状态）

## 有效的调试步骤
1. 首先访问主页获取 cookie: `curl -c cookies.txt "https://pan.quark.cn/s/2868ae03f647"`
2. 使用获取的 cookie 访问详情API: `curl -b cookies.txt "https://drive-pc.quark.cn/1/clouddrive/share/sharepage/detail?share_id=2868ae03f647&fid=9c0aead2b25c4ccc83b421e30a745e18"`
3. 如仍失败，尝试获取token: `curl -X POST -H "Content-Type: application/json" -d '{"share_id":"2868ae03f647","pwd_id":""}' "https://drive-pc.quark.cn/1/clouddrive/share/sharepage/token" -b cookies.txt`

## 参考资料
- 类似项目: https://github.com/Pearsoon/quark (提供了获取stoken和详情的思路)
- API分析: 需要注意分享可能有不同的访问级别（公开、密码保护、私有）
