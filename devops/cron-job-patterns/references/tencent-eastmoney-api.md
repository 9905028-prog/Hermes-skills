# Tencent / Eastmoney stock API quirks

Discovered while building `cron_stock_review.py` (2026-08-02). Class-level note: when a cron script reaches a public financial API that returns empty arrays despite a healthy HTTP response, suspect encoding or field-offset drift before suspecting the network.

## Tencent `qt.gtimg.cn` — index quotes

Endpoint pattern: `https://qt.gtimg.cn/q=sh000001,sz399001,sz399006`

- **Encoding**: raw bytes are **GBK**. Must decode with `raw.decode("gbk", "replace")`. Generic utf-8 or subprocess `text=True` raises `UnicodeDecodeError` at byte 0xc9 and silently yields empty result.
- **Payload shape**: JS variable assignments joined by `;`, e.g. `v_sh000001="1~上证指数~000001~3832.26~3804.69~...";`.
- **Block slicing**: for each `v_<code>="`, slice up to the `";`, then **strip leading/trailing `"`** before splitting on `~`. Off-by-one on the delimiter location leaves a stray `"` as the first field.

### Live 2026-07-31 field map (verified by `enumerate(data.split("~"))`)

| Index | Meaning | Example (上证指数) |
|------|---------|-----|
| 1 | name | 上证指数 |
| 2 | code | 000001 |
| 3 | close | 3832.26 |
| 4 | prev_close | 3804.69 |
| 5 | open | 3833.54 |
| 6 | volume | 597529427 |
| 30 | timestamp (YYYYMMDDHHMMSS) | 20260731161420 |
| 31 | change (points) | 27.57 |
| 32 | change_pct (%) | 0.72 |
| 33 | high | 3847.09 |
| 34 | low | 3822.37 |
| 36 | amount (万元, /1e8 -> 亿元) | ~118768154 |

**Community docs cite indices 27/28/29/30/76 for these fields — that is stale for the 2026 payload.** Always re-derive the map from the live response, never reuse published offsets.

- **Empty fields**: some positions are blank `''` (e.g. several of the 0–30 range). Guard with `float(s) if s else None` and recompute pct from `close/prev_close` as fallback.
- **Volume unit**: raw shares (整数). Amount unit: 万元 → divide by 1e8 for 亿元.

## Tencent `qt.gtimg.cn` — US stock indices (2026-08-03 verified)

US indices use a different code prefix than A-share indices.

| Code | Index | Field offset |
|------|-------|-------------|
| `usDJI` | 道琼斯工业 | Same as A-share (~) |
| `usIXIC` | 纳斯达克 | Same as A-share (~) |
| `usINX` | 标普500 | Same as A-share (~) |

**Name encoding**: The Chinese name field (index 1) is GBK-encoded and may render as garbled characters when decoded. **Use hardcoded names** instead of parsing the name field from the response:

```python
# BAD: name from response (may be garbled)
n, p, cp = parse_tencent(raw)  # n = "˹" instead of "道琼斯"

# GOOD: hardcoded name
codes = [("usDJI", "道琼斯"), ("usIXIC", "纳斯达克"), ("usINX", "标普500")]
for code, name in codes:
    _, p, cp = get_tencent(code)
    results.append((name, p, cp))  # use hardcoded name
```

## Sina `hq.sinajs.cn` — Futures (2026-08-03 verified)

Endpoint: `https://hq.sinajs.cn/list=AU0,AG0,RB0,...`

**Key differences from Tencent**:
- **Codes are UPPERCASE**: `AU0` (not `au0`), `AG0` (not `ag0`)
- **Requires `Referer: https://finance.sina.com.cn`** header
- **Response format**: `var hq_str_AU0="昨收,今开,当前价,最高,最低,...";` (comma-separated, not tilde)
- **Encoding**: GBK

### Verified codes (2026-08-03)

| Code | Contract | Field 2 (昨收) | Field 3 (今开) | Field 4 (当前价) |
|------|----------|---------------|---------------|-----------------|
| `AU0` | 沪金主力 | 574.86 | 585.84 | 574.40 |
| `AG0` | 沪银主力 | 8100.00 | 8283.00 | 8100.00 |
| `RB0` | 螺纹钢主力 | 3538.00 | 3556.00 | 3484.00 |
| `HC0` | 热卷主力 | 3720.00 | 3740.00 | 3666.00 |
| `I0` | 铁矿石主力 | 821.50 | 830.00 | 805.00 |
| `J0` | 焦炭主力 | 2288.00 | 2296.00 | 2230.00 |
| `JM0` | 焦煤主力 | 1569.00 | 1595.00 | 1551.50 |
| `SC0` | 原油主力 | 606.50 | 611.70 | 605.00 |
| `M0` | 豆粕主力 | 3088.00 | 3186.00 | 3083.00 |
| `Y0` | 豆油主力 | 7590.00 | 7682.00 | 7584.00 |

**Note**: Data may be stale (the `0` suffix means "main contract" but the system may map to a specific month/year contract). The `0`-suffixed codes are less reliable than current-month codes.

### Futures parsing

```python
def parse_sina_futures(raw):
    """Parse Sina futures response: var hq_str_CODE="昨收,今开,当前价,...";"""
    import re
    m = re.search(r'var hq_str_\w+="([^"]*)"', raw)
    if not m or not m.group(1):
        return None, 0, 0
    parts = m.group(1).split(',')
    if len(parts) < 5:
        return None, 0, 0
    try:
        prev_close = float(parts[2])  # 昨收
        current = float(parts[4])     # 当前价
        change_pct = round((current - prev_close) / prev_close * 100, 2) if prev_close > 0 else 0
        return parts[0], current, change_pct  # name, price, change%
    except (ValueError, IndexError):
        return None, 0, 0
```

## Eastmoney `push2.eastmoney.com/api/qt/clist/get`

- Returns JSON with `{"data":{"diff":{<idx>:{f2..f14}}}}`.
- `f14` = name, `f12` = code, `f3` = change_pct, `f2` = change, `f4` = turnover.
- `fs=` selectors: `b:MK0021` = industry, `b:MK0022` = concept, `b:MK0076` = ETF.
- **Observed**: in the 2026-08-02 test environment this endpoint returned `RemoteDisconnected` ("Remote end closed connection without response") for 4 consecutive probes, while Tencent worked fine. Behavior is network/environment-dependent — do **not** hard-encode "Eastmoney doesn't work"; the mitigation is per-source try/except returning `{"error":..., "kind":...}` so the agent can fall back to web_search.

## Anti-patterns to encode

1. Don't decode with generic utf-8 for Tencent — it is GBK.
2. Don't reuse community-documented field offsets; derive live.
3. Don't `float('')` without guarding empties.
4. Don't let one financial source crash the whole script — return empty + hint per source.
5. Don't use the parsed name field from Tencent US index responses — it's GBK-garbled. Use hardcoded names.
6. Don't use lowercase codes for Sina futures — they must be UPPERCASE (`AU0` not `au0`).
7. Don't forget the `Referer: https://finance.sina.com.cn` header when calling Sina futures API.