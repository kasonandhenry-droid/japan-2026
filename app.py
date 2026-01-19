import streamlit as st
import pandas as pd
import requests
from datetime import datetime, timedelta
import pytz
import base64
import os
import folium
from streamlit_folium import st_folium
import textwrap

# --- 1. 頁面設定 ---
st.set_page_config(
    page_title="2026 寒假日本行",
    page_icon="🇯🇵",
    layout="wide", 
    initial_sidebar_state="collapsed"
)

# --- 2. CSS 美化 ---
st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Noto+Serif+TC:wght@400;600;900&display=swap');
    @import url('https://fonts.googleapis.com/css2?family=Lato:wght@300;400;700&display=swap');
    
    .stApp { background-color: #FAFAF8; font-family: 'Noto Serif TC', serif !important; }
    p, div, h1, h2, h3, h4, span, label, button { color: #2C2C2C !important; }

    /* Header */
    header[data-testid="stHeader"] { background-color: transparent !important; z-index: 99999 !important; height: 60px; }
    button[data-testid="stSidebarCollapsedControl"] { background-color: rgba(255, 255, 255, 0.8) !important; border-radius: 50%; width: 40px; height: 40px; border: 1px solid rgba(0,0,0,0.1); }
    .hero-header { background: linear-gradient(rgba(0,0,0,0.3), rgba(0,0,0,0.3)), url('https://upload.wikimedia.org/wikipedia/commons/thumb/b/b2/Skyscrapers_of_Shinjuku_2009_January.jpg/1200px-Skyscrapers_of_Shinjuku_2009_January.jpg'); background-size: cover; background-position: center; padding: 40px 20px; border-radius: 0 0 20px 20px; margin: -60px -20px 20px -20px; text-align: center; color: white !important; }
    .hero-title { color: #FFFFFF !important; font-size: 2rem; font-weight: 900; letter-spacing: 2px; text-shadow: 0 2px 4px rgba(0,0,0,0.5); }
    .clock-badge { background-color: rgba(45, 52, 54, 0.9); color: #fab1a0 !important; padding: 5px 15px; border-radius: 20px; font-weight: bold; font-size: 0.9rem; display: inline-block; margin-top: 10px; border: 1px solid #fab1a0; }

    /* Tab 橫向排列 */
    div[data-baseweb="tab-list"] {
        display: flex !important;
        flex-wrap: nowrap !important;
        overflow-x: auto !important;
        gap: 8px;
        padding-bottom: 5px;
        border-bottom: 1px solid #ddd;
    }
    div[data-baseweb="tab-list"]::-webkit-scrollbar { display: none; }
    button[data-baseweb="tab"] { 
        background-color: #FFFFFF !important; border: 1px solid #E0E0E0 !important; border-radius: 50px !important; padding: 6px 16px !important; font-size: 0.9rem !important; color: #888 !important; white-space: nowrap !important; flex: 0 0 auto !important;
    }
    button[aria-selected="true"] { background-color: #A64B59 !important; color: #FFFFFF !important; border: 1px solid #A64B59 !important; }

    /* 天氣儀表板 (橫向) */
    .weather-dashboard { background-color: #FFFFFF; border-radius: 12px; border: 1px solid #e9ecef; margin-bottom: 20px; overflow: hidden; box-shadow: 0 2px 5px rgba(0,0,0,0.03); }
    .weather-main { display: flex; justify-content: space-between; align-items: center; padding: 15px 20px; background-color: #f8f9fa; border-bottom: 1px solid #eee; }
    .weather-temp-big { font-size: 2.5rem; font-family: 'Lato', sans-serif; font-weight: 300; color: #333 !important; }
    .weather-details { display: flex; justify-content: space-around; padding: 10px 0; background-color: white; border-bottom: 1px solid #f0f0f0; }
    
    .hourly-scroll { 
        display: flex !important; 
        flex-direction: row !important;
        overflow-x: auto !important; 
        white-space: nowrap !important;
        padding: 15px 10px; 
        gap: 12px; 
        background-color: white; 
    }
    .hourly-scroll::-webkit-scrollbar { display: none; }
    
    .hourly-card { 
        display: inline-block !important;
        min-width: 60px; 
        text-align: center; 
        padding: 8px 5px; 
        border-radius: 8px; 
        background-color: #fcfcfc; 
        border: 1px solid #f0f0f0; 
        flex: 0 0 auto !important;
    }
    .h-time { font-size: 0.8rem; color: #888; margin-bottom: 5px; }
    .h-icon { font-size: 1.5rem; margin-bottom: 5px; }
    .h-temp { font-weight: bold; font-size: 1rem; color: #333; }
    .h-rain { font-size: 0.75rem; margin-top: 5px; }

    /* Timeline & Cards */
    .timeline-container { position: relative; padding-left: 20px; }
    .timeline-container::before { content: ''; position: absolute; left: 85px; top: 0; bottom: 0; width: 2px; background-color: #E0E0E0; z-index: 0; }
    .timeline-block { display: flex; align-items: flex-start; margin-bottom: 30px; position: relative; }
    .timeline-time { width: 60px; text-align: right; padding-right: 15px; font-family: 'Lato', sans-serif; font-weight: bold; color: #888; font-size: 0.9rem; margin-top: 18px; flex-shrink: 0; }
    .timeline-marker { position: absolute; left: 79px; top: 24px; width: 14px; height: 14px; border-radius: 50%; background-color: #fff; border: 3px solid #ccc; z-index: 1; box-shadow: 0 0 0 3px #FAFAF8; }
    
    details.timeline-content { flex-grow: 1; margin-left: 35px; background-color: #FFFFFF; border-radius: 12px; box-shadow: 0 2px 8px rgba(0,0,0,0.05); border: 1px solid #f0f0f0; overflow: hidden; transition: all 0.2s; }
    summary { list-style: none; cursor: pointer; outline: none; }
    summary::-webkit-details-marker { display: none; }
    summary:hover { background-color: #fcfcfc; }
    .card-image { width: 100%; height: 160px; object-fit: cover; border-bottom: 1px solid #f5f5f5; display: block; }
    .card-header { padding: 12px 15px; }
    .card-title-text { font-size: 1.1rem; font-weight: 700; color: #333; }
    .card-hidden-content { padding: 15px; background-color: #fafafa; border-top: 1px solid #eee; }
    .card-desc { font-size: 0.9rem; color: #555; line-height: 1.6; margin-top: 12px; text-align: justify; }
    .card-rating { font-size: 0.85rem; color: #f39c12; font-weight: bold; background: #fff; padding: 2px 6px; border-radius: 4px; border: 1px solid #eee; }
    .card-tags { display: flex; flex-wrap: wrap; gap: 6px; margin-top: 10px; }
    .mini-tag { font-size: 0.7rem; background-color: #e9ecef; color: #666 !important; padding: 3px 8px; border-radius: 12px; }
    .footer-row { display: flex; justify-content: space-between; align-items: center; margin-top: 15px; }

    /* Transport Card (Itinerary Page) */
    .transport-container { margin-left: 100px; margin-bottom: 25px; position: relative; }
    details.transport-box { background-color: #fff; border: 2px dashed #90a4ae; border-radius: 8px; overflow: hidden; transition: all 0.3s ease; }
    summary.transport-summary { padding: 10px 15px; background-color: #eceff1; color: #455a64; font-weight: bold; font-size: 0.9rem; cursor: pointer; display: flex; align-items: center; justify-content: space-between; list-style: none; }
    .transport-content { padding: 15px; background-color: #fff; }
    .transport-option { padding: 12px 0; border-bottom: 1px solid #eee; }
    .transport-option:last-child { border-bottom: none; padding-bottom: 0; }
    .opt-badge { padding: 2px 8px; border-radius: 4px; font-size: 0.7rem; color: white; margin-right: 8px; vertical-align: middle; }
    .bg-rec { background-color: #00b894; } .bg-alt { background-color: #f1c40f; }
    .opt-name { font-weight: bold; color: #2d3436; font-size: 1rem; vertical-align: middle; }
    .opt-meta { color: #636e72; font-size: 0.85rem; margin-top: 4px; display: flex; gap: 15px; }
    .opt-note { color: #b2bec3; font-size: 0.8rem; margin-top: 4px; font-style: italic; }
    .opt-link-btn { display: inline-block; margin-top: 8px; background-color: #0984e3; color: white !important; text-decoration: none; padding: 4px 12px; border-radius: 20px; font-size: 0.75rem; transition: opacity 0.2s; }

    /* Timeline NOW */
    .timeline-now { display: flex; align-items: center; margin-bottom: 25px; position: relative; transition: all 0.3s ease; }
    .timeline-now-time { width: 60px; text-align: right; padding-right: 15px; font-weight: bold; color: #e17055; font-size: 0.9rem; }
    .timeline-now-line { flex-grow: 1; height: 2px; background: repeating-linear-gradient(to right, #e17055 0, #e17055 5px, transparent 5px, transparent 10px); margin-left: 10px; position: relative; }
    .timeline-now-badge { position: absolute; left: 0; top: -10px; background: #e17055; color: white; padding: 2px 8px; border-radius: 10px; font-size: 0.75rem; font-weight: bold; }
    .timeline-now-dot { position: absolute; left: 65px; width: 12px; height: 12px; background: #e17055; border-radius: 50%; border: 2px solid white; box-shadow: 0 0 0 2px #e17055; z-index: 2; }
    
    .marker-sightseeing { border-color: #2a9d8f; } .marker-restaurant { border-color: #e76f51; } .marker-shopping { border-color: #e9c46a; } .marker-hotel { border-color: #9b59b6; }
    
    .outfit-box { background-color: #E8F4F8; border-left: 5px solid #4a90e2; padding: 15px; margin-bottom: 20px; border-radius: 5px; font-size: 0.95rem; line-height: 1.6; color: #2c3e50; }
    
    /* Transport Page Styles */
    .trans-section-title { font-size: 1.3rem; font-weight: bold; color: #2c3e50; margin-top: 20px; margin-bottom: 10px; border-left: 5px solid #A64B59; padding-left: 10px; }
    .trans-info-box { background: white; padding: 15px; border-radius: 8px; border: 1px solid #eee; margin-bottom: 15px; box-shadow: 0 2px 4px rgba(0,0,0,0.02); }
    .trans-header { display: flex; justify-content: space-between; align-items: center; margin-bottom: 10px; }
    .trans-name { font-weight: bold; font-size: 1.1rem; color: #333; }
    .trans-tag { background: #e0f7fa; color: #006064; padding: 3px 8px; border-radius: 4px; font-size: 0.75rem; }
    .trans-details { font-size: 0.9rem; color: #555; line-height: 1.6; }
    .trans-highlight { color: #d63031; font-weight: bold; }
    .trans-btn { display: inline-block; background: #34495e; color: white !important; padding: 5px 15px; border-radius: 5px; text-decoration: none; font-size: 0.85rem; margin-top: 10px; }
    .trans-btn:hover { background: #2c3e50; }

    footer {visibility: hidden;} .block-container {padding-top: 0;}
    </style>
""", unsafe_allow_html=True)

# --- 3. 核心功能 ---

TYPE_MAP = {
    "transport": ("交通", "border-transport", "marker-transport"),
    "sightseeing": ("景點", "border-sightseeing", "marker-sightseeing"),
    "restaurant": ("餐廳", "border-restaurant", "marker-restaurant"),
    "shopping": ("購物", "border-shopping", "marker-shopping"),
    "hotel": ("飯店", "border-hotel", "marker-hotel")
}

@st.cache_data(ttl=3600)
def get_img_base64(filename):
    if not filename: return ""
    local_path = os.path.join("images", filename)
    if os.path.exists(local_path):
        try:
            with open(local_path, "rb") as img_file:
                ext = filename.split('.')[-1].lower()
                if ext == "jpg": ext = "jpeg"
                return f"data:image/{ext};base64,{base64.b64encode(img_file.read()).decode()}"
        except:
            return "https://via.placeholder.com/800x400?text=Error+Loading"
    return "https://via.placeholder.com/800x400?text=No+Local+Image"

def get_outfit_suggestion(temp, weather_code, events):
    tips = []
    if temp < 5: tips.append("❄️ **極寒**：發熱衣+厚毛衣+防風外套。")
    elif temp < 10: tips.append("🧥 **寒冷**：洋蔥式穿搭，室內暖氣強。")
    else: tips.append("🧣 **微冷**：風衣或輕羽絨。")
    if weather_code in [71, 73, 75, 77, 85, 86]: tips.append("👢 **下雪**：請穿防水防滑靴。")
    elif weather_code in [51, 53, 55, 61, 63, 65, 80, 81, 82, 95, 96, 99]: tips.append("☔ **有雨**：請帶傘。")
    return "｜".join(tips)

@st.cache_data(ttl=1800)
def get_full_weather(lat, lon):
    try:
        url = f"https://api.open-meteo.com/v1/forecast?latitude={lat}&longitude={lon}&current=temperature_2m,weather_code,apparent_temperature,relative_humidity_2m,wind_speed_10m&hourly=temperature_2m,weather_code,precipitation_probability&timezone=Asia%2FTokyo&forecast_days=2"
        response = requests.get(url, timeout=5)
        data = response.json()
        current = data["current"]
        hourly = data["hourly"]
        
        def get_icon(c):
            if c == 0: return "☀️", "晴朗"
            if c in [1, 2, 3]: return "☁️", "多雲"
            if c in [45, 48]: return "🌫️", "有霧"
            if c >= 51: return "🌧️", "雨雪"
            return "🌥️", "陰天"

        icon, desc = get_icon(current["weather_code"])
        jp_time = datetime.now(pytz.timezone('Asia/Tokyo')).strftime("%Y-%m-%dT%H:00")
        start_idx = hourly["time"].index(jp_time) if jp_time in hourly["time"] else 0
        
        forecast = []
        for i in range(start_idx, start_idx + 24):
            if i >= len(hourly["time"]): break
            h_icon, _ = get_icon(hourly["weather_code"][i])
            forecast.append({
                "time": hourly["time"][i].split("T")[1][:5],
                "temp": round(hourly["temperature_2m"][i]),
                "icon": h_icon,
                "rain": hourly["precipitation_probability"][i]
            })
        
        return {
            "current": {
                "temp": round(current["temperature_2m"]), "icon": icon, "desc": desc,
                "feels_like": round(current["apparent_temperature"]), 
                "humidity": current["relative_humidity_2m"], "wind": current["wind_speed_10m"], 
                "weather_code": current["weather_code"]
            },
            "hourly": forecast, "status": "success"
        }
    except:
        return {"status": "error"}

def show_path_map(events):
    locations = []
    popups = []
    for e in events:
        if "lat" in e and "lon" in e:
            locations.append([e["lat"], e["lon"]])
            popups.append(e["title"])
    if not locations:
        st.caption("⚠️ 此日期尚未建立地圖座標資料")
        return
    center_lat = sum([loc[0] for loc in locations]) / len(locations)
    center_lon = sum([loc[1] for loc in locations]) / len(locations)
    m = folium.Map(location=[center_lat, center_lon], zoom_start=11)
    folium.PolyLine(locations, color="#A64B59", weight=5, opacity=0.8).add_to(m)
    for i, loc in enumerate(locations):
        folium.Marker(location=loc, popup=popups[i], tooltip=f"{i+1}. {popups[i]}", icon=folium.Icon(color="blue", icon="info-sign")).add_to(m)
    st_folium(m, height=300, use_container_width=True)

# --- 4. 行程資料庫 ---
itinerary_db = {
    "1/25": {
        "full_date": "1/25 (日)", "city": "TOKYO", "lat": 35.6895, "lon": 139.6917, 
        "events": [
            {
                "time": "14:20", "title": "抵達東京成田", "type": "transport", "loc": "成田国際空港", 
                "lat": 35.7719, "lon": 140.3929, 
                "img": "day1_airport.jpg", 
                "desc": "入境後，請先至 JR 東日本旅行服務中心領取 JR PASS，並劃位前往長野的新幹線。", 
                "tags": ["入境", "JR PASS"], "rating": ""
            },
            {
                "time": "18:00", "title": "長野大都會飯店 (Check-in)", "type": "hotel", "loc": "長野駅直結", 
                "lat": 36.64308, "lon": 138.18685, 
                "img": "day1_hotel_nagano.jpg", 
                "desc": "【已預訂】標準雙床房 (Standard Twin)。價格: ¥67,140 (2晚)。位於 JR 長野站直結，交通極度便利。", 
                "tags": ["Booking.com", "車站直結"], "rating": "4.2 ⭐",
                "transport_options": [
                    {
                        "type": "rec", "name": "最快：N'EX + 北陸新幹線",
                        "route": "成田機場 ⮕ 東京站 ⮕ 長野站",
                        "time": "約 3 小時", "price": "使用 JR PASS (免費)",
                        "link": "https://www.jreast.co.jp/multi/zh-CHT/nex/",
                        "note": "N'EX直達東京站(約1hr) → 轉乘新幹線 Kagayaki (約1.5hr)"
                    },
                    {
                        "type": "alt", "name": "替代：Skyliner + 上野轉乘",
                        "route": "成田機場 ⮕ 京成上野/上野 ⮕ 長野站",
                        "time": "約 2.5 - 3 小時", "price": "Skyliner 需自費 ¥2570",
                        "link": "https://www.keisei.co.jp/keisei/tetudou/skyliner/tc/",
                        "note": "Skyliner 到上野只要 40 分，適合趕時間的人，但需自費前段。"
                    }
                ]
            }
        ]
    },
    "1/26": {
        "full_date": "1/26 (一)", "city": "NAGANO", "lat": 36.6486, "lon": 138.1947, 
        "events": [
            {
                "time": "09:00", "title": "戶隱神社 (中社)", "type": "sightseeing", "loc": "戸隠神社中社", 
                "lat": 36.7428, "lon": 138.0853, 
                "img": "day2_togakushi.jpg", 
                "desc": "參拜樹齡超過 800 年的三本杉，感受能量景點的莊嚴氣氛。", "tags": ["能量景點"], "rating": "4.5 ⭐",
                "transport_options": [
                    {
                        "type": "rec", "name": "巴士：Alpico 交通 70 號",
                        "route": "長野站 (善光寺口) 7號乘車處 ⮕ 戶隱中社",
                        "time": "約 65 分鐘", "price": "¥1,350 (單程)",
                        "link": "https://www.alpico.co.jp/tc/timetable/nagano/r-togakushi/",
                        "note": "冬季班次較少 (約每小時一班)，建議搭乘 8:30 或 9:30 的班次。"
                    }
                ]
            },
            {
                "time": "12:00", "title": "うずら家蕎麥麵", "type": "restaurant", "loc": "うずら家", 
                "lat": 36.7415, "lon": 138.0840, 
                "img": "day2_soba.jpg", 
                "desc": "戶隱必吃排隊名店！推薦「天ざる」天婦羅蕎麥麵。", "tags": ["排隊名店"], "rating": "4.3 ⭐",
                "transport_options": [
                    {
                        "type": "rec", "name": "步行",
                        "route": "戶隱神社中社鳥居旁",
                        "time": "1 分鐘", "price": "免費",
                        "link": "",
                        "note": "就在神社旁邊，非常方便。"
                    }
                ]
            }
        ]
    },
    "1/27": {
        "full_date": "1/27 (二)", "city": "KANAZAWA", "lat": 36.5613, "lon": 136.6562, 
        "events": [
            {
                "time": "10:00", "title": "富山環河公園", "type": "sightseeing", "loc": "富岩運河環水公園", 
                "lat": 36.7086, "lon": 137.2122, 
                "img": "day3_kansui_park.jpg", 
                "desc": "擁有「世界最美星巴克」的美譽，運河景色優美。", "tags": ["最美星巴克"], "rating": "4.6 ⭐",
                "transport_options": [
                    {
                        "type": "rec", "name": "JR + 步行",
                        "route": "長野站 ⮕ 富山站 ⮕ 環水公園",
                        "time": "約 1.5 小時", "price": "使用 JR PASS",
                        "link": "https://www.kansui-park.jp/",
                        "note": "新幹線 Kagayaki (50分) 到富山，出北口步行 15 分鐘即達。"
                    }
                ]
            },
            {
                "time": "18:00", "title": "もりもり壽司", "type": "restaurant", "loc": "金沢駅前店", 
                "lat": 36.5786, "lon": 136.6478, 
                "img": "day3_sushi.jpg", 
                "desc": "位於金澤車站 Forus 百貨 6 樓。北陸海鮮必吃，記得先抽號碼牌。", "tags": ["迴轉壽司"], "rating": "3.8 ⭐",
                "transport_options": [
                    {
                        "type": "rec", "name": "北陸新幹線",
                        "route": "富山站 ⮕ 金澤站",
                        "time": "約 23 分鐘", "price": "使用 JR PASS",
                        "link": "https://www.westjr.co.jp/global/tc/",
                        "note": "班次非常多 (Tsurugi / Hakutaka / Kagayaki 皆可搭)。"
                    }
                ]
            },
            {
                "time": "20:00", "title": "金澤日航酒店 (Check-in)", "type": "hotel", "loc": "金沢駅前", 
                "lat": 36.5765, "lon": 136.6492, 
                "img": "day3_hotel_nikko.jpg", 
                "desc": "【已預訂】高樓層舒適雙床房。價格: ¥149,328 (4晚)。", "tags": ["Booking.com", "地標飯店"], "rating": "4.6 ⭐",
                "transport_options": [
                    {
                        "type": "rec", "name": "步行",
                        "route": "金澤站東口 ⮕ 飯店",
                        "time": "3 分鐘", "price": "免費",
                        "link": "https://www.hnkanazawa.jp/",
                        "note": "車站正對面最高的建築物，有地下通道直結。"
                    }
                ]
            }
        ]
    },
    "1/28": {
        "full_date": "1/28 (三)", "city": "TAKAYAMA", "lat": 36.1408, "lon": 137.2519, 
        "events": [
            {
                "time": "13:30", "title": "高山老街", "type": "sightseeing", "loc": "飛騨高山 古い町並", 
                "lat": 36.1408, "lon": 137.2590, 
                "img": "day4_old_town.jpg", 
                "desc": "漫步江戶風情街道，品嚐飛驒牛握壽司。", "tags": ["飛驒牛", "小京都"], "rating": "4.4 ⭐",
                "transport_options": [
                    {
                        "type": "rec", "name": "濃飛高速巴士",
                        "route": "金澤站前 ⮕ 高山濃飛巴士中心",
                        "time": "2 小時 15 分", "price": "¥4,000 (需預約)",
                        "link": "https://www.nouhibus.co.jp/highwaybus/kanazawa/",
                        "note": "全車指定席，一定要先上網預約！JR PASS 不能用。"
                    },
                    {
                        "type": "alt", "name": "JR 特急 (較繞路)",
                        "route": "金澤 ⮕ 富山 ⮕ 高山",
                        "time": "約 2.5 小時", "price": "JR PASS 需補票",
                        "link": "",
                        "note": "需搭新幹線回富山，轉乘特急 Hida (班次少)。"
                    }
                ]
            }
        ]
    },
    "1/29": {
        "full_date": "1/29 (四)", "city": "SHIRAKAWA", "lat": 36.2598, "lon": 136.9066, 
        "events": [
            {
                "time": "12:25", "title": "白川鄉合掌村", "type": "sightseeing", "loc": "白川郷", 
                "lat": 36.2543, "lon": 136.9066, 
                "img": "day5_shirakawa.jpg", 
                "desc": "世界遺產童話雪景。建議前往展望台俯瞰全景。", "tags": ["世界遺產"], "rating": "4.7 ⭐",
                "transport_options": [
                    {
                        "type": "rec", "name": "北陸鐵道巴士",
                        "route": "金澤站前 ⮕ 白川鄉巴士總站",
                        "time": "1 小時 15 分", "price": "¥2,600 (需預約)",
                        "link": "http://www.hokutetsu.co.jp/highway-bus/takayama",
                        "note": "非常熱門，開放預約時 (通常一個月前) 建議立刻搶票。"
                    }
                ]
            }
        ]
    },
    "1/30": {
        "full_date": "1/30 (五)", "city": "KANAZAWA", "lat": 36.5613, "lon": 136.6562, 
        "events": [
            {
                "time": "10:00", "title": "東茶屋街", "type": "sightseeing", "loc": "ひがし茶屋街", 
                "lat": 36.5726, "lon": 136.6666, 
                "img": "day6_chaya.jpg", 
                "desc": "古色古香的茶屋街。推薦品嚐箔一的金箔霜淇淋。", "tags": ["金箔", "下午茶"], "rating": "4.3 ⭐",
                "transport_options": [
                    {
                        "type": "rec", "name": "城下町金澤周遊巴士",
                        "route": "金澤站東口 7號乘車處 ⮕ 橋場町",
                        "time": "約 15 分鐘", "price": "¥200",
                        "link": "http://www.hokutetsu.co.jp/tourism-bus/castle-town",
                        "note": "搭乘 LL (左回) 或 RL (右回) 皆可抵達。"
                    }
                ]
            },
            {
                "time": "14:00", "title": "21世紀美術館", "type": "sightseeing", "loc": "金沢21世紀美術館", 
                "lat": 36.5608, "lon": 136.6582, 
                "img": "day6_museum.jpg", 
                "desc": "必看《游泳池》裝置藝術。館內設計現代開放。", "tags": ["現代藝術"], "rating": "4.4 ⭐",
                "transport_options": [
                    {
                        "type": "rec", "name": "周遊巴士 / 步行",
                        "route": "東茶屋街 ⮕ 廣坂・21世紀美術館",
                        "time": "約 15 分鐘", "price": "¥200 / 免費",
                        "link": "",
                        "note": "距離不算太遠，天氣好可以慢慢散步過去 (約 20 分鐘)。"
                    }
                ]
            }
        ]
    },
    "1/31": {
        "full_date": "1/31 (六)", "city": "OSAKA", "lat": 34.6937, "lon": 135.5023, 
        "events": [
            {
                "time": "17:00", "title": "大阪格蘭比亞飯店 (Check-in)", "type": "hotel", "loc": "大阪駅直結", 
                "lat": 34.70176, "lon": 135.4962, 
                "img": "day6_hotel_granvia.jpg", 
                "desc": "【已預訂】雙床房。價格: ¥296,730 (5晚)。位於 JR 大阪站樓上，交通極度便利。", "tags": ["Booking.com", "大阪駅"], "rating": "4.3 ⭐",
                "transport_options": [
                    {
                        "type": "rec", "name": "雷鳥號 + 新幹線",
                        "route": "金澤站 ⮕ 敦賀(轉乘) ⮕ 大阪站",
                        "time": "約 2 小時 40 分", "price": "使用 JR PASS",
                        "link": "https://www.westjr.co.jp/global/tc/",
                        "note": "因北陸新幹線延伸，需在敦賀站轉乘一次。敦賀站轉乘設計很順暢，不用擔心。"
                    }
                ]
            },
            {
                "time": "19:45", "title": "LA BODEGA", "type": "restaurant", "loc": "Grand Front Osaka", 
                "lat": 34.7039, "lon": 135.4947, 
                "img": "day6_paella.jpg", 
                "desc": "位於 Grand Front 南館。西班牙海鮮烤飯 (Paella)。", "tags": ["西班牙料理"], "rating": "4.0 ⭐",
                "transport_options": [
                    {
                        "type": "rec", "name": "步行",
                        "route": "大阪站 ⮕ Grand Front 南館",
                        "time": "5 分鐘", "price": "免費",
                        "link": "",
                        "note": "飯店有聯通橋直達 Grand Front。"
                    }
                ]
            }
        ]
    },
    "2/1": {
        "full_date": "2/1 (日)", "city": "OSAKA", "lat": 34.6937, "lon": 135.5023, 
        "events": [
            {
                "time": "10:00", "title": "KITTE 大阪", "type": "shopping", "loc": "KITTE大阪", 
                "lat": 34.7013, "lon": 135.4937, 
                "img": "day7_kitte.jpg", 
                "desc": "舊郵局改建新地標。推薦 ANTICO CAFFÈ。", "tags": ["新開幕"], "rating": "4.1 ⭐",
                "transport_options": [
                    {
                        "type": "rec", "name": "步行",
                        "route": "大阪站 ⮕ KITTE (西口)",
                        "time": "3 分鐘", "price": "免費",
                        "link": "https://osaka.jp-kitte.jp/",
                        "note": "經由地下通道或西口天橋直達。"
                    }
                ]
            },
            {
                "time": "15:00", "title": "Cacaotier Gokan", "type": "restaurant", "loc": "高麗橋", 
                "lat": 34.6907, "lon": 135.5074, 
                "img": "day7_gokan.jpg", 
                "desc": "北濱 Gokan 的巧克力專賣店，享受貴婦下午茶。", "tags": ["巧克力"], "rating": "4.5 ⭐",
                "transport_options": [
                    {
                        "type": "rec", "name": "大阪地鐵",
                        "route": "西梅田/肥後橋 ⮕ 淀屋橋",
                        "time": "約 15 分鐘", "price": "¥190",
                        "link": "https://subway.osakametro.co.jp/tcn/",
                        "note": "搭乘四橋線或御堂筋線皆可，出站後步行約 5 分鐘。"
                    },
                    {
                        "type": "alt", "name": "計程車",
                        "route": "KITTE ⮕ 高麗橋",
                        "time": "約 10 分鐘", "price": "約 ¥1200",
                        "link": "",
                        "note": "如果手提戰利品太多，建議直接搭車。"
                    }
                ]
            }
        ]
    },
    "2/2": {
        "full_date": "2/2 (一)", "city": "OSAKA", "lat": 34.6937, "lon": 135.5023, 
        "events": [
            {
                "time": "17:00", "title": "梅田天空大廈", "type": "sightseeing", "loc": "梅田スカイビル", 
                "lat": 34.7053, "lon": 135.4897, 
                "img": "day8_sky_building.jpg", 
                "desc": "空中庭園展望台，360 度俯瞰大阪絕美夜景。", "tags": ["百萬夜景"], "rating": "4.4 ⭐",
                "transport_options": [
                    {
                        "type": "rec", "name": "步行 (地下人行道)",
                        "route": "大阪站/Grand Front ⮕ 梅田藍天大廈",
                        "time": "約 15 分鐘", "price": "免費",
                        "link": "https://www.skybldg.co.jp/tw/",
                        "note": "需穿過一條長長的地下人行道，跟著人潮走即可。"
                    }
                ]
            }
        ]
    },
    "2/3": {
        "full_date": "2/3 (二)", "city": "OSAKA", "lat": 34.6937, "lon": 135.5023, 
        "events": [
            {
                "time": "10:00", "title": "心齋橋/道頓堀", "type": "shopping", "loc": "道頓堀グリコサイン", 
                "lat": 34.6691, "lon": 135.5008, 
                "img": "day9_dotonbori.jpg", 
                "desc": "與跑跑人合照，藥妝採購，品嚐章魚燒。", "tags": ["地標"], "rating": "",
                "transport_options": [
                    {
                        "type": "rec", "name": "大阪地鐵 御堂筋線",
                        "route": "梅田站 ⮕ 難波站/心齋橋站",
                        "time": "約 10 分鐘", "price": "¥240",
                        "link": "",
                        "note": "班次極多，非常方便。"
                    }
                ]
            }
        ]
    },
    "2/4": {
        "full_date": "2/4 (三)", "city": "OSAKA", "lat": 34.6937, "lon": 135.5023, 
        "events": [
            {
                "time": "14:00", "title": "大丸梅田店", "type": "shopping", "loc": "大丸梅田店", 
                "lat": 34.7019, "lon": 135.4950, 
                "img": "day10_daimaru.jpg", 
                "desc": "最後採購伴手禮。推薦 551 蓬萊肉包。", "tags": ["伴手禮"], "rating": "",
                "transport_options": [
                    {
                        "type": "rec", "name": "步行 (就在飯店旁)",
                        "route": "大阪格蘭比亞飯店 ⮕ 大丸梅田",
                        "time": "1 分鐘", "price": "免費",
                        "link": "https://www.daimaru.co.jp/umedamise/",
                        "note": "都在大阪車站大樓內，下樓就到。"
                    }
                ]
            }
        ]
    },
    "2/5": {
        "full_date": "2/5 (四)", "city": "HOME", "lat": 25.0797, "lon": 121.2342, 
        "events": [
            {
                "time": "13:10", "title": "關西機場返台", "type": "transport", "loc": "関西国際空港", 
                "lat": 34.4306, "lon": 135.2303, 
                "img": "day11_kansai_airport.jpg", 
                "desc": "搭乘中華航空 CI 157 班機返回台北。", "tags": ["平安回家"], "rating": "",
                "transport_options": [
                    {
                        "type": "rec", "name": "JR 關空快速 / Haruka",
                        "route": "大阪站 ⮕ 關西機場",
                        "time": "約 65 分鐘 (關空快速)", "price": "¥1,210",
                        "link": "https://www.westjr.co.jp/global/tc/timetable/",
                        "note": "關空快速不用預約，直接刷卡進站即可。若搭 Haruka 需至新大阪或天王寺轉乘(或特定班次)。"
                    },
                    {
                        "type": "alt", "name": "利木津巴士",
                        "route": "新阪急酒店前 ⮕ 關西機場",
                        "time": "約 60-70 分鐘", "price": "¥1,800",
                        "link": "https://www.kate.co.jp/tcn/",
                        "note": "不用搬行李上下電車，在飯店附近的新阪急酒店上車。"
                    }
                ]
            }
        ]
    }
}

# --- 5. 頁面渲染邏輯 (HTML版) ---

def render_transport_card(options):
    if not options: return
    
    html_start = textwrap.dedent(f"""
    <div class="transport-container">
        <details class="transport-box">
            <summary class="transport-summary">
                <span>🚍 交通移動建議 ({len(options)} 方案)</span>
                <span style="font-size: 0.8rem; color: #666;">▼</span>
            </summary>
            <div class="transport-content">
    """)
    
    html_body = ""
    for opt in options:
        badge_class = "bg-rec" if opt['type'] == 'rec' else "bg-alt"
        badge_text = "推薦" if opt['type'] == 'rec' else "替代"
        
        link_html = ""
        if opt.get('link'):
            link_html = f'<a href="{opt["link"]}" target="_blank" class="opt-link-btn">🔗 官方資訊 / 訂票</a>'
            
        html_body += textwrap.dedent(f"""
            <div class="transport-option">
                <div class="opt-name"><span class="opt-badge {badge_class}">{badge_text}</span>{opt['name']}</div>
                <div class="opt-meta">
                    <span>📍 {opt['route']}</span>
                </div>
                <div class="opt-meta">
                    <span>⏱️ {opt['time']}</span>
                    <span>💰 {opt['price']}</span>
                </div>
                <div class="opt-note">💡 {opt['note']}</div>
                {link_html}
            </div>
        """)
        
    html_end = textwrap.dedent("""
            </div>
        </details>
    </div>
    """)
    
    st.markdown(html_start + html_body + html_end, unsafe_allow_html=True)

def show_itinerary():
    with st.sidebar.expander("⏳ 時光機", expanded=True):
        enable_sim = st.toggle("模擬時間", value=False)
        if enable_sim:
            sim_hour = st.slider("時", 0, 23, 14)
            sim_min = st.slider("分", 0, 59, 0, step=15)
            current_time = datetime.now(pytz.timezone('Asia/Tokyo')).replace(hour=sim_hour, minute=sim_min)
            time_display = f"🔴 {current_time.strftime('%H:%M')}"
        else:
            current_time = datetime.now(pytz.timezone('Asia/Tokyo'))
            time_display = f"🟢 {current_time.strftime('%H:%M')}"

    st.markdown(f"""<div class="hero-header"><h1 class="hero-title">JAPAN 2026</h1><div class="hero-subtitle">WINTER TRIP / HOKURIKU & OSAKA</div><div class="clock-badge">{time_display}</div></div>""", unsafe_allow_html=True)

    days = list(itinerary_db.keys())
    tabs = st.tabs(days)

    def render_content(day_key):
        day_data = itinerary_db[day_key]
        
        w_data = get_full_weather(day_data['lat'], day_data['lon'])
        if w_data['status'] == 'success':
            curr = w_data['current']
            hourly_items = "".join([f'<div class="hourly-card"><div class="h-time">{h["time"]}</div><div class="h-icon">{h["icon"]}</div><div class="h-temp">{h["temp"]}°</div><div class="h-rain" style="color:{"#42a5f5" if h["rain"] < 30 else "#e74c3c"}">💧{h["rain"]}%</div></div>' for h in w_data['hourly']])
            
            dashboard_html = f"""<div class="weather-dashboard"><div class="weather-main"><div><div style="font-size:1.3rem; font-weight:bold; color:#333;">{day_data['city']} <span style="background-color:#4CAF50; color:white; font-size:0.7rem; padding:2px 5px; border-radius:3px; vertical-align:middle;">LIVE</span></div><div style="color:#666; font-size:0.9rem;">{curr['desc']}</div></div><div class="weather-temp-big">{curr['icon']} {curr['temp']}°</div></div><div class="weather-details"><div class="detail-item"><span>體感</span> <span style="font-weight:bold;">{curr['feels_like']}°</span></div><div class="detail-item"><span>濕度</span> <span style="font-weight:bold;">💧 {curr['humidity']}%</span></div><div class="detail-item"><span>風速</span> <span style="font-weight:bold;">🌬️ {curr['wind']}</span></div></div><div class="hourly-scroll">{hourly_items}</div></div>"""
            
            st.markdown(dashboard_html, unsafe_allow_html=True)
            
            outfit = get_outfit_suggestion(curr['temp'], curr['weather_code'], day_data['events'])
            st.markdown(f"""<div class="outfit-box"><div style="font-weight:bold;">🧣 穿搭建議</div>{outfit}</div>""", unsafe_allow_html=True)

        with st.expander("🗺️ 查看移動軌跡", expanded=False):
            show_path_map(day_data['events'])

        st.markdown('<div class="timeline-container">', unsafe_allow_html=True)

        now_marker_inserted = False
        
        for event in day_data["events"]:
            if enable_sim or True:
                e_h, e_m = map(int, event['time'].split(':'))
                if not now_marker_inserted and (current_time.hour * 60 + current_time.minute) < (e_h * 60 + e_m):
                    st.markdown(f"""<div class="timeline-now"><div class="timeline-now-dot"></div><div class="timeline-now-time">{current_time.strftime('%H:%M')}</div><div class="timeline-now-line"><div class="timeline-now-badge">⚡ 現在位置</div></div></div>""", unsafe_allow_html=True)
                    now_marker_inserted = True

            if "transport_options" in event:
                render_transport_card(event["transport_options"])

            t_type = event.get('type', 'sightseeing')
            label, border_class, marker_class = TYPE_MAP.get(t_type, TYPE_MAP['sightseeing'])
            
            img_b64 = get_img_base64(event.get("img", ""))
            img_html = f'<img src="{img_b64}" class="card-image">' if event.get("img") else ""
            
            tags_html = "".join([f'<span class="mini-tag">#{tag}</span>' for tag in event.get("tags", [])])
            rating_html = f'<div class="card-rating">{event["rating"]}</div>' if event.get("rating") else ""
            
            card_html = f"""<div class="timeline-block"><div class="timeline-time">{event['time']}</div><div class="timeline-marker {marker_class}"></div><details class="timeline-content {border_class}" open><summary>{img_html}<div class="card-header"><div class="card-title-row"><div class="card-title-text">{event['title']}</div><div class="expand-icon">▼</div></div><div style="font-size: 0.85rem; color:#888;">📍 {event['loc']}</div></div></summary><div class="card-hidden-content">{rating_html}<div class="card-desc">{event['desc']}</div><div class="footer-row"><div class="card-tags">{tags_html}</div></div></div></details></div>"""
            st.markdown(card_html, unsafe_allow_html=True)
        
        if not now_marker_inserted:
             st.markdown(f"""<div class="timeline-now"><div class="timeline-now-dot"></div><div class="timeline-now-time">{current_time.strftime('%H:%M')}</div><div class="timeline-now-line"><div class="timeline-now-badge">💤 今日行程結束</div></div></div>""", unsafe_allow_html=True)

        st.markdown('</div>', unsafe_allow_html=True)

    for i, tab in enumerate(tabs):
        with tab:
            render_content(days[i])

def show_transport():
    st.markdown("""<div class="hero-header"><h1 class="hero-title">交通攻略</h1><div class="hero-subtitle">TRANSPORTATION GUIDE</div></div>""", unsafe_allow_html=True)
    
    # 建立交通資訊卡片的函式
    def transport_card(title, name, route, cost, tips, link):
        return f"""
        <div class="trans-info-box">
            <div class="trans-header">
                <div class="trans-name">{name}</div>
                <div class="trans-tag">{title}</div>
            </div>
            <div class="trans-details">
                <div>📍 <b>路線：</b>{route}</div>
                <div>💰 <b>預估票價：</b>{cost}</div>
                <div class="trans-highlight">💡 {tips}</div>
            </div>
            <a href="{link}" target="_blank" class="trans-btn">🔗 官方時刻表 / 訂票</a>
        </div>
        """

    # 第一區：機場交通
    st.markdown('<div class="trans-section-title">✈️ 機場往返</div>', unsafe_allow_html=True)
    st.markdown(transport_card("成田機場 → 東京", "N'EX 成田特快", "成田機場 ⇌ 東京車站", "免費 (使用 JR PASS)", "全車指定席，入境後請至 JR 服務中心劃位。", "https://www.jreast.co.jp/multi/zh-CHT/nex/"), unsafe_allow_html=True)
    st.markdown(transport_card("關西機場交通", "JR 關空快速 / Haruka", "大阪站 ⇌ 關西機場", "¥1,210 (關空快速)", "住大阪車站附近搭關空快速最方便，免轉乘。", "https://www.westjr.co.jp/global/tc/timetable/"), unsafe_allow_html=True)

    # 第二區：長程移動
    st.markdown('<div class="trans-section-title">🚄 新幹線與特急</div>', unsafe_allow_html=True)
    st.markdown(transport_card("北陸新幹線", "Kagayaki / Hakutaka", "東京 ⇌ 長野 ⇌ 金澤", "免費 (使用 JR PASS)", "Kagayaki 為全車指定席，需先劃位。Hakutaka 有自由席。", "https://www.jreast.co.jp/multi/zh-CHT/"), unsafe_allow_html=True)
    st.markdown(transport_card("特急雷鳥號", "Thunderbird", "敦賀 ⇌ 大阪", "免費 (使用 JR PASS)", "金澤往大阪需在「敦賀站」轉乘一次 (新幹線轉特急)。", "https://www.westjr.co.jp/global/tc/"), unsafe_allow_html=True)

    # 第三區：巴士與其他
    st.markdown('<div class="trans-section-title">🚌 觀光巴士</div>', unsafe_allow_html=True)
    st.markdown(transport_card("戶隱神社巴士", "Alpico 交通 70 號", "長野站 (7號乘車處) ⇌ 戶隱中社", "¥1,350 (單程)", "冬季班次較少 (約一小時一班)，請務必確認回程時間。", "https://www.alpico.co.jp/tc/timetable/nagano/r-togakushi/"), unsafe_allow_html=True)
    st.markdown(transport_card("白川鄉巴士", "濃飛 / 北陸鐵道巴士", "金澤站 ⇌ 白川鄉 ⇌ 高山", "¥2,600 ~ ¥4,000", "⚠️ 全預約制！非常熱門，開放預約時請立刻搶票。", "https://www.nouhibus.co.jp/highwaybus/"), unsafe_allow_html=True)
    st.markdown(transport_card("金澤市區", "城下町周遊巴士", "金澤站 ⇌ 茶屋街 ⇌ 美術館", "¥200 (單次)", "分左回 (LL) 與右回 (RL)，不管搭哪個都會到。", "http://www.hokutetsu.co.jp/tourism-bus/castle-town"), unsafe_allow_html=True)

# --- 7. 主程式 ---
def main():
    st.sidebar.title("導航")
    page = st.sidebar.radio("前往", ["📅 行程", "🚄 交通攻略"])
    if page == "📅 行程": show_itinerary()
    else: show_transport()

if __name__ == "__main__":
    main()