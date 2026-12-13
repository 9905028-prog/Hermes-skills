---
name: local-service-management
description: 本地 Web 服务（看板/服务）通过内网穿透（cpolar等）发布公网访问。覆盖服务重启、隧道建立、公网 URL 获取。
triggers:
  - "cpolar"
  - "公网地址"
  - "看板地址"
  - "内网穿透"
  - "dashboard"
  - "重启服务"
version: "2.0.0"
created: 2026-07-21
updated: 2026-09-03
---

# Local Service Management

管理本地 Web 服务并通过内网穿透（cpolar/其他）发布到公网。

## 用户偏好

**用户明确要求**：重启隧道后会变更域名，每次需要新地址时，代理应主动运行服务+获取最新公网 URL 并发送给用户，不需要用户一步步引导。

---

## 服务模板（以任意 Node.js 服务为例）

### 通用启动流程

```bash
# 1. 检查服务是否在运行
curl -s -o /dev/null -w "%{http_code}" http://localhost:<port>
ps aux | grep -E "(node|python).*server" | grep -v grep

# 2. 如果未运行，启动服务
# 3. 启动内网穿透（cpolar 示例）
cpolar http <port> --region cn

# 4. 获取最新公网 URL
curl -sL http://127.0.0.1:4040/http/in | grep -oE 'https://[a-z0-9]+\.cpolar\.cn' | sort -u
```

### 获取最新公网 URL（cpolar 专用）

```bash
curl -sL http://127.0.0.1:4040/http/in | grep -oE 'https://[a-z0-9]+\.r6\.cpolar\.cn' | sort -u
```

输出形如：`https://4f24fc38.r6.cpolar.cn`

### 🔴 Pitfall

- **cpolar 重启一定分配新域名**：旧域名立即失效。永远从 `127.0.0.1:4040` 读取最新 URL，不要引用历史 URL。
- **cpolar 是前台进程**：后台化运行后如果 shell 退出，cpolar 也会退出。
- **cpolar 隧道建立需要时间**：启动后等 5-10 秒再读取 URL，否则可能读到空值。
- **Hermes 无法直接读 cpolar 前台输出**：cpolar 启动时打印的 URL 在进程 stdout 里，必须通过 `127.0.0.1:4040` HTTP API 获取。
- **🌐 云安全组与服务器防火墙分离**: iptables 服务器防火墙规则仅对本机生效。即使 iptables 已添加 ACCEPT 规则，云服务商控制台的安全组/防火墙也可能拒绝外部流量。必须在云控制台分别添加入站规则，同时在服务器端确认服务监听。两者必须同时配置才能对外开放端口。

---

## 🔴 失败模式

| 失败场景 | 触发信号 | 应对策略 |
|----------|----------|----------|
| cpolar 进程已退出 | `ps aux | grep cpolar` 无结果 | 重新启动 cpolar 隧道 |
| 端口被占用 | netstat 显示端口已有进程 | 先确认是否已有服务在跑，不要重复启动 |
| 后端未就绪就启动隧道 | 隧道报 connection refused | 等 2-3 秒再启动隧道 |
| 读取 URL 为空 | curl 返回无匹配 | 等 5 秒后重试 |
| 旧 URL 失效 | 访问旧域名超时/SSL失败 | 从 `127.0.0.1:4040` 重新获取最新 URL |

## 🚫 反例

- **不要引用历史隧道域名**：每次必须读取最新 URL
- **不要只重启隧道不检查后端**：后端不运行，隧道无法连接

---

## 版本历史

| 版本 | 日期 | 变更 |
|------|------|------|
| 2.0.0 | 2026-09-03 | 移除萌贝熊销售看板（项目已迁移至 Windows，macOS 无此服务）；改为通用服务模板 |
| 1.1.0 | 2026-07-23 | 添加后端技术细节 reference（sales-dashboard-backend.md），记录 ETL 调试过程中的 5 个关键问题修复 |
| 1.0.0 | 2026-07-21 | 初始创建，基于萌贝熊销售看板 cpolar 管理 session |

## 验证清单

- [ ] 前置依赖（命令/包/权限）已确认可用
- [ ] 核心步骤按顺序执行无报错
- [ ] 输出非空且格式符合预期
- [ ] 失败路径已触发并正确处理
