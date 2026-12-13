# Xray Reality Deployment & Troubleshooting

## Quick Reference: V2Ray → Xray Upgrade Workflow

**When to use**: Existing V2Ray server needs Reality protocol support (V2Ray core does not support Reality).

### Steps

1. **Backup current config and binary**
   ```bash
   sudo cp /etc/v2ray/config.json /etc/v2ray/config.json.bak.$(date +%Y%m%d_%H%M%S)
   sudo cp /usr/local/bin/v2ray /usr/local/bin/v2ray.bak
   ```

2. **Download Xray-core**
   ```bash
   curl -sL https://api.github.com/repos/XTLS/Xray-core/releases/latest | grep browser_download_url | grep linux-64 | awk -F\" '{print $4}' | xargs -I{} curl -sLO {}
   unzip -o Xray-linux-64.zip -d /usr/local/bin/xray/
   sudo chmod +x /usr/local/bin/xray/xray
   ```

3. **Generate REALITY keys**
   ```bash
   ssh remote_host '/usr/local/bin/xray/xray x25519'
   # Extract PrivateKey (field 2 after 'PrivateKey:')
   # Extract PublicKey (field 3 after 'Password (PublicKey):')
   # Generate UUID: cat /proc/sys/kernel/random/uuid
   ```

4. **Write config locally, scp to server**
   ```bash
   # Create config.json locally with generated keys
   # NEVER embed Python in SSH heredoc — scp the file first
   scp config.json remote_host:/tmp/
   ssh remote_host "sudo cp /tmp/config.json /etc/xray/config.json"
   ```

5. **Set permissions and start**
   ```bash
   ssh remote_host "sudo chown nobody:nobody /etc/xray/config.json && sudo chmod 644 /etc/xray/config.json"
   ssh remote_host "sudo systemctl daemon-reload && sudo systemctl enable xray && sudo systemctl restart xray"
   ```

6. **Verify**
   ```bash
   ssh remote_host "sudo systemctl status xray --no-pager | head -5"
   ssh remote_host "sudo ss -tlnp | grep 443"
   ssh remote_host "curl -s https://ip.sb"
   ```

---

## Problem patterns discovered

### 1. V2RayNG never connects to XTLS-Reality

**Symptom**: `io: read/write on closed pipe` on both old and new V2RayNG versions.

**Root cause**: V2RayNG uses **V2Ray core**, which does NOT support Reality protocol. Reality is Xray-exclusive. V2RayNG has no Xray engine — it can never complete a Reality handshake.

**Fix**: Use an Xray-based client instead:
- **Clash Meta** (MetaCubeX): https://github.com/MetaCubeX/Clash.Meta/releases
- **Hiddify** (next gen): https://github.com/hiddify/hiddify-next
- **NekoBox**: https://github.com/MatsuriDayo/nekoray/releases
- **Xray official Android client**

---

### 2. Xray 26.x incompatible with Hiddify 4.1.1

**Symptom**: Hiddify shows "连接中，超时" (connecting, timeout). Server Xray access.log and error.log are completely empty (zero bytes) — no connection ever reaches Xray.

**Root cause**: Hiddify 4.1.1 bundles an older Xray core that doesn't speak the Xray 26.x Reality handshake protocol. Connection is established but drops before Reality handshake completes.

**Diagnose**: Run local test on server:
```bash
openssl s_client -connect 127.0.0.1:443 -servername www.microsoft.com </dev/null
```
If this returns a valid Microsoft certificate → server Xray Reality handshake works fine. Problem is client-side.

**Fix**: Either:
- **Option A**: Upgrade Hiddify to latest (5.x) which bundles compatible Xray
- **Option B**: Downgrade server Xray to v24.9.1:
  ```bash
  sudo bash -c "$(curl -L https://github.com/XTLS/Xray-install/raw/main/install-release.sh)" @ uninstall
  sudo bash -c "$(curl -L https://github.com/XTLS/Xray-install/raw/main/install-release.sh)" @ install --version 24.9.1
  sudo systemctl restart xray
  ```

---

### 3. Xray systemd "active (running)" but process immediately dies

**Symptom**: `systemctl status xray` shows `Active: active (running)` but then immediately shows `failed` on next check. Or process is started but no connections accepted.

**Root cause**: Xray runs as `nobody` user but config file is `root:root 600`. Process starts, reads config, finds permissions wrong, exits silently. systemd reports "started" before exit completes.

**Fix**:
```bash
sudo chown nobody:nobody /usr/local/etc/xray/config.json
sudo chmod 644 /usr/local/etc/xray/config.json
sudo systemctl restart xray
```

---

### 4. Xray client config requires privateKey even though it's not used

**Symptom**: `xray` client fails to start with `empty "privateKey"` error in realitySettings.

**Root cause**: Xray v24+ requires a valid x25519 `privateKey` in the client's realitySettings, even though the client never actually uses it for signing. It must be a properly formatted x25519 private key.

**Fix**: Generate valid client keypair:
```bash
/usr/local/bin/xray x25519
# Output:
# PrivateKey: <44-char key>
# Password (PublicKey): <44-char key>
# Hash32: <hash>
```
Use the `PrivateKey` value in client config's `realitySettings.privateKey`.

