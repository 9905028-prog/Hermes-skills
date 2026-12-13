# wttr.in Weather API

## Quick Reference

### JSON endpoint
```
https://wttr.in/{city}?format=j1
```

### Current condition fields
| Field | Description | Example |
|-------|-------------|---------|
| `temp_C` | Temperature (Celsius) | 28 |
| `FeelsLikeC` | Feels like (Celsius) | 32 |
| `weatherDesc[0].value` | Weather description | Smoky haze |
| `humidity` | Humidity (%) | 84 |
| `winddir16Point` | Wind direction (16-point) | E |
| `windspeedKmph` | Wind speed (km/h) | 8 |
| `uvIndex` | UV index | 0 |
| `pressure` | Pressure (hPa) | 1005 |
| `visibility` | Visibility (km) | 7 |

### Python usage
```python
import subprocess, json

result = subprocess.run(
    ["curl", "-s", "--connect-timeout", "10", "wttr.in/Wuhan?format=j1"],
    capture_output=True, text=True, timeout=15
)
data = json.loads(result.stdout)
cc = data["current_condition"][0]
temp = cc.get("temp_C", "?")
```

### Wind direction mapping
```python
dir_map = {
    "N": "北", "NNE": "北北东", "NE": "东北", "ENE": "东北东",
    "E": "东", "ESE": "东南东", "SE": "东南", "SSE": "南南东",
    "S": "南", "SSW": "南南西", "SW": "西南", "WSW": "西西南",
    "W": "西", "WNW": "西北西", "NW": "西北", "NNW": "北北西"
}
```

### Fallback
If wttr.in is unavailable, use a fallback message in the script output rather than letting the agent handle it (agent may skip weather entirely).