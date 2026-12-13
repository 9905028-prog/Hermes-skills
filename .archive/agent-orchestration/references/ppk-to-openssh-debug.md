# PPK → OpenSSH 密钥转换与 SSH 连接故障诊断

> 来源：2026-07-17 会话 — 两台远程 Oracle Cloud 主机（opc@152.70.251.129、opc@146.56.175.137）PPK 密钥转换与连接

---

## 一、PPK v2 私有 blob 结构反向工程

PPK v2 格式在标准文档中描述不够清晰，实际结构经字节级解析确认如下：

### 公钥 blob
```
type(str)  e(mpint)  n(mpint)
```

### 私钥 blob
```
d(mpint)  p(mpint)  q(mpint)  qInv(mpint = q^-1 mod p)
```

**不是**常见的 11 字段格式（d, p, q, dP-1, dQ-1, qInv, n_check, e_check）。PuTTY 保存时只保留了 4 个字段，dP-1、dQ-1 需自行推导。

### 验证步骤（全部通过才算正确）
```python
# 关键校验
assert p * q == n              # p*q 必须等于 n
assert (d * e) % phi == 1      # d*e mod phi == 1，phi = (p-1)*(q-1)
assert qInv == pow(q, -1, p)   # qInv = q 的模 p 逆元
```

### 缺失 CRT 参数推导
```python
dP1 = (d - 1) % (p - 1)       # dP-1 = (d-1) mod (p-1)
dQ1 = (d - 1) % (q - 1)       # dQ-1 = (d-1) mod (q-1)
```

---

## 二、OpenSSH auth-private-v1 新格式构造

手动构造 OpenSSH 新格式私有密钥时，`ssh-keygen -l` 或 `ssh` 拒绝读取常见原因：

### 🔴 CRLF 换行符问题（最容易被忽视）

通过文件上传/微信等平台接收的 PEM 文件，常常带有 Windows CRLF 换行符。OpenSSH 的 PEM decoder 对格式敏感：

```bash
# 诊断
python -c "
raw = open('keyfile','rb').read()
print('CRLF:', b'\r\n' in raw)
"

# 修复：转 LF
python -c "
raw = open('keyfile','rb').read()
open('keyfile','wb').write(raw.replace(b'\r\n', b'\n'))
"

# 验证
ssh-keygen -l -f keyfile   # 应输出 fingerprint
```

**现象**：`ssh-keygen: xxx is not a key file.`，但 `file` 命令识别为 `OpenSSH private key`。

### mpint 编码细节

mpint 是 big-endian 字节串，如果最高位为 1，必须前置 `0x00`：
```python
def mpint_from_int(val):
    b = val.to_bytes((val.bit_length()+7)//8, 'big')
    if b[0] & 0x80:
        b = b'\x00' + b
    return b
```

---

## 三、SSH "Permission denied" 诊断流程

`Permission denied (publickey)` 时，按以下顺序排查：

```bash
# 1. 确认私钥可读
ssh-keygen -l -f ~/.ssh/id_remote1

# 2. 提取公钥
ssh-keygen -y -f ~/.ssh/id_remote1

# 3. 确认服务器端 authorized_keys 包含该公钥
#    需要在服务器上执行（用已有权限）：
#    cat ~/.ssh/authorized_keys | grep -c <公钥指纹前段>

# 4. 确认权限
#    服务器上：ls -la ~/.ssh/ ~/.ssh/authorized_keys
#    期望：.ssh = 700, authorized_keys = 600
```

### 常见被禁认证方式

如果服务器只允许公钥认证，密码登录被禁用：
```
Authentications that can continue: publickey,gssapi-keyex,gssapi-with-mic
```

此时必须通过以下任一方式注入公钥：
- 云平台控制台（Oracle Cloud → 实例详情 → SSH Keys）
- 已有 Shell 访问（Xshell、已有密钥、串口/VNC）
- `ssh-copy-id`（仅当密码登录仍开启时有效）

---

## 四、Xshell .pri 文件

Xshell 私钥备份格式（`.pri`）是专有格式，不能直接用于 OpenSSH。

转换方案：
1. 在 Xshell 中重新导出为 OpenSSH 格式
2. 或通过 PPK → OpenSSH 手动转换（见上文 PPK 解析方法）

---

## 五、会话中使用的转换脚本

会话中最终使用的有效方案：从 Xshell 导出的 OpenSSH 格式私钥（`id_rsa`），经 CRLF→LF 修复后，OpenSSH 正确读取并成功连接。

转换路径总结：
```
PPK (PuTTY)
  → 手动字节解析 (Python struct)
  → 推导缺失 CRT 参数
  → 构造 OpenSSH new-format (auth-private-v1)
  → CRLF 修复 → ssh-keygen 验证 ✓
  → SSH key auth ✓
```
