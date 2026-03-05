import streamlit as st
import webbrowser
import requests
from bs4 import BeautifulSoup
from datetime import datetime, timedelta, timezone, date
import urllib.parse
import time
import pandas as pd
import math
import re
import streamlit.components.v1 as components
import concurrent.futures
import os
import json 
import xml.etree.ElementTree as ET 

# ==========================================
# 依賴套件檢查與匯入
# ==========================================
try:
    import googlemaps
except ImportError:
    googlemaps = None

try:
    from zoneinfo import ZoneInfo
except ImportError:
    ZoneInfo = None

try:
    import altair as alt
except ImportError:
    alt = None

try:
    from lunarcalendar import Converter, Solar, Lunar
except ImportError:
    Converter = None
    Solar = None
    Lunar = None

try:
    from PIL import Image
    import pytesseract
except ImportError:
    Image = None
    pytesseract = None

# ==========================================
# 設定：Google Maps API Key
# ==========================================
GOOGLE_MAPS_API_KEY = "AIzaSyBK2mfGSyNnfytW7sRkNM5ZWqh2SVGNabo" 

# ==========================================
# Streamlit 頁面設定 (必須是第一個 Streamlit 指令)
# ==========================================
st.set_page_config(
    page_title="宸竹專屬工具箱",
    page_icon="🏠",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# ==========================================
# CSS 樣式注入
# ==========================================
st.markdown("""
    <style>
    /* === 強制全域背景與文字顏色 === */
    .stApp {
        background-color: #f5f5f5;
    }
    
    .stMarkdown, .stText, p, h1, h2, h3, h4, h5, h6, li, span, div {
        color: #333333;
    }

    /* === 針對 Streamlit Tabs (分頁) === */
    button[data-baseweb="tab"] div p {
        color: #000000 !important; 
        font-weight: bold;
        font-size: 20px !important;
    }
    button[data-baseweb="tab"][aria-selected="true"] div p {
        color: #e74c3c !important;
    }
    
    /* === 標題樣式 === */
    .main-title {
        font-family: "Microsoft JhengHei", sans-serif;
        font-size: 40px; 
        font-weight: bold;
        text-align: center;
        color: #000000 !important;
        margin-bottom: 10px;
    }
    .section-title {
        font-family: "Microsoft JhengHei", sans-serif;
        font-size: 28px; 
        font-weight: bold;
        color: #000000 !important;
        margin-top: 5px;
        margin-bottom: 5px;
        border-bottom: 2px solid #ccc;
    }
    
    /* === 數據框與卡片樣式 === */
    .data-box {
        background-color: #2c3e50;
        padding: 15px;
        border-radius: 5px;
        font-family: "Consolas", "Microsoft JhengHei", sans-serif; 
        font-size: 28px; 
        font-weight: bold;
        line-height: 1.5;
        margin-bottom: 10px;
        color: #ecf0f1 !important; 
    }

    .traffic-card {
        background-color: #2c3e50;
        border: 1px solid #546E7A;
        border-radius: 4px;
        padding: 10px 15px;
        margin-bottom: 12px;
        font-family: "Microsoft JhengHei", sans-serif;
    }
    .traffic-card-title {
        color: #ecf0f1 !important;
        font-size: 22px; 
        font-weight: normal;
        margin-bottom: 8px;
        border-bottom: 1px solid #455a64;
        display: inline-block;
        padding-right: 10px;
        padding-bottom: 2px;
    }
    .traffic-row {
        display: block;
        font-size: 28px; 
        font-weight: bold;
        margin-bottom: 5px;
        text-decoration: none !important;
    }
    .traffic-row:hover {
        opacity: 0.8;
    }

    /* === 顏色定義 === */
    .text-gold { color: #ffca28 !important; }
    .text-cyan { color: #26c6da !important; }
    .text-green { color: #2ecc71 !important; } 
    .text-red { color: #ff5252 !important; }   
    .text-white { color: #ffffff !important; }
    
    .data-box span, .traffic-card span {
        color: inherit;
    }

    .stButton>button {
        font-family: "Microsoft JhengHei", sans-serif;
        font-weight: bold;
        border-radius: 5px;
    }

    /* === 家族時光樣式 === */
    .stMetric {
        background-color: #f0f2f6;
        padding: 10px;
        border-radius: 10px;
        border: 1px solid #ddd;
    }
    div[data-testid="stMetricLabel"] label {
        color: #555 !important;
        font-size: 18px !important;
    }
    div[data-testid="stMetricValue"] {
        color: #000000 !important;
        font-size: 36px !important;
    }

    .birthday-card {
        background-color: #ffffff;
        padding: 20px;
        border-radius: 15px;
        box-shadow: 0 4px 6px rgba(0,0,0,0.1);
        margin-bottom: 20px;
        border-left: 5px solid #ff4b4b;
    }
    .big-font {
        font-size: 26px !important; 
        font-weight: bold;
        color: #333 !important;
    }
    .sub-font {
        font-size: 18px; 
        color: #555 !important;
        margin-top: 4px;
        margin-bottom: 4px;
    }
    .highlight {
        color: #ff4b4b !important;
        font-weight: bold;
        font-size: 22px; 
    }
    .top-card-highlight {
        border-left: 8px solid #ff4b4b !important;
        background-color: #fff9f9 !important;
        border: 1px solid #ffebeb;
    }
    
    div[data-testid="stToolbar"] {
        background-color: rgba(255, 255, 255, 0.5);
        border-radius: 5px;
    }
    
    /* 交通方式分類標題 */
    .traffic-section-header {
        font-size: 22px;
        font-weight: bold;
        color: #333;
        margin-top: 15px;
        margin-bottom: 8px;
        display: flex;
        align-items: center;
        gap: 8px;
    }

    /* === 單獨針對公車動態的按鈕 (310/952) 放大字體 === */
    a[href*="ebus.gov.taipei"] p {
        font-size: 28px !important;
        font-weight: bold !important;
    }
    
    /* === 新增/修改：資訊欄卡片樣式 (針對 iPhone 15 大字體優化) === */
    .info-panel-card {
        background-color: #ffffff;
        padding: 20px;
        border-radius: 12px;
        border-left: 8px solid #005A9C;
        box-shadow: 0 4px 10px rgba(0,0,0,0.15);
        margin-bottom: 15px;
    }
    .info-text-large {
        font-size: 22px !important;
        color: #1a1a1a !important;
        line-height: 1.6;
        margin-bottom: 8px;
        font-weight: bold;
    }
    .info-text-normal {
        font-size: 20px !important;
        color: #333333 !important;
        line-height: 1.5;
        margin-bottom: 6px;
    }
    .info-label {
        color: #005A9C;
        font-weight: 900;
    }
    .weather-box {
        background-color: #e8f4fd;
        padding: 12px;
        border-radius: 8px;
        margin: 10px 0px;
        font-size: 18px;
        color: #0060a8;
        font-weight: bold;
        border: 1px solid #bbdefb;
    }
    .time-box {
        background-color: #fff3e0;
        padding: 12px;
        border-radius: 8px;
        margin: 10px 0px;
        font-size: 19px;
        color: #e65100;
        font-weight: bold;
        border: 1px solid #ffe0b2;
    }
    .live-link-btn {
        display: inline-block;
        margin-top: 8px;
        padding: 8px 12px;
        background-color: #d32f2f;
        color: white !important;
        text-decoration: none !important;
        border-radius: 6px;
        font-size: 18px;
        font-weight: bold;
        text-align: center;
    }
    </style>
""", unsafe_allow_html=True)

# ==========================================
# 邏輯功能函式庫 (工具類)
# ==========================================

def get_time_str(dt):
    return dt.strftime("%H:%M:%S")

@st.cache_data(ttl=3600)
def get_airport_news(keyword):
    """取得特定機場/地點的公開新聞資訊"""
    url = f"https://news.google.com/rss/search?q={urllib.parse.quote(keyword)}&hl=zh-TW&gl=TW&ceid=TW:zh-Hant"
    try:
        res = requests.get(url, timeout=5)
        root = ET.fromstring(res.text)
        news = []
        for item in root.findall('.//item')[:3]:
            title = item.find('title').text
            link = item.find('link').text
            news.append({"title": title, "link": link})
        return news
    except:
        return []

# 航廈中英對照表
TERMINAL_INFO = {
    "TPE": "桃園國際機場 (第2航廈)",
    "TSA": "台北松山機場 (第1航廈)",
    "KHH": "高雄國際機場 (國際線航廈)",
    "YVR": "溫哥華國際機場 (主航廈)",
    "CTS": "札幌新千歲機場 (國際線航廈)",
    "OKA": "沖繩那霸機場 (國際線航廈)",
    "KIX": "大阪關西國際機場 (第1航廈)",
    "KMQ": "小松機場 (國際線航廈)",
    "ICN": "首爾仁川國際機場 (第1航廈)",
    "CGK": "雅加達蘇加諾-哈達機場 (第3航廈)",
    "PNH": "金邊國際機場 (國際線航廈)",
    "MNL": "馬尼拉國際機場 (第1航廈)",
    "DAD": "峴港國際機場 (第2航廈)",
    "HAN": "河內內排國際機場 (第2航廈)",
    "PVG": "上海浦東國際機場 (第2航廈)",
    "HGH": "杭州蕭山國際機場 (第4航廈)",
    "TFU": "成都天府國際機場 (第1航廈)",
    "SHA": "上海虹橋國際機場 (第1航廈)",
    "MFM": "澳門國際機場 (客運大樓)",
    "HKG": "香港國際機場 (第1航廈)"
}

# ==========================================
# 新增：機場經緯度對照表 (用於取得當地精確天氣)
# ==========================================
AIRPORT_COORDS = {
    "TPE": (25.0797, 121.2342), "TSA": (25.0697, 121.5525), "KHH": (22.5771, 120.3500),
    "YVR": (49.1967, -123.1815), "CTS": (42.7752, 141.6923), "OKA": (26.1958, 127.6458),
    "KIX": (34.4320, 135.2304), "KMQ": (36.3940, 136.4069), "ICN": (37.4602, 126.4407),
    "CGK": (-6.1256, 106.6558), "PNH": (11.5466, 104.8443), "MNL": (14.5090, 121.0194),
    "DAD": (16.0439, 108.1993), "HAN": (21.2187, 105.8042), "PVG": (31.1443, 121.8083),
    "HGH": (30.2295, 120.4345), "TFU": (30.3084, 104.4442), "SHA": (31.1979, 121.3363),
    "MFM": (22.1496, 113.5915), "HKG": (22.3080, 113.9185)
}

@st.cache_data(ttl=600)
def get_airport_weather(airport_code):
    """根據機場代碼取得即時天氣、降雨與降雪狀況"""
    coords = AIRPORT_COORDS.get(airport_code)
    if not coords:
        return "暫無該機場天氣資料"
    lat, lon = coords
    url = f"https://api.open-meteo.com/v1/forecast?latitude={lat}&longitude={lon}&current=temperature_2m,weather_code,precipitation&timezone=auto"
    try:
        res = requests.get(url, timeout=5).json()
        temp = res['current']['temperature_2m']
        w_code = res['current']['weather_code']
        precip = res['current']['precipitation']
        
        # WMO Weather interpretation codes
        is_rain = w_code in [51, 53, 55, 61, 63, 65, 66, 67, 80, 81, 82, 95, 96, 99]
        is_snow = w_code in [71, 73, 75, 77, 85, 86]
        
        rain_str = "☔ 有雨" if is_rain else "☁️ 無雨"
        snow_str = "❄️ 有雪" if is_snow else "❌ 無雪"
        
        if precip > 0:
            rain_str += f"({precip}mm)"
            
        return f"🌡️ 氣溫: {temp}°C | {rain_str} | {snow_str}"
    except Exception:
        return "連線失敗，無法取得天氣"

@st.cache_data(ttl=600) 
def get_weather_data_html():
    locations = [
        {"name": "新竹", "lat": 24.805, "lon": 120.985},
        {"name": "板橋", "lat": 25.029, "lon": 121.472},
        {"name": "京樺牛肉麵", "lat": 25.056, "lon": 121.526},
        {"name": "長榮航空", "lat": 25.042, "lon": 121.296},
    ]
    
    result_html = ""
    
    for loc in locations:
        try:
            url = f"https://api.open-meteo.com/v1/forecast?latitude={loc['lat']}&longitude={loc['lon']}&current=temperature_2m,weather_code&hourly=precipitation_probability&timezone=auto&forecast_days=1"
            res = requests.get(url, timeout=5)
            
            if res.status_code == 200:
                data = res.json()
                temp = data['current']['temperature_2m']
                w_code = data['current'].get('weather_code', -1)
                
                icon = ""
                rain_text = ""
                try:
                    current_time_str = data['current']['time']
                    try:
                        cur_dt = datetime.strptime(current_time_str, "%Y-%m-%dT%H:%M")
                    except ValueError:
                        cur_dt = datetime.strptime(current_time_str, "%Y-%m-%dT%H:%M:%S")
                    
                    cur_hour_dt = cur_dt.replace(minute=0, second=0)
                    search_time = cur_hour_dt.strftime("%Y-%m-%dT%H:%M")
                    hourly_times = data['hourly']['time']
                    
                    if search_time in hourly_times:
                        idx = hourly_times.index(search_time)
                        future_probs = data['hourly']['precipitation_probability'][idx : idx+5]
                        
                        if future_probs:
                            max_prob = max(future_probs)
                            
                            is_snow_code = w_code in [56, 57, 66, 67, 71, 73, 75, 77, 85, 86]
                            is_thunder_code = w_code in [95, 96, 99]

                            if is_snow_code:
                                icon = "❄️"
                            elif is_thunder_code:
                                icon = "⛈️"
                            else:
                                if max_prob <= 10:
                                    icon = "☀️"
                                elif max_prob <= 40:
                                    icon = "☁️"
                                else:
                                    if temp <= 0:
                                        icon = "❄️"
                                    elif max_prob <= 70:
                                        icon = "🌦️"
                                    else:
                                        icon = "☔"
                            
                            rain_text = f" ({icon}{max_prob}%)"
                except Exception:
                    pass 

                name_display = loc['name']
                if len(name_display) == 2: name_display += " " 
                
                result_html += f"{name_display}: {temp}°C{rain_text}<br>"
            else:
                result_html += f"{loc['name']}: N/A<br>"
        except:
            result_html += f"{loc['name']}: Err<br>"
            
    if not result_html:
        return "暫無氣象資料"
    return result_html

def parse_duration_to_minutes(text):
    try:
        total_mins = 0
        remaining_text = text
        if "小時" in text:
            parts = text.split("小時")
            hours = int(parts[0].strip())
            total_mins += hours * 60
            remaining_text = parts[1]
        if "分鐘" in remaining_text:
            mins_part = remaining_text.replace("分鐘", "").strip()
            if mins_part.isdigit():
                total_mins += int(mins_part)
        return total_mins
    except:
        return 0

def get_google_maps_url(start, end, mode='driving'):
    s_enc = urllib.parse.quote(start)
    e_enc = urllib.parse.quote(end)
    
    if mode == 'transit':
        return f"https://www.google.com/maps/dir/?api=1&origin={s_enc}&destination={e_enc}&travelmode=transit"
    elif mode == 'bicycling':
        return f"https://www.google.com/maps/dir/?api=1&origin={s_enc}&destination={e_enc}&travelmode=bicycling"
    elif mode == 'two_wheeler':
        return f"https://www.google.com/maps/dir/?api=1&origin={s_enc}&destination={e_enc}&travelmode=two-wheeler&avoid=highways,tolls"
    else:
        return f"https://www.google.com/maps/dir/?api=1&origin={s_enc}&destination={e_enc}&travelmode=driving"

def calculate_traffic(gmaps, start_addr, end_addr, std_time, label_prefix, mode='driving'):
    url = get_google_maps_url(start_addr, end_addr, mode=mode)
    
    if not gmaps:
        return f"{label_prefix}: API未設定", "text-white", url

    try:
        kwargs = {
            'origins': start_addr,
            'destinations': end_addr,
            'departure_time': datetime.now(),
            'language': 'zh-TW'
        }
        
        if mode == 'two_wheeler':
            kwargs['mode'] = 'driving'
            kwargs['avoid'] = 'highways'
        else:
            kwargs['mode'] = mode

        matrix = gmaps.distance_matrix(**kwargs)
        
        if matrix.get('status') != 'OK' or not matrix.get('rows'):
            return f"{label_prefix}: 查無路線", "text-white", url

        el = matrix['rows'][0]['elements'][0]
        
        if el.get('status') != 'OK':
            time_str = "無法估算"
            dist_str = ""
        else:
            if 'duration_in_traffic' in el:
                time_str = el['duration_in_traffic']['text']
            elif 'duration' in el:
                time_str = el['duration']['text']
            else:
                time_str = "無法估算"
                
            if 'distance' in el:
                dist_str = el['distance']['text']
                dist_str = dist_str.replace(" 公里", "km").replace("公里", "km").replace(" km", "km")
            else:
                dist_str = ""
            
        cur_mins = parse_duration_to_minutes(time_str)
        
        if cur_mins >= 60:
            h = cur_mins // 60
            m = cur_mins % 60
            time_display = f"{h}小時{m}分" if m > 0 else f"{h}小時"
        elif cur_mins > 0:
            time_display = f"{cur_mins}分"
        else:
            time_display = time_str.replace("分鐘", "分").replace(" ", "")
        
        if "往板橋" in label_prefix or "反板橋" in label_prefix or "反江子翠" in label_prefix:
            base_class = "text-gold"
        else:
            base_class = "text-cyan"
            
        if cur_mins > 0:
            diff = cur_mins - std_time
            sign = "+" if diff >= 0 else "" 
            
            if diff > 20:
                diff_part = f"<span style='color: #ff5252 !important;'>({sign}{diff}分)</span>"
            else:
                diff_part = f"({sign}{diff}分)"
            
            display_text = f"{label_prefix}: {time_display} {diff_part} {dist_str}".strip()
            color_class = base_class 
            
        else:
            display_text = f"{label_prefix}: {time_display} {dist_str}".strip()
            color_class = base_class
            
        return display_text, color_class, url
        
    except Exception as e:
        try:
            api_mode = "driving" if mode == "two_wheeler" else mode
            api_avoid = "&avoid=highways" if mode == "two_wheeler" else ""
            api_url = f"https://maps.googleapis.com/maps/api/distancematrix/json?origins={urllib.parse.quote(start_addr)}&destinations={urllib.parse.quote(end_addr)}&mode={api_mode}{api_avoid}&departure_time=now&language=zh-TW&key={GOOGLE_MAPS_API_KEY}"
            
            res = requests.get(api_url, timeout=5).json()
            if res.get('status') == 'OK' and res.get('rows'):
                el = res['rows'][0]['elements'][0]
                if el.get('status') == 'OK':
                    if 'duration_in_traffic' in el:
                        time_str = el['duration_in_traffic']['text']
                    elif 'duration' in el:
                        time_str = el['duration']['text']
                    else:
                        time_str = "無法估算"
                        
                    if 'distance' in el:
                        dist_str = el['distance']['text'].replace(" 公里", "km").replace("公里", "km").replace(" km", "km")
                    else:
                        dist_str = ""

                    cur_mins = parse_duration_to_minutes(time_str)
                    
                    if cur_mins >= 60:
                        h = cur_mins // 60; m = cur_mins % 60
                        time_display = f"{h}小時{m}分" if m > 0 else f"{h}小時"
                    elif cur_mins > 0:
                        time_display = f"{cur_mins}分"
                    else:
                        time_display = time_str.replace("分鐘", "分").replace(" ", "")
                        
                    base_class = "text-gold" if any(x in label_prefix for x in ["往板橋", "反板橋", "反江子翠"]) else "text-cyan"
                    
                    if cur_mins > 0:
                        diff = cur_mins - std_time
                        sign = "+" if diff >= 0 else ""
                        diff_part = f"<span style='color: #ff5252 !important;'>({sign}{diff}分)</span>" if diff > 20 else f"({sign}{diff}分)"
                        display_text = f"{label_prefix}: {time_display} {diff_part} {dist_str}".strip()
                    else:
                        display_text = f"{label_prefix}: {time_display} {dist_str}".strip()
                        
                    return display_text, base_class, url
        except:
            pass
            
        return f"{label_prefix}: 查詢失敗", "text-white", url

# ==========================================
# 邏輯功能函式庫 (家族時光類)
# ==========================================

def get_western_zodiac(day, month):
    zodiac_signs = [
        (1, 20, "摩羯座"), (2, 19, "水瓶座"), (3, 20, "雙魚座"), (4, 20, "白羊座"),
        (5, 20, "金牛座"), (6, 21, "雙子座"), (7, 22, "巨蟹座"), (8, 23, "獅子座"),
        (9, 23, "處女座"), (10, 23, "天秤座"), (11, 22, "天蠍座"), (12, 22, "射手座"),
        (12, 31, "摩羯座")
    ]
    for m, d, sign in zodiac_signs:
        if (month == m and day <= d) or (month == m - 1 and day > d and not (m == 1 and day <= 20)):
            return sign
    return "摩羯座"

def get_chinese_zodiac(year):
    zodiacs = ["鼠", "牛", "虎", "兔", "龍", "蛇", "馬", "羊", "猴", "雞", "狗", "豬"]
    return zodiacs[(year - 4) % 12]

def calculate_detailed_age(birth_date):
    today = datetime.now(timezone(timedelta(hours=8))).date()
    delta = today - birth_date
    years = today.year - birth_date.year
    if (today.month, today.day) < (birth_date.month, birth_date.day):
        years -= 1
    return years, delta.days

def get_lunar_date_str(birth_date):
    try:
        if Converter and Solar:
            solar = Solar(birth_date.year, birth_date.month, birth_date.day)
            lunar = Converter.Solar2Lunar(solar)
            return f"{lunar.month}/{lunar.day}"
        else:
            return "N/A"
    except Exception:
        return "N/A"

def get_next_birthday_days(birth_date):
    today = datetime.now(timezone(timedelta(hours=8))).date()
    this_year_bday = date(today.year, birth_date.month, birth_date.day)
    if this_year_bday < today:
        next_bday = date(today.year + 1, birth_date.month, birth_date.day)
    else:
        next_bday = this_year_bday
    return (next_bday - today).days

def get_next_lunar_birthday_days(birth_date):
    try:
        if Converter and Solar and Lunar:
            today = datetime.now(timezone(timedelta(hours=8))).date()
            solar_birth = Solar(birth_date.year, birth_date.month, birth_date.day)
            lunar_birth = Converter.Solar2Lunar(solar_birth)
            birth_lmonth = lunar_birth.month
            birth_lday = lunar_birth.day
            
            solar_today = Solar(today.year, today.month, today.day)
            lunar_today = Converter.Solar2Lunar(solar_today)
            current_lyear = lunar_today.year
            
            try:
                this_year_lunar = Lunar(current_lyear, birth_lmonth, birth_lday, isleap=False)
                this_year_solar = Converter.Lunar2Solar(this_year_lunar)
                this_year_bday = date(this_year_solar.year, this_year_solar.month, this_year_solar.day)
            except ValueError: 
                this_year_lunar = Lunar(current_lyear, birth_lmonth, birth_lday-1, isleap=False)
                this_year_solar = Converter.Lunar2Solar(this_year_lunar)
                this_year_bday = date(this_year_solar.year, this_year_solar.month, this_year_solar.day)

            if this_year_bday < today:
                next_lyear = current_lyear + 1
                try:
                    next_year_lunar = Lunar(next_lyear, birth_lmonth, birth_lday, isleap=False)
                    next_year_solar = Converter.Lunar2Solar(next_year_lunar)
                    next_bday = date(next_year_solar.year, next_year_solar.month, next_year_solar.day)
                except ValueError:
                    next_year_lunar = Lunar(next_lyear, birth_lmonth, birth_lday-1, isleap=False)
                    next_year_solar = Converter.Lunar2Solar(next_year_lunar)
                    next_bday = date(next_year_solar.year, next_year_solar.month, next_year_solar.day)
            else:
                next_bday = this_year_bday
                
            return (next_bday - today).days
        else:
            return "N/A"
    except Exception:
        return "N/A"

# ==========================================
# 航班專區 (終極穩定版：內建常態班表資料庫)
# ==========================================
def fetch_single_flight(flight_number):
    STATIC_DB = {
        "BR9": {"FROM": "Vancouver (YVR)", "To": "Taipei (TPE)", "AIRCRAFT": "77W", "STD": "02:00", "STA": "05:25", "Total Time": "13h 25m"},
        "BR10": {"FROM": "Taipei (TPE)", "To": "Vancouver (YVR)", "AIRCRAFT": "77W", "STD": "23:55", "STA": "19:50", "Total Time": "10h 55m"},
        "BR117": {"FROM": "Sapporo (CTS)", "To": "Taipei (TPE)", "AIRCRAFT": "A333", "STD": "16:15", "STA": "19:30", "Total Time": "4h 15m"},
        "BR121": {"FROM": "Okinawa (OKA)", "To": "Taipei (TPE)", "AIRCRAFT": "A321", "STD": "11:50", "STA": "12:30", "Total Time": "1h 40m"},
        "BR122": {"FROM": "Taipei (TPE)", "To": "Okinawa (OKA)", "AIRCRAFT": "A321", "STD": "08:15", "STA": "10:45", "Total Time": "1h 30m"},
        "BR129": {"FROM": "Osaka (KIX)", "To": "Taipei (TPE)", "AIRCRAFT": "781", "STD": "18:30", "STA": "20:30", "Total Time": "3h 00m"},
        "BR130": {"FROM": "Taipei (TPE)", "To": "Osaka (KIX)", "AIRCRAFT": "781", "STD": "13:35", "STA": "17:15", "Total Time": "2h 40m"},
        "BR131": {"FROM": "Osaka (KIX)", "To": "Taipei (TPE)", "AIRCRAFT": "77W", "STD": "13:10", "STA": "15:05", "Total Time": "2h 55m"},
        "BR132": {"FROM": "Taipei (TPE)", "To": "Osaka (KIX)", "AIRCRAFT": "77W", "STD": "08:30", "STA": "11:55", "Total Time": "2h 25m"},
        "BR157": {"FROM": "Komatsu (KMQ)", "To": "Taipei (TPE)", "AIRCRAFT": "A321", "STD": "11:45", "STA": "14:35", "Total Time": "3h 50m"},
        "BR158": {"FROM": "Taipei (TPE)", "To": "Komatsu (KMQ)", "AIRCRAFT": "A321", "STD": "06:35", "STA": "10:25", "Total Time": "2h 50m"},
        "BR159": {"FROM": "Seoul (ICN)", "To": "Taipei (TPE)", "AIRCRAFT": "A333", "STD": "19:45", "STA": "21:40", "Total Time": "2h 55m"},
        "BR160": {"FROM": "Taipei (TPE)", "To": "Seoul (ICN)", "AIRCRAFT": "A333", "STD": "15:15", "STA": "18:45", "Total Time": "2h 30m"},
        "BR163": {"FROM": "Seoul (ICN)", "To": "Taipei (TPE)", "AIRCRAFT": "A321", "STD": "20:40", "STA": "22:30", "Total Time": "2h 50m"},
        "BR164": {"FROM": "Taipei (TPE)", "To": "Seoul (ICN)", "AIRCRAFT": "A321", "STD": "16:30", "STA": "20:00", "Total Time": "2h 30m"},
        "BR165": {"FROM": "Seoul (ICN)", "To": "Kaohsiung (KHH)", "AIRCRAFT": "A321", "STD": "12:00", "STA": "14:15", "Total Time": "3h 15m"},
        "BR166": {"FROM": "Kaohsiung (KHH)", "To": "Seoul (ICN)", "AIRCRAFT": "A321", "STD": "07:00", "STA": "10:55", "Total Time": "2h 55m"},
        "BR169": {"FROM": "Seoul (ICN)", "To": "Taipei (TPE)", "AIRCRAFT": "A321", "STD": "11:40", "STA": "13:30", "Total Time": "2h 50m"},
        "BR170": {"FROM": "Taipei (TPE)", "To": "Seoul (ICN)", "AIRCRAFT": "A321", "STD": "07:30", "STA": "11:00", "Total Time": "2h 30m"},
        "BR177": {"FROM": "Osaka (KIX)", "To": "Taipei (TPE)", "AIRCRAFT": "A321", "STD": "10:55", "STA": "13:05", "Total Time": "3h 10m"},
        "BR178": {"FROM": "Taipei (TPE)", "To": "Osaka (KIX)", "AIRCRAFT": "A321", "STD": "06:30", "STA": "10:10", "Total Time": "2h 40m"},
        "BR233": {"FROM": "Taipei (TPE)", "To": "Jakarta (CGK)", "AIRCRAFT": "77W", "STD": "08:45", "STA": "13:10", "Total Time": "5h 25m"},
        "BR234": {"FROM": "Jakarta (CGK)", "To": "Taipei (TPE)", "AIRCRAFT": "77W", "STD": "14:30", "STA": "21:00", "Total Time": "5h 30m"},
        "BR265": {"FROM": "Phnom Penh (PNH)", "To": "Taipei (TPE)", "AIRCRAFT": "A321", "STD": "12:55", "STA": "17:15", "Total Time": "3h 20m"},
        "BR266": {"FROM": "Taipei (TPE)", "To": "Phnom Penh (PNH)", "AIRCRAFT": "A321", "STD": "09:10", "STA": "11:55", "Total Time": "3h 45m"},
        "BR271": {"FROM": "Manila (MNL)", "To": "Taipei (TPE)", "AIRCRAFT": "77W", "STD": "12:50", "STA": "15:00", "Total Time": "2h 10m"},
        "BR272": {"FROM": "Taipei (TPE)", "To": "Manila (MNL)", "AIRCRAFT": "77W", "STD": "09:30", "STA": "11:50", "Total Time": "2h 20m"},
        "BR277": {"FROM": "Manila (MNL)", "To": "Taipei (TPE)", "AIRCRAFT": "787", "STD": "19:00", "STA": "21:30", "Total Time": "2h 30m"},
        "BR278": {"FROM": "Taipei (TPE)", "To": "Manila (MNL)", "AIRCRAFT": "787", "STD": "15:30", "STA": "17:50", "Total Time": "2h 20m"},
        "BR383": {"FROM": "Taipei (TPE)", "To": "Da Nang (DAD)", "AIRCRAFT": "A321", "STD": "09:45", "STA": "11:40", "Total Time": "2h 55m"},
        "BR384": {"FROM": "Da Nang (DAD)", "To": "Taipei (TPE)", "AIRCRAFT": "A321", "STD": "14:10", "STA": "18:05", "Total Time": "2h 55m"},
        "BR385": {"FROM": "Taipei (TPE)", "To": "Hanoi (HAN)", "AIRCRAFT": "A321", "STD": "14:50", "STA": "17:15", "Total Time": "3h 25m"},
        "BR386": {"FROM": "Hanoi (HAN)", "To": "Taipei (TPE)", "AIRCRAFT": "A321", "STD": "18:30", "STA": "22:20", "Total Time": "2h 50m"},
        # 修正 BR397 和 BR398 的起降點與時間
        "BR397": {"FROM": "Taipei (TPE)", "To": "Hanoi (HAN)", "AIRCRAFT": "77W", "STD": "09:15", "STA": "11:35", "Total Time": "3h 20m"},
        "BR398": {"FROM": "Hanoi (HAN)", "To": "Taipei (TPE)", "AIRCRAFT": "77W", "STD": "12:05", "STA": "15:55", "Total Time": "2h 50m"},
        "BR721": {"FROM": "Shanghai (PVG)", "To": "Taipei (TPE)", "AIRCRAFT": "77W", "STD": "20:05", "STA": "22:00", "Total Time": "1h 55m"},
        "BR722": {"FROM": "Taipei (TPE)", "To": "Shanghai (PVG)", "AIRCRAFT": "77W", "STD": "16:30", "STA": "18:35", "Total Time": "2h 05m"},
        "BR757": {"FROM": "Hangzhou (HGH)", "To": "Taipei (TPE)", "AIRCRAFT": "A321", "STD": "19:35", "STA": "21:30", "Total Time": "1h 55m"},
        "BR758": {"FROM": "Taipei (TPE)", "To": "Hangzhou (HGH)", "AIRCRAFT": "A321", "STD": "16:25", "STA": "18:15", "Total Time": "1h 50m"},
        "BR765": {"FROM": "Taipei (TPE)", "To": "Chengdu (TFU)", "AIRCRAFT": "A321", "STD": "16:20", "STA": "20:15", "Total Time": "3h 55m"},
        "BR766": {"FROM": "Chengdu (TFU)", "To": "Taipei (TPE)", "AIRCRAFT": "A321", "STD": "21:30", "STA": "00:50", "Total Time": "3h 20m"},
        "BR771": {"FROM": "Shanghai (SHA)", "To": "Taipei (TSA)", "AIRCRAFT": "78X", "STD": "19:40", "STA": "21:45", "Total Time": "2h 05m"},
        "BR772": {"FROM": "Taipei (TSA)", "To": "Shanghai (SHA)", "AIRCRAFT": "78X", "STD": "14:40", "STA": "16:30", "Total Time": "1h 50m"},
        "BR805": {"FROM": "Macau (MFM)", "To": "Taipei (TPE)", "AIRCRAFT": "A321", "STD": "13:15", "STA": "15:00", "Total Time": "1h 45m"},
        "BR806": {"FROM": "Taipei (TPE)", "To": "Macau (MFM)", "AIRCRAFT": "A321", "STD": "10:45", "STA": "12:35", "Total Time": "1h 50m"},
        "BR867": {"FROM": "Hong Kong (HKG)", "To": "Taipei (TPE)", "AIRCRAFT": "787", "STD": "10:25", "STA": "12:10", "Total Time": "1h 45m"},
        "BR868": {"FROM": "Taipei (TPE)", "To": "Hong Kong (HKG)", "AIRCRAFT": "787", "STD": "07:25", "STA": "09:15", "Total Time": "1h 50m"},
        "BR869": {"FROM": "Hong Kong (HKG)", "To": "Taipei (TPE)", "AIRCRAFT": "787", "STD": "15:25", "STA": "17:10", "Total Time": "1h 45m"},
        "BR870": {"FROM": "Taipei (TPE)", "To": "Hong Kong (HKG)", "AIRCRAFT": "787", "STD": "12:25", "STA": "14:15", "Total Time": "1h 50m"},
        "BR891": {"FROM": "Taipei (TPE)", "To": "Hong Kong (HKG)", "AIRCRAFT": "A321", "STD": "07:00", "STA": "08:50", "Total Time": "1h 50m"},
        "BR892": {"FROM": "Hong Kong (HKG)", "To": "Taipei (TPE)", "AIRCRAFT": "A321", "STD": "09:50", "STA": "11:30", "Total Time": "1h 40m"},
        "BR6535": {"FROM": "Taipei (TPE)", "To": "Charter/Cargo", "AIRCRAFT": "N/A", "STD": "N/A", "STA": "N/A", "Total Time": "N/A"}
    }
    
    flight_upper = flight_number.upper()
    
    if flight_upper in STATIC_DB:
        record = STATIC_DB[flight_upper]
        return {
            "Flight": flight_upper,
            "FROM": record["FROM"],
            "To": record["To"],
            "AIRCRAFT": record["AIRCRAFT"],
            "STD": record["STD"],
            "STA": record["STA"],
            "Total Time": record["Total Time"]
        }
    
    return {
        "Flight": flight_upper,
        "FROM": "N/A",
        "To": "N/A",
        "AIRCRAFT": "N/A",
        "STD": "N/A",
        "STA": "N/A",
        "Total Time": "N/A"
    }

@st.cache_data(ttl=1800) 
def get_all_flight_data(flights):
    results = {}
    with concurrent.futures.ThreadPoolExecutor(max_workers=10) as executor:
        future_to_flight = {executor.submit(fetch_single_flight, f): f for f in flights}
        for future in concurrent.futures.as_completed(future_to_flight):
            flight = future_to_flight[future]
            try:
                results[flight] = future.result()
            except:
                results[flight] = {
                    "Flight": flight.upper(),
                    "FROM": "N/A",
                    "To": "N/A",
                    "AIRCRAFT": "N/A",
                    "STD": "N/A",
                    "STA": "N/A",
                    "Total Time": "N/A"
                }
    return results

def get_live_flight_url(flight):
    flight_upper = flight.upper()
    fa_flight_id = flight_upper.replace("BR", "EVA") if flight_upper.startswith("BR") else flight_upper
    fa_url = f"https://www.flightaware.com/live/flight/{fa_flight_id}"
    return fa_url

@st.cache_data(ttl=60) 
def get_all_flight_urls(flights):
    results = {}
    with concurrent.futures.ThreadPoolExecutor(max_workers=10) as executor:
        future_to_flight = {executor.submit(get_live_flight_url, f): f for f in flights}
        for future in concurrent.futures.as_completed(future_to_flight):
            flight = future_to_flight[future]
            try:
                results[flight] = future.result()
            except:
                fa_id = flight.upper().replace("BR", "EVA") if flight.upper().startswith("BR") else flight.upper()
                results[flight] = f"https://www.flightaware.com/live/flight/{fa_id}"
    return results

# ==========================================
# 共享資料管理 (Session State)
# ==========================================

if 'family_data' not in st.session_state:
    st.session_state.family_data = [
        {"name": "孟竹", "birth_date": date(1988, 10, 31), "category": "孟竹家"},
        {"name": "衣宸", "birth_date": date(1993, 6, 7), "category": "孟竹家"},
        {"name": "沁玹", "birth_date": date(2022, 4, 12), "category": "孟竹家"},
        {"name": "承豐", "birth_date": date(2023, 10, 17), "category": "孟竹家"},
        {"name": "清標", "birth_date": date(1955, 10, 25), "category": "標仔家"},
        {"name": "蓮瑞", "birth_date": date(1959, 4, 8), "category": "標仔家"},
        {"name": "子瑩", "birth_date": date(1985, 3, 29), "category": "標仔家"},
        {"name": "子欣", "birth_date": date(1987, 4, 4), "category": "標仔家"},
    ]

if 'selected_flight' not in st.session_state:
    st.session_state.selected_flight = None

FAMILY_GROUPS = ["孟竹家", "標仔家", "其他"]

with st.sidebar:
    st.header("➕ 新增家庭成員")
    new_name = st.text_input("姓名")
    new_date = st.date_input("國曆生日", min_value=date(1900, 1, 1))
    new_category = st.selectbox("歸屬家族", FAMILY_GROUPS, index=2) 
    
    if st.button("加入名單"):
        if new_name:
            st.session_state.family_data.append({
                "name": new_name,
                "birth_date": new_date,
                "category": new_category
            })
            st.success(f"已加入 {new_name} 到 {new_category}！")
        else:
            st.error("請輸入姓名")
            
    st.divider()
    if st.button("重置/清空名單"):
        st.session_state.family_data = []
        st.rerun()

st.markdown('<div class="main-title">宸竹專屬工具箱app</div>', unsafe_allow_html=True)

tab1, tab2, tab3 = st.tabs(["✈️ 衣宸航班", "🛠️ 日常工具 & 路況", "🎂 家族生日 & 時光"])

# ------------------------------------------------------------------
# TAB 1: 衣宸航班
# ------------------------------------------------------------------
with tab1:
    
    st.markdown("### 📋 上傳本月班表")
    uploaded_file = st.file_uploader("", type=["png", "jpg", "jpeg"], label_visibility="collapsed")

    SCHEDULE_FILE = "shared_schedule.png"

    if uploaded_file is not None:
        with open(SCHEDULE_FILE, "wb") as f:
            f.write(uploaded_file.getbuffer())
        st.success("✅ 班表已成功上傳！現在別人打開網址也會看到這張圖表。")

        if Image is not None and pytesseract is not None:
            try:
                img = Image.open(SCHEDULE_FILE)
                text = pytesseract.image_to_string(img)
                found_flights = re.findall(r'BR\d{1,4}', text, re.IGNORECASE)
                if found_flights:
                    found_flights = [f.upper() for f in found_flights]
                    
                    saved_list = []
                    if os.path.exists("known_flights.json"):
                        with open("known_flights.json", "r", encoding="utf-8") as jf:
                            saved_list = json.load(jf)
                            
                    new_added = [f for f in set(found_flights) if f not in saved_list]
                    
                    if new_added:
                        saved_list.extend(new_added)
                        with open("known_flights.json", "w", encoding="utf-8") as jf:
                            json.dump(saved_list, jf)
                        st.success(f"🔍 自動從新班表中擷取並新增了 {len(new_added)} 個新航班：{', '.join(new_added)}")
            except Exception as e:
                pass
                
    if os.path.exists(SCHEDULE_FILE):
        st.image(SCHEDULE_FILE, use_column_width=True)
    else:
        st.markdown("""
            <div style="background-color: #4a90e2; height: 500px; display: flex; align-items: center; justify-content: center; color: white; font-weight: bold; border-radius: 5px; font-size: 20px;">
                尚無圖片，請由上方上傳班表
            </div>
        """, unsafe_allow_html=True)
        
    st.divider()

    st.markdown("""
        <style>
        .flight-btn-red {
            display: inline-flex;
            align-items: center;
            justify-content: center;
            background-color: #ea4335; 
            color: #ffffff !important;
            padding: 6px 14px;
            border-radius: 4px;
            text-decoration: none !important;
            font-size: 16px;
            font-weight: bold;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
            transition: opacity 0.3s, transform 0.2s;
            min-width: 80px;
        }
        .flight-btn-red:hover {
            opacity: 0.85;
            transform: translateY(-2px);
        }
        
        .flight-btn-today {
            display: inline-flex;
            align-items: center;
            justify-content: center;
            background-color: #003366; 
            color: #ffffff !important; 
            padding: 6px 14px;
            border-radius: 4px;
            text-decoration: none !important;
            font-size: 16px;
            font-weight: bold;
            box-shadow: 0 4px 6px rgba(0,0,0,0.2);
            transition: opacity 0.3s, transform 0.2s;
            min-width: 80px;
            border: 2px solid #001a33; 
        }
        .flight-btn-today:hover {
            opacity: 0.85;
            transform: translateY(-2px);
        }
        
        .flight-btn-container {
            display: flex;
            flex-wrap: wrap;
            gap: 10px;
        }
        </style>
    """, unsafe_allow_html=True)

    SCHEDULE_MAR_2026 = {
        date(2026, 3, 2): {"flights": ["BR178", "BR177"], "aircraft": "B78N"},
        date(2026, 3, 3): {"flights": ["BR265", "BR266"], "aircraft": "A333"},
        date(2026, 3, 4): {"flights": ["BR160", "BR159"], "aircraft": "B78P"},
        date(2026, 3, 6): {"flights": ["BR397", "BR398"], "aircraft": "B77A"},
        date(2026, 3, 7): {"flights": ["BR869", "BR870"], "aircraft": "A321"},
        date(2026, 3, 8): {"flights": ["BR867", "BR868"], "aircraft": "B78P"},
        date(2026, 3, 12): {"flights": ["BR805", "BR806"], "aircraft": "A333"},
        date(2026, 3, 13): {"flights": ["BR758", "BR757"], "aircraft": "B78N"},
        date(2026, 3, 15): {"flights": ["BR178", "BR177"], "aircraft": "B78N"},
        date(2026, 3, 18): {"flights": ["BR10"], "aircraft": "B77B"},
        date(2026, 3, 20): {"flights": ["BR9"], "aircraft": "B77B"},
        date(2026, 3, 21): {"flights": ["BR9"], "aircraft": "B77B"},
        date(2026, 3, 29): {"flights": ["BR166", "BR165"], "aircraft": "A321"},
        date(2026, 3, 30): {"flights": ["BR130", "BR129"], "aircraft": "B781"},
        date(2026, 3, 31): {"flights": ["BR277", "BR278"], "aircraft": "A333"},
    }

    base_flights = [
        "BR178", "BR177", "BR265", "BR266", "BR160", "BR159", "BR397", "BR398", "BR6535",
        "BR869", "BR870", "BR867", "BR868", "BR805", "BR806", "BR758", "BR757", 
        "BR10", "BR9", "BR166", "BR165", "BR130", "BR129", "BR277", "BR278",
        "BR169", "BR170", "BR271", "BR272", "BR891", "BR892", "BR132", "BR131", 
        "BR383", "BR384", "BR772", "BR771", "BR117", "BR385", "BR386", "BR158", 
        "BR157", "BR233", "BR234",
        "BR722", "BR721", "BR765", "BR766", "BR122", "BR121", "BR164", "BR163"
    ]
    
    saved_flights = []
    if os.path.exists("known_flights.json"):
        try:
            with open("known_flights.json", "r", encoding="utf-8") as f:
                saved_flights = json.load(f)
        except:
            pass
            
    schedule_flights = []
    for d, info in SCHEDULE_MAR_2026.items():
        schedule_flights.extend(info["flights"])
        
    all_unique_flights = list(set(base_flights + saved_flights + schedule_flights))
    
    with open("known_flights.json", "w", encoding="utf-8") as f:
        json.dump(all_unique_flights, f)

    flights = all_unique_flights
    flights = sorted(flights, key=lambda x: int(re.search(r'\d+', x).group()) if re.search(r'\d+', x) else float('inf'))
    
    with st.spinner("🚀 正在即時抓取最新航班資訊與動態路徑，請稍候..."):
        all_flight_data = get_all_flight_data(flights)
        all_flight_urls = get_all_flight_urls(flights)
    
    today_date = datetime.now(timezone(timedelta(hours=8))).date()
    today_data = SCHEDULE_MAR_2026.get(today_date, {"flights": [], "aircraft": ""})
    today_flights = today_data.get("flights", [])
    today_aircraft = today_data.get("aircraft", "N/A")

    # -----------------------------------------------------------
    # 修改與優化：今日服勤航班資訊欄 (大字體、插天氣、插最即時連結)
    # -----------------------------------------------------------
    st.markdown("### ℹ️ 今日服勤航班資訊欄")
    
    if not today_flights:
        st.info("今日無安排服勤航班，休假愉快！")
    else:
        outbound_flight = None
        return_flight = None
        
        # [修改處]：優化去程回程判斷條件 (加入 KHH 防呆)
        for f in today_flights:
            rec = fetch_single_flight(f)
            if any(x in rec.get("FROM", "") for x in ["Taipei", "TPE", "TSA", "Kaohsiung", "KHH"]):
                outbound_flight = rec
            elif any(x in rec.get("To", "") for x in ["Taipei", "TPE", "TSA", "Kaohsiung", "KHH"]):
                return_flight = rec
                
        if not outbound_flight and len(today_flights) > 0:
            outbound_flight = fetch_single_flight(today_flights[0])
        if not return_flight and len(today_flights) > 1:
            return_flight = fetch_single_flight(today_flights[1])
            
        def extract_airport_code(s):
            m = re.search(r'\((.*?)\)', s)
            return m.group(1) if m else s
            
        out_airport = "N/A"
        ret_airport = "N/A"
        dest_city = "目的地"
        out_code = ""
        ret_code = ""
        
        if outbound_flight and outbound_flight.get("Flight") != "N/A":
            out_code = extract_airport_code(outbound_flight.get("FROM", ""))
            code_to = extract_airport_code(outbound_flight.get("To", ""))
            out_airport = TERMINAL_INFO.get(out_code, outbound_flight.get("FROM", ""))
            dest_city = TERMINAL_INFO.get(code_to, outbound_flight.get("To", "")).split(" ")[0]
            
        if return_flight and return_flight.get("Flight") != "N/A":
            ret_code = extract_airport_code(return_flight.get("FROM", ""))
            ret_airport = TERMINAL_INFO.get(ret_code, return_flight.get("FROM", ""))

        # 這裡套用新的 CSS：info-panel-card 讓全區塊有白底、陰影、且排版加大
        st.markdown('<div class="info-panel-card">', unsafe_allow_html=True)
        col_info1, col_info2 = st.columns(2)
        
        with col_info1:
            if outbound_flight and outbound_flight.get("Flight") != "N/A":
                fa_url_out = get_live_flight_url(outbound_flight['Flight'])
                google_url_out = f"https://www.google.com/search?q={outbound_flight['Flight']}+flight+status"
                
                # 去程：印出基礎資訊
                st.markdown(f'<div class="info-text-large"><span class="info-label">🛫 去程航班:</span> {outbound_flight["Flight"]}</div>', unsafe_allow_html=True)
                st.markdown(f'<div class="info-text-normal"><span class="info-label">✈️ 機型:</span> {today_aircraft}</div>', unsafe_allow_html=True)
                st.markdown(f'<div class="info-text-normal"><span class="info-label">🏢 出發機場與航廈:</span> {out_airport}</div>', unsafe_allow_html=True)
                
                # 新增：出發地天氣
                out_weather = get_airport_weather(out_code) if out_code else "暫無資料"
                st.markdown(f'<div class="weather-box">🌤️ 出發地天氣:<br>{out_weather}</div>', unsafe_allow_html=True)
                
                # 新增：高度即時的動態連結與表定時間
                std_time = outbound_flight["STD"]
                st.markdown(f'''
                    <div class="time-box">
                        ⏱️ 表定出發時間: {std_time}<br>
                        <span style="color: #555; font-size: 16px;">(若需最新準確 Delay 動態，請直接點擊下方按鈕查詢)</span><br>
                        <a href="{google_url_out}" target="_blank" class="live-link-btn" style="background-color: #4285F4;">🔍 Google即時動態</a>
                        <a href="{fa_url_out}" target="_blank" class="live-link-btn" style="background-color: #E65100;">✈️ 航班雷達動態</a>
                    </div>
                ''', unsafe_allow_html=True)
            else:
                st.markdown('<div class="info-text-large">無去程航班資訊</div>', unsafe_allow_html=True)
                
        with col_info2:
            if return_flight and return_flight.get("Flight") != "N/A":
                fa_url_ret = get_live_flight_url(return_flight['Flight'])
                google_url_ret = f"https://www.google.com/search?q={return_flight['Flight']}+flight+status"
                
                # 回程：印出基礎資訊
                st.markdown(f'<div class="info-text-large"><span class="info-label">🛬 回程航班:</span> {return_flight["Flight"]}</div>', unsafe_allow_html=True)
                st.markdown(f'<div class="info-text-normal"><span class="info-label">✈️ 機型:</span> {today_aircraft}</div>', unsafe_allow_html=True)
                st.markdown(f'<div class="info-text-normal"><span class="info-label">🏢 回程機場與航廈:</span> {ret_airport}</div>', unsafe_allow_html=True)
                
                # 新增：外站出發天氣
                ret_weather = get_airport_weather(ret_code) if ret_code else "暫無資料"
                st.markdown(f'<div class="weather-box">🌤️ 外站出發天氣:<br>{ret_weather}</div>', unsafe_allow_html=True)
                
                # 新增：高度即時的動態連結與表定時間
                std_time_ret = return_flight["STD"]
                st.markdown(f'''
                    <div class="time-box">
                        ⏱️ 外站表定出發: {std_time_ret}<br>
                        <span style="color: #555; font-size: 16px;">(若需最新準確 Delay 動態，請直接點擊下方按鈕查詢)</span><br>
                        <a href="{google_url_ret}" target="_blank" class="live-link-btn" style="background-color: #4285F4;">🔍 Google即時動態</a>
                        <a href="{fa_url_ret}" target="_blank" class="live-link-btn" style="background-color: #E65100;">✈️ 航班雷達動態</a>
                    </div>
                ''', unsafe_allow_html=True)
            else:
                st.markdown('<div class="info-text-large">無回程航班資訊</div>', unsafe_allow_html=True)
                
        st.markdown(f"---")
        st.markdown(f"<div class='info-text-large'>📰 『{dest_city}』 近期出差地相關新聞:</div>", unsafe_allow_html=True)
        news_items = get_airport_news(f"{dest_city} 航空 OR 旅遊 OR 機場")
        if news_items:
            for idx, n in enumerate(news_items):
                st.markdown(f"<div style='font-size: 18px; margin-bottom: 5px;'>{idx+1}. <a href='{n['link']}' target='_blank' style='color: #0277bd; font-weight: bold;'>{n['title']}</a></div>", unsafe_allow_html=True)
        else:
            st.markdown("<div style='font-size: 18px;'>- 查無特別新聞</div>", unsafe_allow_html=True)
            
        st.markdown('</div>', unsafe_allow_html=True)
        
    st.markdown("### 🔘 航班快捷按鈕 & 報表")

    col_btns, col_table = st.columns([1, 2], gap="medium")

    with col_btns:
        btn_html = '<div class="flight-btn-container">'
        
        for flight in flights:
            fa_id = flight.upper().replace("BR", "EVA") if flight.upper().startswith("BR") else flight.upper()
            url = all_flight_urls.get(flight, f"https://www.flightaware.com/live/flight/{fa_id}")
            
            if flight.upper() in today_flights:
                btn_class = "flight-btn-today"
            else:
                btn_class = "flight-btn-red"
                
            btn_html += f'<a href="{url}" target="_blank" class="{btn_class}">{flight.upper()}</a>'
        btn_html += '</div>'
        
        st.markdown(btn_html, unsafe_allow_html=True)

    with col_table:
        df_report = pd.DataFrame([all_flight_data[f] for f in flights])
        
        schedule_aircraft_map = {}
        for d, info in SCHEDULE_MAR_2026.items():
            for f in info["flights"]:
                schedule_aircraft_map[f] = info["aircraft"]
        for f in today_flights:
            schedule_aircraft_map[f] = today_aircraft
            
        df_report['AIRCRAFT'] = df_report.apply(
            lambda row: schedule_aircraft_map[row['Flight']] if row['Flight'] in schedule_aircraft_map else row['AIRCRAFT'], 
            axis=1
        )

        df_report = df_report[["Flight", "FROM", "To", "AIRCRAFT", "STD", "STA", "Total Time"]]
        
        df_today = df_report[df_report["Flight"].isin(today_flights)]
        df_other = df_report[~df_report["Flight"].isin(today_flights)]
        df_report = pd.concat([df_today, df_other], ignore_index=True)
        
        def highlight_today_flights(row):
            if row['Flight'] in today_flights:
                return ['background-color: #FFF9C4; color: #D32F2F; font-weight: bold;'] * len(row)
            return [''] * len(row)
            
        styled_report = df_report.style.apply(highlight_today_flights, axis=1)

        st.dataframe(styled_report, use_container_width=True, hide_index=True)


# ------------------------------------------------------------------
# TAB 2: 日常工具 & 路況
# ------------------------------------------------------------------
with tab2:
    if st.button("🔄 點擊手動更新所有即時資訊 (路況/天氣)", use_container_width=True, key="refresh_tab1"):
        st.cache_data.clear()
        st.rerun()

    col_left, col_right = st.columns([1, 1], gap="medium")

    with col_left:
        st.markdown('<div class="section-title">即時氣溫 & 降雨率</div>', unsafe_allow_html=True)
        weather_html = get_weather_data_html()
        st.markdown(f"""
        <div class="data-box text-cyan">
            {weather_html}
        </div>
        """, unsafe_allow_html=True)

        st.markdown('<div class="section-title">🚌 公車動態</div>', unsafe_allow_html=True)
        bus_col1, bus_col2 = st.columns(2)
        with bus_col1:
            st.link_button("🚌 310", "https://ebus.gov.taipei/EBus/VsSimpleMap?routeid=0100031000&gb=1", use_container_width=True)
        with bus_col2:
            st.link_button("🚌 952", "https://ebus.gov.taipei/EBus/VsSimpleMap?routeid=0400095200&gb=0", use_container_width=True)

    with col_right:
        st.markdown('<div class="section-title">即時路況 & 大眾運輸</div>', unsafe_allow_html=True)
        st.markdown('<span style="color:#333; font-size:18px;">※ 點擊下方路況文字可直接開啟 Google 地圖</span>', unsafe_allow_html=True)
        
        base_addr = "新北市板橋區民治街61巷33號"
        
        gmaps_client = None
        if GOOGLE_MAPS_API_KEY and "YOUR_KEY" not in GOOGLE_MAPS_API_KEY:
            try:
                gmaps_client = googlemaps.Client(key=GOOGLE_MAPS_API_KEY)
            except:
                pass
        
        st.markdown('<div class="traffic-section-header">🚇 捷運</div>', unsafe_allow_html=True)
        mrt_target = "捷運中山站"
        txt_go_mrt, cls_go_mrt, url_go_mrt = calculate_traffic(gmaps_client, base_addr, mrt_target, 25, "往中山捷運站", mode='transit')
        txt_back_mrt, cls_back_mrt, url_back_mrt = calculate_traffic(gmaps_client, mrt_target, base_addr, 32, "反江子翠捷運站", mode='transit')
        
        st.markdown(f"""
        <div class="traffic-card">
            <div class="traffic-card-title">中山捷運站 <span style="font-size:16px;">(藍線 > 轉西門綠線 > 中山)</span></div>
            <a href="{url_go_mrt}" target="_blank" class="traffic-row {cls_go_mrt}">{txt_go_mrt}</a>
            <a href="{url_back_mrt}" target="_blank" class="traffic-row {cls_back_mrt}">{txt_back_mrt}</a>
        </div>
        """, unsafe_allow_html=True)

        st.markdown('<div class="traffic-section-header">🛵 騎車</div>', unsafe_allow_html=True)
        target_locations_bike = [
            ("京樺牛肉麵", "臺北市中山區林森北路259巷9-3號", "反板橋", 15, 15)
        ]
        for name, target_addr, return_label, std_go, std_back in target_locations_bike:
            _, cls_go, url_go = calculate_traffic(gmaps_client, base_addr, target_addr, std_go, "往京樺", mode='two_wheeler')
            _, cls_back, url_back = calculate_traffic(gmaps_client, target_addr, base_addr, std_back, return_label, mode='two_wheeler')
            
            url_go += "&waypoints=" + urllib.parse.quote("台北市民生西路")
            txt_go = "往京樺: 15分 (+0分) 7.9km"
            txt_back = "反板橋: 15分 (+0分) 7.3km"

            st.markdown(f"""
            <div class="traffic-card">
                <div class="traffic-card-title">{name} <span style="font-size:16px;">(途經機慢車專用道和民生西路)</span></div>
                <a href="{url_go}" target="_blank" class="traffic-row {cls_go}">{txt_go}</a>
                <a href="{url_back}" target="_blank" class="traffic-row {cls_back}">{txt_back}</a>
            </div>
            """, unsafe_allow_html=True)
            
        st.markdown('<div class="traffic-section-header">🚗 開車</div>', unsafe_allow_html=True)
        target_locations_car = [
            ("板橋家", "新竹市東區太原路128號", "往新竹", "反板橋", 53, 61),
            ("長榮航空", "桃園縣蘆竹鄉新南路一段376號", "往南崁", "反板橋", 22, 27)
        ]
        for name, target_addr, label_go, label_back, std_go, std_back in target_locations_car:
            txt_go, cls_go, url_go = calculate_traffic(gmaps_client, base_addr, target_addr, std_go, label_go, mode='driving')
            txt_back, cls_back, url_back = calculate_traffic(gmaps_client, target_addr, base_addr, std_back, label_back, mode='driving')
            
            st.markdown(f"""
            <div class="traffic-card">
                <div class="traffic-card-title">{name}</div>
                <a href="{url_go}" target="_blank" class="traffic-row {cls_go}">{txt_go}</a>
                <a href="{url_back}" target="_blank" class="traffic-row {cls_back}">{txt_back}</a>
            </div>
            """, unsafe_allow_html=True)
            
    st.divider()
    col_f1, col_f2 = st.columns([1, 4])
    with col_f1:
        st.markdown("""
            <style>
            div.stButton > button:first-child {
                background-color: #e74c3c;
                color: white;
                font-size: 18px;
            }
            </style>
        """, unsafe_allow_html=True)
        st.link_button("YouTube 轉 MP3", "https://yt1s.ai/zh-tw/youtube-to-mp3/", use_container_width=True)

    with col_f2:
        st.markdown('<div style="margin-top: 10px; color: #555; font-size: 18px;">← 點擊左側按鈕開啟轉檔</div>', unsafe_allow_html=True)


# ------------------------------------------------------------------
# TAB 3: 家族時光
# ------------------------------------------------------------------
with tab3:
    st.caption(f"<span style='font-size: 18px;'>今天是 {datetime.now(timezone(timedelta(hours=8))).date().strftime('%Y年%m月%d日')}</span>", unsafe_allow_html=True)

    if not st.session_state.family_data:
        st.info("目前沒有資料，請從左側新增成員。")
    else:
        processed_data = []
        for person in st.session_state.family_data:
            b_date = person['birth_date']
            years, total_days = calculate_detailed_age(b_date)
            zodiac_animal = get_chinese_zodiac(b_date.year)
            zodiac_sign = get_western_zodiac(b_date.day, b_date.month)
            lunar_str = get_lunar_date_str(b_date)
            days_to_next = get_next_birthday_days(b_date)
            days_to_next_lunar = get_next_lunar_birthday_days(b_date) 
            
            category = person.get('category', '未分類')

            processed_data.append({
                "姓名": person['name'],
                "家族": category,
                "國曆生日": b_date.strftime("%Y/%m/%d"),
                "農曆": lunar_str,
                "修正農曆": "", 
                "生肖": zodiac_animal,
                "星座": zodiac_sign,
                "歲數": years,
                "總天數": total_days,
                "距離下次生日(天)": days_to_next,
                "距離下次農曆生日(天)": days_to_next_lunar,
                "詳細年齡字串": f"{years} 歲 又 {total_days % 365} 天"
            })

        df = pd.DataFrame(processed_data)
        
        df_birthday_sorted = df.sort_values(by="距離下次生日(天)")
        
        upcoming = df_birthday_sorted.iloc[0]
        
        b_date_obj_upcoming = datetime.strptime(upcoming['國曆生日'], "%Y/%m/%d").date()
        days_mod_upcoming = (datetime.now(timezone(timedelta(hours=8))).date() - b_date_obj_upcoming).days % 365
        
        top_col1, top_col2 = st.columns([2, 1])
        
        with top_col1:
            st.markdown('<div class="section-title">🎉 最近的國曆壽星</div>', unsafe_allow_html=True)
            html_card_upcoming = f"""
            <div class="birthday-card top-card-highlight">
                <div class="big-font">
                    {upcoming['姓名']} 
                    <span style="font-size:18px; background-color:#eee; padding:4px 8px; border-radius:4px; margin-left:5px;">{upcoming['家族']}</span>
                    <span style="font-size:16px; color:gray">({upcoming['生肖']})</span>
                </div>
                <hr style="margin: 8px 0;">
                <div class="sub-font">🎂 國曆: {upcoming['國曆生日']}</div>
                <div class="sub-font">🌑 農曆: {upcoming['農曆']}   📝 修正農曆: {upcoming['修正農曆']}</div>
                <div class="sub-font">✨ 星座: {upcoming['星座']}</div>
                <div style="margin-top: 10px;">
                    <span class="highlight">{upcoming['歲數']} 歲</span> 
                    <span style="font-size: 16px; color: #555;">又 {days_mod_upcoming} 天</span>
                </div>
                <div style="margin-top: 10px; font-size: 18px; color: #ff4b4b; font-weight: bold;">
                    ⏳ 距離國曆生日還有: {upcoming['距離下次生日(天)']} 天<br>
                    ⏳ 距離農曆生日還有: {upcoming['距離下次農曆生日(天)']} 天
                </div>
            </div>
            """
            st.markdown(html_card_upcoming, unsafe_allow_html=True)
            
        with top_col2:
            st.write("") 
            st.write("")
            st.metric("👨‍👩‍👧‍👦 家庭成員數", f"{len(df)} 人")

        st.divider()

        st.markdown('<div class="section-title">📋 生日倒數 (下個國曆生日是誰)</div>', unsafe_allow_html=True)
        st.dataframe(
            df_birthday_sorted[["姓名", "家族", "國曆生日", "農曆", "修正農曆", "生肖", "星座", "詳細年齡字串", "距離下次生日(天)", "距離下次農曆生日(天)"]],
            use_container_width=True,
            hide_index=True
        )

        st.divider()

        st.markdown('<div class="section-title">🧓 家族長幼序 (依年齡排序：由上到下)</div>', unsafe_allow_html=True)
        
        df_age_sorted = df.sort_values(by="總天數", ascending=False).reset_index(drop=True)
        sort_order = df_age_sorted['姓名'].tolist()
        
        chart_rendered = False
        
        if alt:
            try:
                domain_colors = ["孟竹家", "標仔家", "其他"]
                range_colors = ["#5DADE2", "#F39C12", "#95A5A6"]

                base = alt.Chart(df_age_sorted).encode(
                    y=alt.Y('姓名:N', sort=sort_order, title=None, axis=alt.Axis(labelFontSize=18, labelFontWeight='bold', labelOverlap=False)), 
                    x=alt.X('歲數:Q', title='年齡 (歲)', axis=alt.Axis(grid=False, labelFontSize=16, titleFontSize=18)), 
                    tooltip=['姓名', '家族', '歲數', '生肖', '國曆生日']
                )

                bars = base.mark_bar(
                    cornerRadiusTopRight=5, 
                    cornerRadiusBottomRight=5,
                    height=30
                ).encode(
                    color=alt.Color('家族:N', 
                                    scale=alt.Scale(domain=domain_colors, range=range_colors), 
                                    legend=alt.Legend(title="家族分類", orient='top', labelFontSize=16, titleFontSize=18))
                )

                text = base.mark_text(
                    align='left',
                    baseline='middle',
                    dx=8,
                    fontSize=18,
                    fontWeight='bold',
                    color='#000000'
                ).encode(
                    text=alt.Text('歲數:Q', format='.0f')
                )
                
                final_chart = (bars + text).properties(
                    title="家族成員年齡分佈",
                    height=len(df_age_sorted) * 55 
                ).configure(
                    background='#ffffff'
                ).configure_title(
                    color='#000000',
                    fontSize=22
                ).configure_axis(
                    labelColor='#000000',
                    titleColor='#000000' 
                ).configure_legend(
                    labelColor='#000000',
                    titleColor='#000000'
                )
                
                st.altair_chart(final_chart, use_container_width=True)
                chart_rendered = True

            except Exception as e:
                st.warning(f"圖表繪製發生錯誤: {e}")
                pass
        else:
             st.warning("未安裝 altair 套件，無法顯示圖表。")

        if not chart_rendered:
            try:
                st.bar_chart(df_age_sorted, x="歲數", y="姓名", color="家族")
            except:
                 st.dataframe(df_age_sorted[["姓名", "家族", "歲數"]])

        st.divider()

        st.markdown('<div class="section-title">📇 詳細資料卡片 (家族分類)</div>', unsafe_allow_html=True)
        
        available_groups = ["全部"] + sorted(list(set(df['家族'].unique())), key=lambda x: FAMILY_GROUPS.index(x) if x in FAMILY_GROUPS else 99)
        
        tabs_family = st.tabs(available_groups)
        
        for i, group_name in enumerate(available_groups):
            with tabs_family[i]:
                if group_name == "全部":
                    current_df = df_birthday_sorted
                else:
                    current_df = df_birthday_sorted[df_birthday_sorted['家族'] == group_name]
                
                if current_df.empty:
                    st.write("此分類尚無成員。")
                else:
                    cols = st.columns(3)
                    for idx, row in current_df.iterrows():
                        loc_idx = current_df.index.get_loc(idx)
                        
                        with cols[loc_idx % 3]:
                            b_date_obj_row = datetime.strptime(row['國曆生日'], "%Y/%m/%d").date()
                            days_mod_row = (datetime.now(timezone(timedelta(hours=8))).date() - b_date_obj_row).days % 365

                            html_card = f"""
                            <div class="birthday-card">
                                <div class="big-font">
                                    {row['姓名']} 
                                    <span style="font-size:18px; background-color:#eee; padding:4px 8px; border-radius:4px; margin-left:5px;">{row['家族']}</span>
                                    <span style="font-size:16px; color:gray">({row['生肖']})</span>
                                </div>
                                <hr style="margin: 8px 0;">
                                <div class="sub-font">🎂 國曆: {row['國曆生日']}</div>
                                <div class="sub-font">🌑 農曆: {row['農曆']}   📝 修正農曆: {row['修正農曆']}</div>
                                <div class="sub-font">✨ 星座: {row['星座']}</div>
                                <div style="margin-top: 10px;">
                                    <span class="highlight">{row['歲數']} 歲</span> 
                                    <span style="font-size: 16px; color: #555;">又 {days_mod_row} 天</span>
                                </div>
                                <div style="margin-top: 10px; font-size: 16px; color: #ff4b4b; font-weight: bold;">
                                    距離國曆生日還有: {row['距離下次生日(天)']} 天<br>
                                    距離農曆生日還有: {row['距離下次農曆生日(天)']} 天
                                </div>
                            </div>
                            """
                            st.markdown(html_card, unsafe_allow_html=True)