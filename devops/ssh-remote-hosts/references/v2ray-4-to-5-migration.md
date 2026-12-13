# V2Ray 4.x → 5.x Migration Reference

Session: 2026-08-07, remote1 (152.70.251.129), Oracle Cloud CentOS 7
Installed via: 233boy one-click script (VMess + mKCP + dtls, port 8080)

## Upgrade summary

- **Before:** V2Ray 4.44.0 (2022-04-12, go1.17.3, 18MB binary)
- **After:** V2Ray 5.52.0 (2026-07-07, go1.26.1, 38MB binary)
- **Config:** VMess + mKCP (dtls) + routing unchanged
- **Client impact:** ZERO — same UUID, port, protocol. Clients connect as before.

## Full upgrade recipe

### 1. Backup

```bash
# Back up config, binary, and systemd service
sudo mkdir -p /root/v2ray-backup
sudo cp /etc/v2ray/config.json /root/v2ray-backup/
sudo cp /usr/local/bin/v2ray /root/v2ray-backup/v2ray.bak
sudo cp /etc/systemd/system/v2ray.service /root/v2ray-backup/v2ray.service.bak
```

### 2. Check latest version

```bash
curl -sL https://api.github.com/repos/v2fly/v2ray-core/releases/latest | python3 -c "import sys,json; d=json.load(sys.stdin); print(d['tag_name'] + ' released ' + d['published_at'][:10])"
```

Download URL pattern: `https://github.com/v2fly/v2ray-core/releases/download/v5.52.0/v2ray-linux-64.zip`

### 3. Download and extract

```bash
# Server in Korea had direct GitHub access (HTTP 200). If behind firewall, use gh-proxy.
wget -q --timeout=60 "https://github.com/v2fly/v2ray-core/releases/download/v5.52.0/v2ray-linux-64.zip" -O /tmp/v2ray-linux-64.zip
unzip -o /tmp/v2ray-linux-64.zip -d /tmp/v2ray-new/
# Contents: v2ray binary, geoip.dat, geosite.dat, geoip-only-cn-private.dat, config.json, systemd/
```

### 4. Stop old service and replace binary

```bash
sudo systemctl stop v2ray
sudo cp /tmp/v2ray-new/v2ray /usr/local/bin/v2ray-new
sudo chmod +x /usr/local/bin/v2ray-new
sudo cp /tmp/v2ray-new/*.dat /usr/local/lib/v2ray/  # update geoip/geosite
sudo mv /usr/local/bin/v2ray /usr/local/bin/v2ray.old
sudo mv /usr/local/bin/v2ray-new /usr/local/bin/v2ray
```

### 5. Fix config (mtproto removal + JSONC cleanup)

V2Ray 5.x removed `mtproto` protocol and `//` JSONC comments. Write a cleanup script locally and scp to server:

```python
# fix_v2ray_config.py — scp to server, run with sudo
import json

def strip_jsonc_comments(content):
    """Remove // line comments outside of strings."""
    result = []
    i = 0
    in_string = False
    n = len(content)
    while i < n:
        c = content[i]
        if c == '"' and (i == 0 or content[i-1] != '\\'):
            in_string = not in_string
        if not in_string and c == '/' and i+1 < n and content[i+1] == '/':
            while i < n and content[i] != '\n':
                i += 1
            result.append('\n')
            continue
        result.append(c)
        i += 1
    return ''.join(result)

path = "/etc/v2ray/config.json"
with open(path, "r") as f:
    c = json.loads(strip_jsonc_comments(f.read()))

# Remove mtproto outbound
c["outbounds"] = [o for o in c.get("outbounds", []) if o.get("protocol") != "mtproto"]

# Remove tg-in routing rules
c["routing"]["rules"] = [r for r in c.get("routing", {}).get("rules", [])
                         if "tg-in" not in str(r.get("inboundTag", []))]

# Clean string artifacts from commented-out inbounds
for key in ["inbounds", "outbounds"]:
    items = c.get(key, [])
    if isinstance(items, list):
        c[key] = [x for x in items if not isinstance(x, str)]

with open(path, "w") as f:
    json.dump(c, f, indent=2)
print("Config cleaned and written")
```

```bash
# Upload and run
scp fix_v2ray_config.py user@host:/tmp/
ssh user@host 'sudo python3 /tmp/fix_v2ray_config.py'
```

### 6. Update systemd service

```bash
sudo sed -i 's|ExecStart=.*v2ray -config.*|ExecStart=/usr/local/bin/v2ray run -c /etc/v2ray/config.json|' /etc/systemd/system/v2ray.service
sudo systemctl daemon-reload
```

### 7. Test config and start

```bash
sudo /usr/local/bin/v2ray test -c /etc/v2ray/config.json
# Expected: "Configuration OK."

sudo systemctl start v2ray
sleep 2
sudo systemctl is-active v2ray
# Expected: "active"
```

### 8. Verify

```bash
# Check process
ps aux | grep v2ray | grep -v grep
# /usr/local/bin/v2ray run -c /etc/v2ray/config.json

# Check UDP port (mKCP uses UDP)
sudo ss -ulnp | grep 8080

# Check version
/usr/local/bin/v2ray version | head -1

# Check logs
sudo tail -5 /var/log/v2ray/error.log
# Expected: "V2Ray 5.52.0 started"

# Clean up
rm -f /tmp/v2ray-linux-64.zip /tmp/fix_v2ray_config.py
rm -rf /tmp/v2ray-new/
```

## SSH heredoc pitfall

**Do NOT** embed Python code in SSH commands via heredoc like this:

```bash
ssh user@host 'sudo python3 << PYEOF
import json
# ... this will break due to quoting
PYEOF'
```

The nested quoting (SSH `'...'` + heredoc `<< PYEOF`) causes bash to mangle the script. **Always write the Python script locally first, then scp it.** This is reliable:

```bash
# Write locally
write_file("fix_v2ray_config.py", "...")
# Upload
scp -i ~/.ssh/key fix_v2ray_config.py user@host:/tmp/
# Run
ssh -i ~/.ssh/key user@host 'sudo python3 /tmp/fix_v2ray_config.py'
```

## china-mirror note

The `gh-proxy.com` mirror works for downloading tar.gz but is slow (~15s handshake for git clone). `ghproxy.com` (old domain) is dead. The server in Korea (Oracle Cloud) has direct GitHub access — no mirror needed. For the macOS machine, direct GitHub fails (HTTP 000), gh-proxy.com works.

## Config before/after

- **Before:** 149 lines, `//` comments, 3 outbounds (freedom, blackhole, mtproto), 4 routing rules
- **After:** clean JSON, 2 outbounds (freedom, blackhole), 3 routing rules (mtproto removed)
- **UUID preserved:** 66319273-6c85-4684-9d99-c508d9bf8d39 (unchanged)
- **Protocol preserved:** VMess + mKCP (dtls) + port 8080 (unchanged)