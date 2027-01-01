import asyncio
import json
import urllib.request
import edge_tts

LAT, LON = 25.011, 121.464  # 板橋區座標，可依需求改
LOC_NAME = "新北市板橋區"
VOICE = "zh-TW-HsiaoYuNeural"

WEATHER_CODES = {
    0: "晴朗", 1: "大致晴朗", 2: "局部多雲", 3: "陰天",
    45: "有霧", 51: "毛毛雨", 53: "小雨", 61: "小雨",
    63: "中雨", 65: "大雨", 80: "短暫陣雨", 81: "陣雨", 95: "雷陣雨"
}

def build_speech_text():
    url = (
        f"https://api.open-meteo.com/v1/forecast?latitude={LAT}&longitude={LON}"
        "&current=temperature_2m,apparent_temperature,weather_code"
        "&daily=temperature_2m_max,temperature_2m_min,precipitation_probability_max"
        "&timezone=Asia%2FTaipei&forecast_days=1"
    )
    with urllib.request.urlopen(url, timeout=15) as resp:
        data = json.loads(resp.read().decode("utf-8"))

    cur = data["current"]
    daily = data["daily"]
    temp = round(cur["temperature_2m"])
    feels = round(cur["apparent_temperature"])
    desc = WEATHER_CODES.get(cur["weather_code"], "多雲")
    t_min = round(daily["temperature_2m_min"][0])
    t_max = round(daily["temperature_2m_max"][0])
    rain = daily["precipitation_probability_max"][0] or 0

    if feels < 16:
        outfit = "穿厚外套加長袖，早晚有點冷。"
    elif feels < 20:
        outfit = "帶件薄外套或針織衫就夠了。"
    elif feels < 24:
        outfit = "短袖或薄長袖，傍晚再加薄衫。"
    else:
        outfit = "透氣短袖就好，記得多喝水。"

    if rain >= 60:
        rain_line = f"降雨機率 {rain}% ，出門記得帶傘。"
    elif rain >= 30:
        rain_line = f"降雨機率 {rain}% ，包包放把折傘。"
    else:
        rain_line = f"降雨機率 {rain}% ，不太會下雨。"

    return (
        f"您好，{LOC_NAME}現在{desc}，{temp} 度，體感 {feels} 度，"
        f"高低溫 {t_min} 到 {t_max} 度。{rain_line}{outfit}"
    )

async def main():
    text = build_speech_text()
    comm = edge_tts.Communicate(text, VOICE, rate="+4%", pitch="+2Hz")
    await comm.save("morning.mp3")

if __name__ == "__main__":
    asyncio.run(main())
