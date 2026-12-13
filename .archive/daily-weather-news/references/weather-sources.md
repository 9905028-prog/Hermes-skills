# Reliable Weather Sources for Chinese Cities

## Primary Sources
1. 中国天气网 (weather.com.cn) - Official national weather service
   - URL pattern: https://www.weather.com.cn/weather/<city_code>.shtml
   - City codes can be found via search or known list (e.g., Wuhan: 101200101)
   - Provides: temperature, precipitation, wind, AQI, hourly forecast

2. Ventusky (ventusky.com) - Visual weather map with detailed data
   - URL: https://www.ventusky.com/zh/<city>
   - Good for: temperature, precipitation probability, wind speed/direction, cloud cover
   - Data available in tables and meteograms

3. AQICN (aqicn.org) - Air quality and basic weather
   - Provides AQI, temperature, humidity, wind
   - Useful for cross-checking

## Secondary Sources
4. 百度天气 - Often shows in search results, aggregates multiple sources
5. 和风天气 (QWeather) - API available but web interface also works
6. 气象台 (nmc.cn) - National Meteorological Center

## Extraction Tips
- For 中国天气网: Look for the table with date rows; temperature is in format "最高/最低℃", wind force in "风力" column.
- For Ventusky: The hourly table shows temperature, precipitation (mm), probability (%), wind speed.
- For AQICN: The main widget shows AQI and temperature.

## Example City Codes (for 中国天气网)
- Wuhan: 101200101
- Beijing: 101010100
- Shanghai: 101020100
- Guangzhou: 101280101
- Chengdu: 101270101