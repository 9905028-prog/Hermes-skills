---
name: maps
description: "Geocode, POIs, routes, timezones via OpenStreetMap/OSRM. 触发词：maps, geocode, nearby, directions, distance, routing, location"
---

# Maps Skill

> **v1.3.0 · 2026-06-03** — 优化版本：添加🔴检查点、🔴失败模式、🚫黑名单、验证清单

Location intelligence using free, open data sources. 8 commands, 46 POI categories, zero dependencies (Python stdlib only), no API key required.

Data sources: OpenStreetMap/Nominatim, Overpass API, OSRM, TimeAPI.io.

---

## 🔴 检查点

| 检查点 | 触发条件 |
|--------|----------|
| **CHECKPOINT-1** | 搜索前 | 确认地点名称或坐标有效 |
| **CHECKPOINT-2** | 路线前 | 确认起点和终点都已解析 |
| **CHECKPOINT-3** | 附近搜索前 | 确认坐标和半径参数正确 |
| **STOP** | Nominatim限流 | 等待1秒后重试 |

---

## Prerequisites

Python 3.8+ (stdlib only — no pip installs needed).

Script path: `~/.hermes/skills/maps/scripts/maps_client.py`

---

## 命令

```bash
MAPS=~/.hermes/skills/maps/scripts/maps_client.py
```

### search — Geocode a place name

```bash
python3 $MAPS search "Eiffel Tower"
python3 $MAPS search "1600 Pennsylvania Ave, Washington DC"
```

Returns: lat, lon, display name, type, bounding box, importance score.

### reverse — Coordinates to address

```bash
python3 $MAPS reverse 48.8584 2.2945
```

Returns: full address breakdown (street, city, state, country, postcode).

### nearby — Find places by category

```bash
# By coordinates
python3 $MAPS nearby 48.8584 2.2945 restaurant --limit 10
python3 $MAPS nearby 40.7128 -74.0060 hospital --radius 2000

# By address — --near auto-geocodes
python3 $MAPS nearby --near "Times Square, New York" --category cafe
python3 $MAPS nearby --near "90210" --category pharmacy

# Multiple categories
python3 $MAPS nearby --near "downtown austin" --category restaurant --category bar --limit 10
```

**46 categories:** restaurant, cafe, bar, hospital, pharmacy, hotel, guest_house, camp_site, supermarket, atm, gas_station, parking, museum, park, school, university, bank, police, fire_station, library, airport, train_station, bus_stop, church, mosque, synagogue, dentist, doctor, cinema, theatre, gym, swimming_pool, post_office, convenience_store, bakery, bookshop, laundry, car_wash, car_rental, bicycle_rental, taxi, veterinary, zoo, playground, stadium, nightclub.

### distance — Travel distance and time

```bash
python3 $MAPS distance "Paris" --to "Lyon"
python3 $MAPS distance "New York" --to "Boston" --mode driving
python3 $MAPS distance "Big Ben" --to "Tower Bridge" --mode walking
```

Modes: driving (default), walking, cycling.

### directions — Turn-by-turn navigation

```bash
python3 $MAPS directions "Eiffel Tower" --to "Louvre Museum" --mode walking
python3 $MAPS directions "JFK Airport" --to "Times Square" --mode driving
```

### timezone — Timezone for coordinates

```bash
python3 $MAPS timezone 48.8584 2.2945
python3 $MAPS timezone 35.6762 139.6503
```

### area — Bounding box for a place

```bash
python3 $MAPS area "Manhattan, New York"
python3 $MAPS area "London"
```

### bbox — Search within a bounding box

```bash
python3 $MAPS bbox 40.75 -74.00 40.77 -73.98 restaurant --limit 20
```

---

## 工作流程示例

### "Find Italian restaurants near the Colosseum"

1. `nearby --near "Colosseum Rome" --category restaurant --radius 500`

### "What's near this location pin?"

1. Extract lat/lon from message
2. `nearby LAT LON cafe --radius 1500`

### "How do I walk from hotel to conference center?"

1. `directions "Hotel Name" --to "Conference Center" --mode walking`

### "What restaurants are in downtown Seattle?"

1. `area "Downtown Seattle"` → get bounding box
2. `bbox S W N E restaurant --limit 30`

---

## 🔴 失败模式编码

| 失败场景 | 触发信号 | 应对策略 |
|---------|----------|----------|
| **Nominatim限流** | HTTP 429 | 等待1秒后重试，减少请求频率 |
| **地点未找到** | 空结果 | 检查地点名称拼写，尝试更宽泛搜索 |
| **OSRM路由失败** | 无路线返回 | 检查起点终点是否可达，尝试其他mode |
| **Overpass超时** | 请求超时 | 减少查询范围或使用镜像 |
| **坐标无效** | 解析错误 | 验证坐标格式（lat lon） |

---

## 🚫 反例与黑名单

### 禁止的操作

| 操作 | 问题 | 正确做法 |
|------|------|---------|
| **不验证地点名称** | 空结果 | 先检查地点是否存在 |
| **频繁请求Nominatim** | 限流 | 遵守1 req/s限制 |
| **使用过期坐标** | 结果错误 | 重新geocode获取最新坐标 |
| **忽略OSRM覆盖范围** | 路线失败 | 确认区域在OSRM覆盖内（欧美最佳） |

### 禁止的请求模式

- ❌ 不等待直接连续请求Nominatim
- ❌ 使用模糊不清的地点名称
- ❌ 不检查返回结果就采信

---

## 验证清单

- [ ] 地点名称或坐标有效
- [ ] Nominatim请求间隔≥1秒
- [ ] 返回结果包含所需信息
- [ ] 路线起点终点可达

---

## 注意事项

- **Nominatim ToS:** max 1 req/s (handled automatically)
- **OSRM覆盖:** 欧洲和北美最佳
- **Overpass API:** 高峰时段可能慢，自动切换镜像
- **zip code歧义:** 全球范围内可能模糊，建议添加国家/州

---

## 验证

```bash
python3 ~/.hermes/skills/maps/scripts/maps_client.py search "Statue of Liberty"
# 应返回 lat ~40.689, lon ~-74.044

python3 ~/.hermes/skills/maps/scripts/maps_client.py nearby --near "Times Square" --category restaurant --limit 3
# 应返回Times Square附近3家餐厅
```

---

## 版本历史

| 版本 | 日期 | 变更 |
|------|------|------|
| 1.3.0 | 2026-06-03 | 添加🔴检查点+失败模式+黑名单+验证清单 |
| 1.2.0 | - | 添加area/bbox命令 |
| 1.1.0 | - | 添加--near自动geocode |
| 1.0.0 | - | 初始版本 |