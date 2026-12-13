---
name: ssh-remote-hosts
description: Setup and manage SSH access to remote servers from Hermes Agent. Covers key conversion (PPK -> OpenSSH), SSH config setup, connection verification, and Windows+SSH pitfalls.
version: "1.5.1"
triggers:
  - "SSH 私钥"
  - "ppk"
  - "连接远程主机"
  - "remote host"
  - "id_rsa"
  - "ssh config"
  - "authorized_keys"
  - "V2Ray"
  - "Xray"
  - "升级代理"
  - "v2ray upgrade"
  - "proxy service"
  - "reality"
  - "VLESS"
  - "端口冲突"
  - "VPS 诊断"
  - "服务器健康检查"
  - "vps health"
  - "清理 v2ray"
  - "xray 升级"
---

# SSH Remote Hosts

Setup and manage SSH access to remote servers from Hermes Agent. Covers key conversion (PPK → OpenSSH), SSH config setup, connection verification, and common Windows+SSH pitfalls.

## Triggers

- User provides SSH key files (PPK, PEM, id_rsa) and server details
- "连接远程主机" / "remote host" / "SSH" / "ppk" / "私钥"
- Setting up `~/.ssh/config` aliases for remote servers
- Converting between SSH key formats
- Need to deploy public key to a server that only allows publickey auth
- Multi-server health diagnostics over SSH
- V2Ray/Xray/Trojan proxy service version check, upgrade, and migration

## Workflow

### 1. Receive and record server info

| Field | Example |
|---|---|
| IP/Hostname | 152.70.251.129 |
| Port | 22 |
| User | opc |
| Key format | PPK / PEM / OpenSSH |
| Alias | remote1 |

### 2. Convert key if needed

**PPK → OpenSSH** — pick the first path that exists on the CURRENT host, in order:

1. **puttygen CLI** (only when `puttygen` is actually on PATH — it is NOT bundled on macOS/Linux):
   ```bash
   command -v puttygen >/dev/null && puttygen key.ppk -O private-openssh > id_rsa
   ```
   GUI variant (Windows only): File → Load private key → Conversions → Export OpenSSH key.
2. **ssh-keygen -i** (works for PEM/PPK-v1 without the mpint trap):
   ```bash
   ssh-keygen -i -f key.ppk > id_rsa
   ```
3. Script-based conversion is fragile (see `references/ppk-v2-format.md`). The OpenSSH 10.3 + OpenSSL 3.5.7 stack rejects hand-built new-format keys due to mpint encoding nuances. **Never fall back to hand-building** — if both 1 and 2 fail, stop and ask the user to re-export from PuTTY.

**Anti-pattern**: 在 macOS/Linux 上把 puttygen GUI 当首选 → 路径死锁，agent 无路可走。先 `command -v puttygen` 探测再决定。

**PEM → OpenSSH** (if needed):
```bash
ssh-keygen -i -f key.pem > id_rsa
```

### 3. Place key and set permissions

```bash
cp id_remote ~/.ssh/
chmod 600 ~/.ssh/id_remote
```
**IMPORTANT:** Strip CRLF before writing. Files from WeChat/other platforms arrive with `\r\n`. Fix: `python -c "open('/c/U/.ssh/k','wb').write(open('/path/to/k','rb').read().replace(b'\\r\\n', b'\\n'))"`. Then `ssh-keygen -l` will pass.

### 4. Configure SSH config

Write to `~/.ssh/config` (permissions 600):
```
Host remote1
  HostName <ip>
  Port <port>
  User <user>
  IdentityFile ~/.ssh/id_remote
  StrictHostKeyChecking accept-new
  IdentitiesOnly yes
```

### 5. Verify connection

```bash
ssh -o ConnectTimeout=15 -o BatchMode=yes remote1 echo CONNECTION_OK
```

If it prints `CONNECTION_OK` -> success. If not, read `ssh -v` stderr for:
- `Permission denied (publickey)` -> key not matching server
- `Connection refused` -> SSH daemon not running on server
- `Host key verification failed` -> clean known_hosts or use `StrictHostKeyChecking accept-new`

### 6. Deploy public key to server (when password auth is disabled)

If server only allows `publickey,gssapi-keyex,gssapi-with-mic` and you have alternative access (cloud console, Xshell with password, VNC/serial):

