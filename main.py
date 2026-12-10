
import os
import requests
from datetime import datetime
from zoneinfo import ZoneInfo

# ==========================
# Telegram 設定
# ==========================

BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
CHAT_ID = os.getenv("TELEGRAM_CHAT_ID")

# ==========================
# 天氣設定：新北市板橋區
# ==========================

LATITUDE = 25.011
LONGITUDE = 121.461
RAIN_THRESHOLD = 60


def send_telegram(message):
    """傳送 Telegram 訊息"""

    if not BOT_TOKEN or not CHAT_ID:
        raise ValueError("找不到 Telegram Bot Token 或 Chat ID")

    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"

    response = requests.post(
        url,
        data={
            "chat_id": CHAT_ID,
            "text": message
        },
        timeout=20
    )

    response.raise_for_status()
    result = response.json()

    if not result.get("ok"):
        raise RuntimeError(f"Telegram 傳送失敗：{result}")


def check_weather():
    """查詢板橋每日最高降雨機率"""

    url = "https://api.open-meteo.com/v1/forecast"

    params = {
        "latitude": LATITUDE,
        "longitude": LONGITUDE,
        "daily": "precipitation_probability_max",
        "timezone": "Asia/Taipei",
        "forecast_days": 1
    }

    response = requests.get(
        url,
        params=params,
        timeout=20
    )
    response.raise_for_status()

    data = response.json()

    rain = data["daily"]["precipitation_probability_max"][0]
    date = data["daily"]["time"][0]

    print(f"板橋日期：{date}")
    print(f"最高降雨機率：{rain}%")

    if rain is not None and rain > RAIN_THRESHOLD:
        message = (
            "☔ 每日降雨提醒\n\n"
            f"日期：{date}\n"
            "地點：新北市板橋區\n"
            f"最高降雨機率：{rain}%\n\n"
            "提醒：降雨機率超過60%，出門記得帶雨傘！"
        )

        send_telegram(message)
        print("降雨提醒已傳送")


def check_school_closure():
    """
    停班停課官方資料查詢功能。
    待確認官方資料格式後接入，避免錯誤公告。
    """

    print("開始檢查全台灣停班停課公告")

    url = "https://www.dgpa.gov.tw/typh/daily/nds.html"

    response = requests.get(
        url,
        timeout=20,
        headers={
            "User-Agent": "Mozilla/5.0"
        }
    )

    response.raise_for_status()

    print("已成功連線停班停課官方查詢網站")
    print("下一階段將解析公告及比對新公告")


def main():
    print("每日天氣與停班停課通知系統")
    print("執行時間：", datetime.now(
        ZoneInfo("Asia/Taipei")
    ))

    check_weather()
    check_school_closure()

    print("本次執行完成")


if __name__ == "__main__":
    main()
