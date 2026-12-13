用法：`python3 vless-probe.py <host> <port> <sni> <path>`
- 依次做：TLS（SNI）→ WS 升级 → VLESS 首帧（version=0x00）。
- 退出码 0 = 节点数据层活；2 = WS 升级失败；3 = 数据层被拒（CF 边缘活、后端死）；4 = 超时。

```python
#!/usr/bin/env python3
import socket, ssl, base64, os, sys

def probe(host, port, sni, path, timeout=15):
    raw = socket.create_connection((host, port), timeout=timeout)
    ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
    ctx.check_hostname = False
    ctx.verify_mode = ssl.CERT_NONE
    tls = ctx.wrap_socket(raw, server_hostname=sni)
    key = base64.b64encode(os.urandom(16)).decode()
    tls.sendall((f"GET {path} HTTP/1.1\r\nHost: {sni}\r\nUpgrade: websocket\r\n"
                 f"Connection: Upgrade\r\nSec-WebSocket-Key: {key}\r\n"
                 f"Sec-WebSocket-Version: 13\r\n\r\n").encode())
    buf = b''
    while b'\r\n\r\n' not in buf:
        d = tls.recv(4096)
        if not d:
            break
        buf += d
    if b'101' not in buf.split(b'\r\n')[0]:
        tls.close()
        print(f"WS 升级失败: {buf.splitlines()[0].decode()!r}")
        return 2
    rest = buf.split(b'\r\n\r\n', 1)[1]
    # VLESS 首帧: version=0 cmd=0x01(tcp) rsv=0x04 ip4 1.1.1.1 port 80
    payload = bytes([0x00, 0x01, 0x04, 0x01, 0x01, 0x01, 0x01, 0x00, 0x50])
    mkey = os.urandom(4)
    masked = bytes(b ^ mkey[i % 4] for i, b in enumerate(payload))
    tls.sendall(b'\x81' + bytes([len(payload) | 0x80]) + mkey + masked)
    tls.settimeout(8)
    try:
        resp = rest + tls.recv(16)
        tls.close()
        if resp[0] == 0:
            print("节点活: VLESS 握手成功 (version=0)")
            return 0
        print(f"数据层被拒: {resp[:32]!r}（CF 边缘活、后端死）")
        return 3
    except (TimeoutError, OSError):
        tls.close()
        print("首帧后 8s 无应答（超时）")
        return 4

if __name__ == "__main__":
    if len(sys.argv) != 5:
        sys.exit("usage: vless-probe.py <host> <port> <sni> <path>")
    sys.exit(probe(sys.argv[1], int(sys.argv[2]), sys.argv[3], sys.argv[4]))
```