---

### 5. Port selection matters for Reality protocol

**Best practice**: Use port 443 (or 80) for Reality — these are always in Oracle Cloud's default Security List and less likely to be blocked by GFW.

Xray itself warns: `REALITY: Listening on non-443 ports may get your IP blocked by the GFW`

If you must use non-standard port:
- Add ingress rule in Oracle Cloud Console → Networking → Security Lists
- Or use VLESS + TLS (requires domain + SSL) instead of Reality

---

### 6. Reality protocol verification checklist

When a client can't connect to Reality, systematically check:

| Step | Command | Expected |
|------|---------|----------|
| Xray service running | `systemctl status xray` | active (running) |
| Port listening | `ss -tlnp \| grep 443` | LISTEN by xray |
| Reality handshake works | `openssl s_client -connect 127.0.0.1:443 -servername www.microsoft.com </dev/null` | Returns Microsoft certificate chain |
| Config valid | `cat /usr/local/etc/xray/config.json` | Valid JSON with correct privateKey/shortId |
| Config readable by nobody | `ls -la /usr/local/etc/xray/config.json` | `nobody:nobody` or world-readable |
| Cloud firewall | Check Oracle Security List | 443 in ingress rules |

If all pass → problem is client-side (wrong app, wrong version, wrong config).

---

## Server config template (VLESS + XTLS-Reality, port 443)

```json
{
  "log": { "loglevel": "warning" },
  "inbounds": [{
    "port": 443,
    "protocol": "vless",
    "settings": {
      "clients": [{"id": "<UUID>", "level": 0}],
      "decryption": "none"
    },
    "streamSettings": {
      "network": "tcp",
      "security": "reality",
      "realitySettings": {
        "dest": "www.microsoft.com:443",
        "serverNames": ["www.microsoft.com", "login.microsoft.com"],
        "privateKey": "<SERVER_PRIVATE_KEY>",
        "shortIds": ["<16-hex-short-id>"],
        "maxTimeDiff": 70000,
        "show": false
      }
    }
  }],
  "outbounds": [{
    "protocol": "freedom",
    "tag": "direct"
  }]
}
```

## Client subscription link format

```
vless://<UUID>@<IP>:443?type=tcp&security=reality&sni=www.microsoft.com&pbk=<SERVER_PUBLIC_KEY>&sid=<SHORT_ID>&fp=chrome&alpn=http%2F1.1
```

---

## Session-specific notes

### Session 2026-07-17/18 findings
- remote2 (146.56.175.137): Xray 26.3.27 installed, Reality handshake verified with openssl, but Hiddify 4.1.1 incompatible
- Key pair: `xray x25519` → PrivateKey `WFbOVEsKGsONfNJlbGL0OaXBt_3C3PCTG3JA3Lf3FmA`, PublicKey `bML3-Y5yBdy825pMWriPMYtEK6Xf4jhR_O8JuBEgHk0`
- UUID: `979b5a06333987515077f645ac4a15fa`, shortId: `8ebf066aa3e11691`
- Xray download URL: `https://github.com/XTLS/Xray-core/releases/download/v26.3.27/Xray-linux-64.zip`
- install script: `bash -c "$(curl -L https://github.com/XTLS/Xray-install/raw/main/install-release.sh)" @ install`

---

### Session 2026-07-19 findings — VLESS+TCP no-TLS fallback

**Scenario**: V2RayNG 2.2.6 must connect, but Reality is not supported (V2Ray core).

**Solution**: Deploy VLESS + TCP with no TLS (security=none). This is fully V2RayNG-compatible and works on the same Oracle Cloud node where port 443 is already open in the Security List.

**Server config (port 443, no TLS):**
```json
{
  "log": {"loglevel": "warning"},
  "inbounds": [{
    "port": 443,
    "protocol": "vless",
    "settings": {
      "clients": [{"id": "<UUID>", "level": 0}],
      "decryption": "none"
    },
    "streamSettings": {
      "network": "tcp",
      "security": "none"
    }
  }],
  "outbounds": [{"protocol": "freedom", "tag": "direct"}]
}
```

**Subscription link (no TLS):**
```
vless://<UUID>@<server_ip>:443?encryption=none&security=none
```

**Trade-off**: No TLS means traffic is plaintext — acceptable for cloud-hosted nodes where IP is the trust anchor, but visible to intermediaries. If TLS is required, use VLESS + WebSocket + TLS with a real domain + SSL certificate.

---

## Version History

| Version | Date | Change |
|---|---|---|
| 1.3.0 | 2026-09-06 | Added port-443-nginx-conflict pitfall, config-write sudo fix, x25519 output parsing guide |
| 1.2.0 | 2026-07-19 | Added VLESS+TCP no-TLS fallback for V2RayNG compatibility; documented Xray 26.x vs Hiddify 4.1.1 incompatibility |
| 1.1.0 | 2026-07-18 | Added cp silent overwrite pitfall, type 51 debug, Oracle Cloud gotchas |
| 1.0.0 | 2026-07-17 | Initial Xray VLESS+XTLS-Reality deployment reference |
