"""
天气与位置服务
- 浏览器定位 → 坐标
- 反向地理编码 → 城市名（Nominatim，免费）
- 实时天气 → Open-Meteo，免费无 key
"""
import requests

# WMO 天气代码 → 中文描述
WEATHER_CODES = {
    0: "晴天", 1: "大部晴朗", 2: "多云", 3: "阴天",
    45: "雾", 48: "雾凇",
    51: "小毛毛雨", 53: "毛毛雨", 55: "大毛毛雨",
    56: "冻毛毛雨", 57: "冻毛毛雨",
    61: "小雨", 63: "中雨", 65: "大雨",
    66: "冻雨", 67: "冻雨",
    71: "小雪", 73: "中雪", 75: "大雪",
    77: "雪粒",
    80: "阵雨", 81: "中阵雨", 82: "大阵雨",
    85: "小阵雪", 86: "大阵雪",
    95: "雷暴", 96: "雷暴+冰雹", 99: "强雷暴+冰雹",
}


def get_city(lat: float, lon: float) -> str:
    """坐标 → 城市名（免费 Nominatim API）"""
    try:
        url = "https://nominatim.openstreetmap.org/reverse"
        params = {"lat": lat, "lon": lon, "format": "json",
                  "accept-language": "zh", "zoom": 10}
        resp = requests.get(url, params=params,
                            headers={"User-Agent": "fashion-consultant/1.0"},
                            timeout=5)
        addr = resp.json().get("address", {})
        return (addr.get("city") or addr.get("town")
                or addr.get("village") or addr.get("county") or "未知")
    except Exception:
        return "未知"


def get_weather(lat: float, lon: float) -> dict:
    """坐标 → 实时天气（免费 Open-Meteo API）"""
    try:
        url = "https://api.open-meteo.com/v1/forecast"
        params = {
            "latitude": lat,
            "longitude": lon,
            "current": "temperature_2m,apparent_temperature,relative_humidity_2m,weather_code,wind_speed_10m",
        }
        resp = requests.get(url, params=params, timeout=5)
        cur = resp.json()["current"]
        return {
            "weather": WEATHER_CODES.get(cur["weather_code"], "未知"),
            "temp": cur["temperature_2m"],
            "feels_like": cur["apparent_temperature"],
            "humidity": cur["relative_humidity_2m"],
            "wind": cur["wind_speed_10m"],
        }
    except Exception:
        return None


def get_weather_info(lat: float, lon: float) -> str:
    """整合城市+天气为一行文本"""
    city = get_city(lat, lon)
    w = get_weather(lat, lon)
    if not w:
        return ""
    return (f"{city} {w['temp']}°C（体感{w['feels_like']}°C）"
            f"{w['weather']} 湿度{w['humidity']}% 风速{w['wind']}m/s")
