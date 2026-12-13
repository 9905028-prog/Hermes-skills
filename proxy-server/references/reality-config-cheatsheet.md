# REALITY Config Cheatsheet

## Minimal VLESS REALITY Config
```json
{
  "inbounds": [{
    "port": 443,
    "listen": "0.0.0.0",
    "protocol": "vless",
    "settings": {
      "clients": [{"id": "<uuid>", "flow": "xtls-rprx-vision"}],
      "decryption": "none"
    },
    "streamSettings": {
      "network": "tcp",
      "security": "reality",
      "realitySettings": {
        "dest": "www.microsoft.com:443",
        "show": false,
        "xver": 0,
        "maxTimeDiff": 0,
        "shortIds": ["<short_id>"],
        "privateKey": "<private_key>",
        "serverNames": ["www.microsoft.com"]
      }
    }
  }]
}
```

## Client URL Format
```
vless://<uuid>@<server_ip>:<port>
  ?type=tcp
  &flow=xtls-rprx-vision
  &sni=www.microsoft.com
  &fp=chrome
  &security=reality
  &shortid=<short_id>
  &pbk=<public_key>
```

## Key Generation
```bash
# Generate X25519 key pair
xray x25519
# Output:
# PrivateKey: <private_key>
# PublicKey: <public_key>

# Generate UUID (if not using server's UUID)
cat /proc/sys/kernel/random/uuid
```

## Public Key Derivation (from private key only)
```python
from cryptography.hazmat.primitives.asymmetric.x25519 import X25519PrivateKey
import base64

def priv_to_pub(priv_b64: str) -> str:
    pad = '=' * (-len(priv_b64) % 4)
    priv_bytes = base64.urlsafe_b64decode(priv_b64 + pad)
    pub_bytes = X25519PrivateKey.from_private_bytes(priv_bytes).public_key().public_bytes_raw()
    return base64.urlsafe_b64encode(pub_bytes).decode().rstrip('=')
```

## Critical Rule: `dest` Must Be External
`"dest": "www.microsoft.com:443"` — **必须是真实可达的外部网站:443**。
- 绝不能指向服务器自身域名/IP（如 `sdfbyqa.wwxx.uk:443` 解析到本机 IP）
- 握手成功后服务端会回连 `dest`，指向自己会导致 `connection refused` 进而切断客户端连接
- 现象：客户端显示"获取指纹证书失败"或延迟 -1，服务端日志出现 `REALITY: failed to dial dest: dial tcp <本机IP>:443: connect: connection refused`

## Parameter Alignment Checklist (Client ↔ Server)
| Parameter | Client URL Field | Server Config Path | Notes |
|-----------|-----------------|-------------------|-------|
| Public Key | `pbk` | `realitySettings.publicKey` / derived from `privateKey` | Client gets public key, server stores private key |
| SNI | `sni` | `realitySettings.serverNames[]` | Any match works |
| Short ID | `shortid` | `realitySettings.shortIds[]` | Any match; unique per server recommended |
| Fingerprint | `fp` | Implicit (default chrome) | Client should explicitly use `chrome` |
| Flow | `flow` | `clients[].flow` | Must be `xtls-rprx-vision` |
| Dest | (not in client) | `realitySettings.dest` | **Must be real external site:443** |

## Common SNI Targets
- `www.microsoft.com`
- `www.google.com`
- `www.apple.com`
- `www.github.com`

## Short ID
- Optional, can be empty `""` or 16-hex chars
- Must match between server and client
- Each server should have unique shortId