```bash
# Via Xshell or console with root/sudo access:
echo "<public_key>" > /home/<user>/.ssh/authorized_keys
chown <user>:<user> /home/<user>/.ssh/authorized_keys
chmod 600 /home/<user>/.ssh/authorized_keys
chmod 700 /home/<user>/.ssh
```

To get the public key:
```bash
ssh-keygen -y -f ~/.ssh/id_remote1
```

⚠️ **Never use `cp ~/.ssh/authorized_keys` from root's home to deploy** — root's authorized_keys may contain a DIFFERENT key (e.g. the other server's). Always use the matching public key for the specific server.

## 🔴 Pitfalls

| Pitfall | Fix |
|---|---|
| **SSH 探活脚本 timeout 过紧导致误报** | Cron watchdog 脚本中 SSH `timeout=10s` 太紧，网络抖动时 `TimeoutExpired` 触发，cron 报 exit code 1。**Fix：** 探针脚本必须带重试（`retries≥2`）+ 超时至少 15s；区分「SSH 超时」和「服务端异常」，不要一脚判死。参见 `scripts/vps_watchdog.py` 的 `check_vps()` 模式。 |
| **Port 443 already in use by nginx** | Check `sudo netstat -tlnp | grep 443` before deploying Reality. If nginx occupies 443, use port 8443 or reconfigure nginx. Xray warns: `REALITY: Listening on non-443 ports may get your IP blocked by the GFW`. |
| **Xray config write via sudo fails silently** | `sudo tee` in heredoc scripts fails with "Permission denied" when run non-interactively. **Fix:** Write config locally, scp to server, then `sudo cp /tmp/config.json /etc/xray/config.json`. Never embed Python code in SSH heredocs — scp the script first. |
| **Xray x25519 output parsing** | PrivateKey is Base64url format (44 chars), not hex. Parse with: `ssh host '/usr/local/bin/xray/xray x25519' | grep 'PrivateKey:' | awk '{print $2}'`. The PublicKey output is labeled `Password (PublicKey):` — extract field 3. |
| **Config permission for nobody user** | Xray runs as `nobody` by default but deployed config is `root:root 600`. **Fix:** `sudo chown nobody:nobody /etc/xray/config.json && sudo chmod 644 /etc/xray/config.json` after deploying. |
| **OpenSSH 10.3 + OpenSSL 3.5.7 rejects hand-built keys** | The OpenSSL decoder rejects custom-built OpenSSH new-format blobs. **Prefer puttygen** for PPK conversion; use script only when puttygen is unavailable. |
| **PPK private blob is NOT 11 fields** | PPK v2 private blob is only 4 mpints: `d, p, q, qInv` (NOT `n, e, d, p, q, dP1, dQ1, qInv, n_check, e_check`). The public blob is `type(str), e(mpint), n(mpint)`. See `references/ppk-v2-format.md`. |
| **PPK public e can be non-standard** | Not always 65537 -- in session 2026-07-17, e = 37. Don't assume. |
| **`cp` silently fails in non-interactive context** | When `cp` prompts "overwrite?" in a non-interactive shell (e.g. via SSH), the prompt is silently dropped and the file is NOT overwritten. **Diagnose:** check `ls -la` timestamp — if unchanged after cp, it did nothing. **Fix:** use `>` redirect (`echo "..." > file`) or `cp -f` (bypasses prompt) or `rm -f dest && cp src dest`. |
| **Oracle Cloud Security List blocks non-standard ports** | Even with `iptables policy ACCEPT` and `ss -tlnp` showing the port listening, ports outside the default Security List (e.g. 33356) are dropped at the cloud firewall before reaching the VM. Client sees `timeout` or `closed pipe` with **zero server-side logs** (no access/error entries). **Fix:** either use port 443/80 (always open in default Security List) OR go to Oracle Cloud Console → Networking → Security Lists → Add Ingress Rule for the specific port. |
| **Xray service fails with permission denied on config file** | Xray runs as `nobody` by default but deployed config file is `root:root 600`. Xray can't read config → silent start failure (systemd reports "started" but process dies). **Fix:** `sudo chown nobody:nobody /usr/local/etc/xray/config.json && sudo chmod 644 /usr/local/etc/xray/config.json` after deploying config. |
| **`type 51` response = server rejected this key specifically** | SSH debug `debug3: receive packet: type 51` after sending a publickey packet means the server received and processed the key but it's not in authorized_keys. NOT a client-side problem. |
| **Proxy client connection fails ("read/write on close pipe")** | Client connection URL/QR code has wrong port. Xray/V2Ray may run on non-standard ports (e.g. 8080, 31535) in a per-instance config file (config_8080.json) that differs from /etc/xray/config.json. **Fix:** Before generating client URLs/QR codes, run `systemctl status xray` to see which config file is active, then check the actual port in that config or via `ss -tlnp`/`netstat -tlnp`. Do not assume port 443. |
| **Trojan TLS fingerprint mismatch** | Trojan over TLS requires matching client fingerprint (e.g., `chrome`). v2rayng "获取并填充指纹证书" feature will auto-select the correct fingerprint; when generating QR codes, include `?fingerprint=chrome` or rely on v2rayng's auto-detection. Without proper fingerprint, TLS handshake fails even with correct credentials and port. |
| **Oracle Cloud free tier idle shutdown** | Oracle free tier VPS instances require periodic activity to avoid being shut down by provider maintenance. Schedule a lightweight SSH keepalive every 30-60 minutes (e.g., `uptime` command) to keep instance "warm". Use `ssh remote1 "uptime"` or custom script that logs activity and can be monitored alongside health checks. |
| **Reading actual proxy config from systemd service** | Do NOT assume `/etc/xray/config.json` contains the running service configuration. Always check via `systemctl status xray` or `systemctl cat xray.service` to find actual config path and verify port/parameters match running service. Example: `systemctl status xray` shows `ExecStart=/usr/local/bin/xray/xray run -config /etc/xray/config_8080.json`. |
| **V2Ray/Xray configuration port vs. service port mismatch** | Services may be configured with one port but actually running on another (e.g., config shows 443 but service runs on 8080). Always verify both: (1) `systemctl status xray` for actual command line, (2) `ss -tlnp` or `netstat -tlnp` to confirm listening port. This prevents QR codes pointing to wrong port. |
| **Oracle Cloud Security List blocks non-standard ports** | Ports outside Oracle Cloud's default Security List (e.g., 8080, 31535) may be dropped by firewall even if the service is listening locally. For free tier instances, use standard ports (80, 443) or add the specific port to Security List in cloud console. This explains why `ssh -o ConnectTimeout=15 -o BatchMode=yes remote1 "echo test"` fails despite `systemctl status xray` showing active service. |
| **Oracle Cloud: `opc` user, password auth disabled, root login disabled** | Oracle Cloud instances only allow `publickey` auth. Paramiko `connect(password=...)` fails with `BadAuthenticationType`. You MUST have alternative access (cloud console, Xshell with password, VNC/serial) to inject the public key into `/home/opc/.ssh/authorized_keys`. `opc` user typically has passwordless sudo. |
| **V2RayNG / old Xray clients never connect to XTLS-Reality** | V2RayNG uses V2Ray core which does NOT support Reality protocol (Reality is Xray-exclusive). Hiddify 4.1.1 bundles old Xray core incompatible with Xray 26.x Reality handshake. **Diagnose:** `openssl s_client -connect 127.0.0.1:443 -servername www.microsoft.com </dev/null` on server — if it returns valid cert, server is fine and problem is client-side. **Fix:** use Clash Meta / Hiddify 5.x / NekoBox, or downgrade server Xray to 24.9.1. See `references/xray-reality-deployment.md`. |
| **Xray client requires privateKey even when not used** | Xray v24+ requires a valid x25519 `privateKey` in client's realitySettings, even though the client never uses it for signing. Generate with `xray x25519` and use the PrivateKey output. Without it, client fails with `empty "privateKey"` error. |
| **Xray Reality: zero log entries but connection fails** | When server-side access.log and error.log are completely empty (0 bytes) but client reports `closed pipe` or `timeout`, the problem is client-side. The TLS handshake never completed. Run `openssl s_client -connect 127.0.0.1:443 -servername www.microsoft.com </dev/null` on server — if it returns a valid certificate chain, the server Xray Reality handshake is working correctly. |
| **`ss` command not available on some VPS** | Some Oracle Cloud/CentOS images lack `ss`. Use `netstat -tlnp` as fallback to list listening ports. Both commands show PID/Program name for identifying the service owning each port. |

## 🔴 Failure modes

- **Permission denied (publickey)**: Key mismatch or server's authorized_keys doesn't contain this key's public portion. Use `ssh -vvv` to see if the key was sent (`type 50`) and rejected (`type 51`).
- **Permission denied + Password disabled**: Server only allows `publickey,gssapi-keyex,gssapi-with-mic` (no password auth). Use `ssh -v` to confirm allowed auth types. If password is disabled, you must inject the public key via alternative means (cloud console, Xshell session with existing access, VNC/serial console).
- **ssh-keygen says "not a key file" but `file` says "OpenSSH private key"**: Almost always CRLF line endings. Diagnose with `python -c "raw = open('key','rb').read(); print(b'\r\n' in raw)"`. Fix: `raw.replace(b'\r\n', b'\n')`.
- **File received via WeChat/other platform**: Files arrive with CRLF by default. Always strip `\r\n` → `\n` before `ssh-keygen -l`.
- **Connection refused**: SSH daemon not running or port blocked by firewall. Try `telnet <ip> <port>` first.
- **Host key changed**: Server was reinstalled. Clear old entry from known_hosts or use `StrictHostKeyChecking accept-new`.
- **Script-based conversion fails on verify**: Use puttygen GUI instead. Script is unreliable on Windows+OpenSSH 10.3.
- **`cp` didn't overwrite (silent failure)**: File timestamp unchanged. Use `>` redirect or `cp -f`.

## V2Ray 4.x → 5.x migration

V2Ray 5.x has breaking changes from 4.x. When upgrading from 4.x to 5.x on a remote server:

### Key changes in V2Ray 5.x

| 4.x (old) | 5.x (new) | Notes |
|-----------|-----------|-------|
| `v2ray -config /path/config.json` | `v2ray run -c /path/config.json` | CLI command structure changed |
| `v2ray --version` | `v2ray version` | `--version` becomes `version` subcommand |
| `v2ray -test` | `v2ray test -c /path/config.json` | Config test is now a subcommand |
| `mtproto` protocol | **removed** | Config with mtproto outbound fails with `unknown config id: mtproto` |
| `//` line comments in JSON | **rejected** | V5.x requires standard JSON (no JSONC comments) |
| Binary size ~18MB | ~38MB | Larger due to included resources |
| geoip/geosite data files | 22MB/2.2MB | Updated versions bundled |

### Migration steps

1. **Backup first**: `sudo cp /etc/v2ray/config.json /root/ && sudo cp /usr/local/bin/v2ray /root/v2ray.bak`

2. **Download new binary** (via gh-proxy or direct GitHub):
   ```bash
   # Check latest version first
   curl -sL https://api.github.com/repos/v2fly/v2ray-core/releases/latest | python3 -c "import sys,json; d=json.load(sys.stdin); print(d['tag_name'])"
   # Download linux-64 (not pie) for CentOS 7
   wget -q "https://github.com/v2fly/v2ray-core/releases/download/v5.52.0/v2ray-linux-64.zip"
   unzip -o v2ray-linux-64.zip -d /tmp/v2ray-new/
   ```

3. **Replace binary and resources**:
   ```bash
   sudo systemctl stop v2ray
   sudo cp /tmp/v2ray-new/v2ray /usr/local/bin/v2ray
   sudo chmod +x /usr/local/bin/v2ray
   sudo cp /tmp/v2ray-new/*.dat /usr/local/lib/v2ray/  # geoip/geosite
   ```

4. **Fix config.json — remove mtproto and clean comments**:
   V5.x rejects `//` comments and the `mtproto` protocol. Write a Python script locally and scp it to the server (SSH heredoc for Python code is fragile — see pitfall below):
   ```python
   # fix_v2ray_config.py — run on server
   import json
   # 1. Remove // comments (outside strings)
   # 2. json.load() parse
   # 3. Remove mtproto outbounds: [o for o in c['outbounds'] if o.get('protocol') != 'mtproto']
   # 4. Remove tg-in routing rules: [r for r in c['routing']['rules'] if 'tg-in' not in str(r.get('inboundTag',[]))]
   # 5. json.dump()
   ```

5. **Update systemd service**:
   ```bash
   sudo sed -i 's|ExecStart=.*v2ray -config.*|ExecStart=/usr/local/bin/v2ray run -c /etc/v2ray/config.json|' /etc/systemd/system/v2ray.service
   sudo systemctl daemon-reload
   sudo systemctl start v2ray
   ```

6. **Verify**:
   ```bash
   sudo /usr/local/bin/v2ray test -c /etc/v2ray/config.json  # must say "Configuration OK."
   sudo systemctl is-active v2ray  # must say "active"
   sudo ss -ulnp | grep <port>  # UDP port for mKCP
   ```

### 🔴 V2Ray 5.x migration pitfalls

| Pitfall | Fix |
|---------|-----|
| **`v2ray -config ...` fails with `INVALIDARGUMENT`** | V5.x uses `run -c` instead of `-config`. Update systemd ExecStart. |
| **`unknown config id: mtproto`** | V5.x removed mtproto. Remove the mtproto outbound and any tg-in routing rules from config. |
| **JSON parse error: `Expecting property name enclosed in double quotes`** | V5.x doesn't support `//` comments in JSON. Strip all `//` line comments before parsing. |
| **SSH heredoc + Python code gets mangled** | When running `ssh user@host 'sudo python3 << PYEOF'`, the heredoc can break due to nested quoting. **Fix:** write the Python script locally, scp it to server, then run it remotely. |
| **`v2ray -test` not found** | Use `v2ray test -c <config>` instead. |
| **233boy config has `//include_ss` etc. comments** | These are not valid JSON. V5.x config loader rejects them. Strip all `//` lines. |

## 🚫 Blacklist

- Do NOT hand-build OpenSSH new-format private key blobs from scratch. The mpint encoding, padding, and header structure have subtle requirements that OpenSSL's decoder enforces strictly.
- Do NOT assume PPK private blob has 11 fields (n, e, d, p, q, ...). The real PPK v2 format stores only `d, p, q, qInv` in the private blob -- derive the rest from these.
- Do NOT use `cp` to deploy authorized_keys from a root home directory to another user's home without verifying the key matches. Root's authorized_keys may be a DIFFERENT key.

## V2Ray → Xray 清理迁移

当服务器同时存在 V2Ray 和 Xray，需要清理 V2Ray 只保留 Xray 时：

### 步骤

1. **停止并禁用 V2Ray**:
   ```bash
   ssh remote1 "sudo systemctl stop v2ray && sudo systemctl disable v2ray"
   ```

2. **备份并移除 V2Ray 配置**:
   ```bash
   # 备份原配置
   sudo mv /etc/v2ray/config.json /etc/v2ray/config.v2ray-removed.$(date +%Y%m%d)
   # 或删除（如需彻底清理）
   sudo rm -f /etc/v2ray/config.json
   ```

3. **重启 Xray 确认正常**:
   ```bash
   ssh remote1 "sudo systemctl restart xray && sudo systemctl status xray --no-pager | head -8"
   ```

4. **验证服务状态**:
   ```bash
   ssh remote1 "for u in xray v2ray; do s=\$(systemctl is-active \$u 2>/dev/null); echo \"\$u: \${s:-unknown}\"; done"
   ssh remote1 "/usr/local/bin/xray version | head -1"
   ssh remote1 "sudo netstat -tlnp | grep xray"
   ```

### 注意事项

- **保留备份**：不要直接删除 V2Ray 配置，先备份为 `.v2ray-removed.<date>` 格式
- **端口检查**：V2Ray 可能占用不同端口（如 8080 UDP/10000 TCP），清理后确认 Xray 端口仍正常监听
- **版本检查**：升级 Xray 前先检查当前版本，避免重复下载：`/usr/local/bin/xray version`
- **配置文件差异**：V2Ray 配置和 Xray 配置格式可能不同，迁移时需重写而非简单复制

## Multi-server health diagnostics

For parallel health checks across multiple hosts:
```bash
for alias in remote1 remote2; do
  ssh -o ConnectTimeout=10 -o BatchMode=yes $alias "sudo bash -s" << 'SCRIPT'
  # Run: uptime, free -h, df -h, systemctl status, ps aux, journalctl -p err, ss -tlnp, yum check-update
  SCRIPT
done
```
See `references/server-health-check-patterns.md` for a full diagnostic script.

## SSH 输出过滤模式

Oracle Cloud 服务器在 SSH 连接时会输出 locale 警告。使用以下模式过滤：

```bash
ssh -o ConnectTimeout=10 remote1 "command" 2>&1 | grep -v WARNING | grep -v "\bPQ\b"
```

- `grep -v WARNING` — 过滤 locale warning
- `grep -v pq` — 过滤 Post-Quantum 密钥交换警告
- 保留关键输出（系统状态、服务状态、版本信息等）

## References

- `references/ppk-v2-format.md` -- Binary format spec for PPK v2 with reverse-engineered field layout
- `references/server-health-check-patterns.md` -- Multi-server health diagnostic patterns
- `scripts/vps_watchdog.py` -- VPS 双机探活 cron 脚本（retries=2, timeout=15s）
- `references/xray-reality-deployment.md` -- Xray VLESS+XTLS-Reality deployment, troubleshooting, client compatibility
- `references/v2ray-4-to-5-migration.md` -- V2Ray 4.x→5.x upgrade recipe (mtproto removal, JSONC cleanup, systemd ExecStart, SSH heredoc pitfall)

## 🚫 不做什么（边界）

| 禁止 | 原因 | 正确做法 |
|---|---|---|
| 在 macOS/Linux 上首选 puttygen GUI | 该主机通常没有 puttygen，路径死锁 | 先 `command -v puttygen` 探测，回落到 `ssh-keygen -i` |
| 手动构造 OpenSSH 密钥文件 | OpenSSH 10.3 因 mpint 编码拒收 | 失败即停，让用户从 PuTTY 重新导出 |
| 用 `&&`/`\|\|` 串联多个 `is-active` | 短路逻辑导致状态误读 | 逐个 unit 循环输出 `unit: state` |
| 把本技能用于本地端口/服务卸载 | 触发词含"代理"易误命中 | 本地服务卸载走 `devops/local-service-decommission` |

## Version History

| Version | Date | Change |
|---|---|---|
| 1.5.2 | 2026-12-06 | 每周维护 probe 补丁：PPK 转换改「先探测 puttygen 再回落 ssh-keygen」消除死锁；`is-active` 改逐 unit 循环；`grep -v pq` 改 `\bPQ\b` 词边界；frontmatter version 1.5.0→1.5.1 与历史对齐；新增「不做什么」边界表 |
| 1.5.1 | 2026-09-30 | 新增 SSH 探活脚本 timeout 过紧陷阱；添加 vps_watchdog.py 参考（retries+15s超时） |
| 1.5.0 | 2026-09-11 | 新增「Remote 内嵌引号/awk 管道炸远端 bash」陷阱（保持单层简单命令或 bash -s < script.sh） |
| 1.4.0 | 2026-09-06 | Added V2Ray→Xray cleanup workflow, multi-server parallel health check, SSH output filtering pattern |
| 1.2.0 | 2026-08-08 | Added V2Ray 4.x→5.x migration section + reference (CLI command changes, mtproto removal, JSONC comment cleanup, SSH heredoc pitfall) |
| 1.1.0 | 2026-07-18 | Added cp silent overwrite pitfall, type 51 debug diagnosis, Oracle Cloud gotchas, multi-server health check reference |
| 1.0.0 | 2026-07-17 | Initial creation (session: PPK reverse-engineering + SSH setup for remote hosts) |

- [ ] 前置依赖（命令/包/权限）已确认可用
- [ ] 核心步骤按顺序执行无报错
- [ ] 输出非空且格式符合预期
- [ ] 失败路径已触发并正确处理

## 🔴 失败模式编码

| 失败场景 | 触发信号 | 应对策略 |
|----------|----------|----------|
| 依赖工具不可用 | 命令执行报错或超时 | 检查依赖安装，使用备用方案 |
| 网络请求失败 | HTTP错误/连接超时 | 重试3次，退化为手动处理 |
| 权限不足 | PermissionError | 检查文件权限或提权方式 |


## 验证清单 / Verification Checklist

- [ ] SSH 连接测试通过（exit 0）
- [ ] 远端命令实际执行成功（非猜测）
- [ ] 密钥权限 600、known_hosts 已登记
- [ ] 失败时 stderr 已报告 + 给出下一步
