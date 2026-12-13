# REALITY 失败时的 Trojan 回退流程

## 触发条件
- 客户端连接报 `context deadline exceeded`
- REALITY 握手失败
- Oracle Cloud 安全组限制导致 8443 端口无法使用

## 现役状态（双 VPS 当前对外参数，出二维码/核客户端参数以此为准）

| 节点 | 主机 | 端口 | 协议 | TLS | SNI | 密码 | 客户端要求 |
|------|------|------|------|-----|-----|------|-----------|
| remote1（腾讯云） | 152.70.251.129 | 8080 | trojan | on，自签 CN=trojan 无 SAN（有效至 2036-09） | trojan | 85226ffb-f9e6-4253-b491-2b2b130ab4d0 | 必须跳过证书验证 |
| remote2（IBM） | 146.56.175.137 | 31535 | trojan | on，自签 CN=trojan 无 SAN（有效至 2036-09） | trojan | b9ebe1d7-6281-4d5f-bb59-6f443f67ed23 | 必须跳过证书验证 |

现役配置路径由 xray systemd ExecStart 决定（`/etc/xray/config_8080.json` / `/etc/xray/config_31535.json`，非 `/etc/xray/config.json`），root:600，读 `sudo -n cat`。

v2rayng 导入 URL 格式（自签证书必须带跳过验证参数，并加 `security=tls` 与 `sni=trojan`）：
```
trojan://<password>@<ip>:<port>?security=tls&sni=trojan&allowInsecure=1#<node>
```

> 参数变更（端口/密码/协议）后必须更新本表；下文"快速回退步骤"是 REALITY→裸 443 trojan 的降级流程，非现役状态。

## 核心原则
**Xray 完全兼容 Trojan 协议**，无需单独安装 Trojan。同一 Xray 二进制可切换协议。

## 快速回退步骤

### 1. 停止当前服务
```bash
ssh remote1 "sudo pkill -9 -f 'xray run' 2>/dev/null"
ssh remote2 "sudo pkill -9 -f 'xray run' 2>/dev/null"
```

### 2. 写入 Trojan 配置
```bash
# remote1 (Trojan 密码 = UUID)
cat > /etc/xray/config.json << 'EOF'
{
  "log": {"loglevel": "warning"},
  "inbounds": [{
    "port": 443,
    "listen": "0.0.0.0",
    "protocol": "trojan",
    "settings": {
      "clients": [{"password": "85226ffb-f9e6-4253-b491-2b2b130ab4d0", "level": 0}]
    },
    "streamSettings": {
      "network": "tcp",
      "security": "none"
    }
  }],
  "outbounds": [{"protocol": "freedom"}]
}
EOF

# remote2
cat > /etc/xray/config.json << 'EOF'
{
  "log": {"loglevel": "warning"},
  "inbounds": [{
    "port": 443,
    "listen": "0.0.0.0",
    "protocol": "trojan",
    "settings": {
      "clients": [{"password": "b9ebe1d7-6281-4d5f-bb59-6f443f67ed23", "level": 0}]
    },
    "streamSettings": {
      "network": "tcp",
      "security": "none"
    }
  }],
  "outbounds": [{"protocol": "freedom"}]
}
EOF
```

### 3. 启动服务
```bash
ssh remote1 "sudo chmod 644 /etc/xray/config.json && nohup sudo /usr/local/bin/xray/xray run -config /etc/xray/config.json > /tmp/xray.log 2>&1 &"
ssh remote2 "sudo chmod 644 /etc/xray/config.json && nohup sudo /usr/local/bin/xray/xray run -config /etc/xray/config.json > /tmp/xray.log 2>&1 &"
```

### 4. 验证端口
```bash
nc -zv 152.70.251.129 443
nc -zv 146.56.175.137 443
```

### 5. 生成客户端配置
```python
import qrcode

# remote1
url1 = "trojan://85226ffb-f9e6-4253-b491-2b2b130ab4d0@152.70.251.129:443?type=tcp#remote1"
qr1 = qrcode.make(url1)
qr1.save('/Users/zhangqing/workspace/trojan_remote1_443.png')

# remote2
url2 = "trojan://b9ebe1d7-6281-4d5f-bb59-6f443f67ed23@146.56.175.137:443?type=tcp#remote2"
qr2 = qrcode.make(url2)
qr2.save('/Users/zhangqing/workspace/trojan_remote2_443.png')
```

## 配置参数说明

| 参数 | 值 | 说明 |
|------|-----|------|
| 端口 | 443 | 腾讯云/IBM 安全组默认放行 |
| 协议 | trojan | Xray 内置 Trojan 支持 |
| 密码 | UUID | 与 REALITY 配置相同 |
| 传输 | tcp | 裸 TCP，无加密外层 |
| 安全 | none | 无 TLS（如需 TLS 可加 cert） |

## 网络环境检查

Oracle Cloud 安全组常见可用端口：
- **443/TCP** - 通常开放（HTTPS）
- **8443/TCP** - 有时开放（备用 HTTPS）
- **80/TCP** - 通常开放（HTTP）

用以下命令快速扫描：
```bash
for port in 80 443 8080 8443; do
  echo -n "Port $port: "
  nc -zv <IP> $port 2>&1 | grep -q succeeded && echo "✅" || echo "❌"
done
```

## 注意事项

1. **无需安装 Trojan**：Xray 内置 Trojan 协议支持，使用 `/usr/local/bin/xray/xray` 即可
2. **端口切换**：从 8443 回退到 443，利用安全组默认规则
3. **简单可靠**：Trojan 协议比 REALITY 更易调试，失败面更小
4. **Xray 版本**：确保 Xray 26.3.27+（已验证 Trojan 支持）
