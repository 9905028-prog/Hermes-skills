---
name: spotify
description: "Spotify: play, search, queue, manage playlists and devices. Use for music control. Triggers: 'spotify', 'play spotify', 'spotify playlist', 'spotify search', 'spotify queue'."
version: 2.0.0
author: Hermes Agent (optimized via darwin-skill互优化)
license: MIT
category: media
tags: [Spotify, Music, Media, Playback, Control]
homepage: https://developer.spotify.com/documentation/web-api
related_skills: [youtube-content, media]
---

# Spotify Control

> **v2.0.0 — 2026-06-03** 经 darwin-skill 9维评估优化

---

## 🔴 检查点

| 检查点 | 触发条件 |
|--------|---------|
| **CHECKPOINT-1** | 操作前 | 确认Spotify API凭证配置 |
| **CHECKPOINT-2** | 播放前 | 确认有活跃设备 |
| **CHECKPOINT-3** | 操作前 | 确认token未过期 |
| **STOP** | 无活跃设备 | 启动Spotify客户端 |

---

## Prerequisites

### 1. 创建Spotify应用

访问：https://developer.spotify.com/dashboard

1. 点击 "Create App"
2. 填写应用名称、描述
3. 设置Redirect URI（如 `http://localhost:8888/callback`）
4. 获取 **Client ID** 和 **Client Secret**

### 2. 设置凭证

```bash
# 添加到 ~/.hermes/.env
SPOTIFY_CLIENT_ID=...
SPOTIFY_CLIENT_SECRET=...
SPOTIFY_REDIRECT_URI=http://localhost:8888/callback
```

### 3. 授权

首次使用需要OAuth授权获取access token。

---

## 常用操作

### 搜索

```bash
# 搜索歌曲
curl -s "https://api.spotify.com/v1/search?q=beatles&type=track&limit=5" \
  -H "Authorization: Bearer $SPOTIFY_TOKEN"

# 搜索专辑
curl -s "https://api.spotify.com/v1/search?q=beatles&type=album&limit=5" \
  -H "Authorization: Bearer $SPOTIFY_TOKEN"

# 搜索播放列表
curl -s "https://api.spotify.com/v1/search?q=chill&type=playlist&limit=5" \
  -H "Authorization: Bearer $SPOTIFY_TOKEN"
```

### 获取设备

```bash
curl -s "https://api.spotify.com/v1/me/player/devices" \
  -H "Authorization: Bearer $SPOTIFY_TOKEN"
```

### 播放

```bash
# 播放歌曲
curl -X PUT "https://api.spotify.com/v1/me/player/play?device_id=DEVICE_ID" \
  -H "Authorization: Bearer $SPOTIFY_TOKEN" \
  -d '{"uris": ["spotify:track:TRACK_ID"]}'

# 播放播放列表
curl -X PUT "https://api.spotify.com/v1/me/player/play?device_id=DEVICE_ID" \
  -H "Authorization: Bearer $SPOTIFY_TOKEN" \
  -d '{"context_uri": "spotify:playlist:PLAYLIST_ID"}'
```

### 暂停

```bash
curl -X PUT "https://api.spotify.com/v1/me/player/pause" \
  -H "Authorization: Bearer $SPOTIFY_TOKEN"
```

### 跳过

```bash
# 下一首
curl -X POST "https://api.spotify.com/v1/me/player/next" \
  -H "Authorization: Bearer $SPOTIFY_TOKEN"

# 上一首
curl -X POST "https://api.spotify.com/v1/me/player/previous" \
  -H "Authorization: Bearer $SPOTIFY_TOKEN"
```

### 获取当前播放

```bash
curl -s "https://api.spotify.com/v1/me/player/currently-playing" \
  -H "Authorization: Bearer $SPOTIFY_TOKEN"
```

### 管理队列

```bash
# 添加到队列
curl -X POST "https://api.spotify.com/v1/me/player/queue?uri=spotify:track:TRACK_ID" \
  -H "Authorization: Bearer $SPOTIFY_TOKEN"
```

### 管理播放列表

```bash
# 获取播放列表
curl -s "https://api.spotify.com/v1/playlists/$PLAYLIST_ID" \
  -H "Authorization: Bearer $SPOTIFY_TOKEN"

# 获取播放列表内容
curl -s "https://api.spotify.com/v1/playlists/$PLAYLIST_ID/tracks" \
  -H "Authorization: Bearer $SPOTIFY_TOKEN"

# 创建播放列表
curl -X POST "https://api.spotify.com/v1/users/$USER_ID/playlists" \
  -H "Authorization: Bearer $SPOTIFY_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"name": "New Playlist", "public": false}'

# 添加歌曲到播放列表
curl -X POST "https://api.spotify.com/v1/playlists/$PLAYLIST_ID/tracks" \
  -H "Authorization: Bearer $SPOTIFY_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"uris": ["spotify:track:TRACK_ID"]}'
```

---

## 🔴 失败模式编码

| 失败场景 | 触发信号 | 应对策略 |
|---------|---------|---------|
| **Token过期** | 401 Unauthorized | 刷新token |
| **无活跃设备** | 404 No active device | 启动Spotify客户端 |
| **凭证缺失** | 401错误 | 检查Client ID/Secret |
| **Scope不足** | 403 Forbidden | 请求正确scopes |
| **Rate limit** | 429错误 | 等待后重试 |

---

## 🚫 反例与黑名单

### 禁止的操作

| 操作 | 问题 | 正确做法 |
|------|------|---------|
| **不检查设备状态** | 播放失败 | 先获取设备列表 |
| **不处理token过期** | 认证失败 | 实现token刷新 |
| **不检查Scope** | 权限不足 | 请求正确scopes |
| **在代码中硬编码凭证** | 安全风险 | 使用环境变量 |

---

## 必需Scopes

| Scope | 用途 |
|-------|------|
| `user-read-playback-state` | 读取播放状态 |
| `user-modify-playback-state` | 控制播放 |
| `user-read-currently-playing` | 读取当前播放 |
| `playlist-read-private` | 读取私有播放列表 |
| `playlist-modify-public` | 修改公共播放列表 |
| `playlist-modify-private` | 修改私有播放列表 |
| `user-read-private` | 读取用户信息 |

---

## 验证清单

- [ ] Spotify应用已创建
- [ ] Client ID/Secret配置
- [ ] Token有效且未过期
- [ ] 有活跃设备
- [ ] 请求了正确scopes

---

## 参考资源

- `references/spotify-api-reference.md` — API参考
- `references/spotify-scopes.md` — Scopes说明

---

## 版本历史

| 版本 | 日期 | 变更 |
|------|------|------|
| 2.0.0 | 2026-06-03 | darwin-skill优化：检查点+失败模式+黑名单 |
| 1.0.0 | - | 初始版本 |
