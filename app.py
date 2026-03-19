import streamlit as st
import requests
from datetime import datetime, timedelta

# ── Page config ────────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Weather Dashboard",
    page_icon="🌤️",
    layout="wide",
)

# ── Custom CSS ─────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Syne:wght@400;600;800&family=DM+Sans:wght@300;400;500&display=swap');

:root {
    --sky: #0f172a;
    --card: #1e293b;
    --accent: #38bdf8;
    --warm: #fb923c;
    --text: #f1f5f9;
    --muted: #94a3b8;
    --glass: rgba(255,255,255,0.05);
    --border: rgba(255,255,255,0.08);
}

html, body, [class*="css"] {
    font-family: 'DM Sans', sans-serif;
    background-color: var(--sky) !important;
    color: var(--text) !important;
}

/* Hide Streamlit chrome */
#MainMenu, footer, header { visibility: hidden; }
.block-container { padding: 2rem 3rem !important; max-width: 1200px; }

h1, h2, h3 {
    font-family: 'Syne', sans-serif !important;
    color: var(--text) !important;
}

/* Hero title */
.hero-title {
    font-family: 'Syne', sans-serif;
    font-size: 3rem;
    font-weight: 800;
    background: linear-gradient(135deg, #38bdf8, #818cf8);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    margin-bottom: 0.2rem;
}
.hero-sub {
    color: var(--muted);
    font-size: 1rem;
    margin-bottom: 2rem;
}

/* Search bar */
.stTextInput > div > div > input {
    background: var(--card) !important;
    border: 1.5px solid var(--border) !important;
    border-radius: 14px !important;
    color: var(--text) !important;
    padding: 0.75rem 1rem !important;
    font-family: 'DM Sans', sans-serif !important;
    font-size: 1rem !important;
}
.stTextInput > div > div > input:focus {
    border-color: var(--accent) !important;
    box-shadow: 0 0 0 3px rgba(56,189,248,0.15) !important;
}

/* Button */
.stButton > button {
    background: linear-gradient(135deg, #38bdf8, #818cf8) !important;
    color: #0f172a !important;
    border: none !important;
    border-radius: 14px !important;
    font-family: 'Syne', sans-serif !important;
    font-weight: 700 !important;
    font-size: 1rem !important;
    padding: 0.6rem 2rem !important;
    transition: transform 0.15s ease, box-shadow 0.15s ease !important;
}
.stButton > button:hover {
    transform: translateY(-2px) !important;
    box-shadow: 0 8px 25px rgba(56,189,248,0.35) !important;
}

/* Cards */
.weather-card {
    background: var(--card);
    border: 1px solid var(--border);
    border-radius: 20px;
    padding: 1.5rem;
    text-align: center;
    transition: transform 0.2s ease;
}
.weather-card:hover { transform: translateY(-4px); }

.main-card {
    background: linear-gradient(135deg, #1e293b 0%, #0f2340 100%);
    border: 1px solid rgba(56,189,248,0.2);
    border-radius: 24px;
    padding: 2.5rem;
    text-align: center;
}
.temp-big {
    font-family: 'Syne', sans-serif;
    font-size: 5rem;
    font-weight: 800;
    background: linear-gradient(135deg, #38bdf8, #e0f2fe);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    line-height: 1;
}
.city-name {
    font-family: 'Syne', sans-serif;
    font-size: 1.6rem;
    font-weight: 600;
    color: var(--text);
}
.weather-desc {
    color: var(--muted);
    font-size: 1rem;
    margin-top: 0.3rem;
}
.stat-label {
    color: var(--muted);
    font-size: 0.75rem;
    text-transform: uppercase;
    letter-spacing: 1px;
    margin-bottom: 0.3rem;
}
.stat-value {
    font-family: 'Syne', sans-serif;
    font-size: 1.4rem;
    font-weight: 700;
    color: var(--accent);
}
.forecast-day {
    font-family: 'Syne', sans-serif;
    font-size: 0.85rem;
    font-weight: 600;
    color: var(--muted);
    margin-bottom: 0.4rem;
}
.forecast-temp {
    font-family: 'Syne', sans-serif;
    font-size: 1.3rem;
    font-weight: 700;
    color: var(--text);
}
.forecast-icon {
    font-size: 2rem;
    margin: 0.4rem 0;
}
.tag {
    display: inline-block;
    background: rgba(56,189,248,0.12);
    color: var(--accent);
    border-radius: 20px;
    padding: 0.2rem 0.8rem;
    font-size: 0.78rem;
    font-weight: 500;
    margin-top: 0.5rem;
}
.section-title {
    font-family: 'Syne', sans-serif;
    font-size: 1rem;
    font-weight: 600;
    color: var(--muted);
    text-transform: uppercase;
    letter-spacing: 2px;
    margin: 2rem 0 1rem;
}
.error-box {
    background: rgba(239,68,68,0.1);
    border: 1px solid rgba(239,68,68,0.3);
    border-radius: 14px;
    padding: 1rem 1.5rem;
    color: #fca5a5;
    text-align: center;
}
</style>
""", unsafe_allow_html=True)


# ── Helpers ────────────────────────────────────────────────────────────────────

WMO_CODES = {
    0: ("Clear Sky", "☀️"), 1: ("Mainly Clear", "🌤️"), 2: ("Partly Cloudy", "⛅"),
    3: ("Overcast", "☁️"), 45: ("Foggy", "🌫️"), 48: ("Icy Fog", "🌫️"),
    51: ("Light Drizzle", "🌦️"), 53: ("Drizzle", "🌦️"), 55: ("Heavy Drizzle", "🌧️"),
    61: ("Light Rain", "🌧️"), 63: ("Rain", "🌧️"), 65: ("Heavy Rain", "🌧️"),
    71: ("Light Snow", "🌨️"), 73: ("Snow", "❄️"), 75: ("Heavy Snow", "❄️"),
    80: ("Rain Showers", "🌦️"), 81: ("Showers", "🌧️"), 82: ("Heavy Showers", "⛈️"),
    95: ("Thunderstorm", "⛈️"), 96: ("Thunderstorm+Hail", "⛈️"), 99: ("Thunderstorm+Hail", "⛈️"),
}

def wmo(code):
    return WMO_CODES.get(code, ("Unknown", "🌡️"))

@st.cache_data(ttl=600)
def geocode(city):
    url = f"https://geocoding-api.open-meteo.com/v1/search?name={city}&count=1&language=en&format=json"
    r = requests.get(url, timeout=8)
    data = r.json()
    if "results" not in data or not data["results"]:
        return None
    loc = data["results"][0]
    return {
        "name": loc["name"],
        "country": loc.get("country", ""),
        "lat": loc["latitude"],
        "lon": loc["longitude"],
        "timezone": loc.get("timezone", "auto"),
    }

@st.cache_data(ttl=600)
def get_weather(lat, lon, tz):
    url = (
        f"https://api.open-meteo.com/v1/forecast?"
        f"latitude={lat}&longitude={lon}&timezone={tz}"
        f"&current=temperature_2m,relative_humidity_2m,apparent_temperature,"
        f"wind_speed_10m,wind_direction_10m,weather_code,surface_pressure,uv_index"
        f"&daily=temperature_2m_max,temperature_2m_min,weather_code,precipitation_sum,sunrise,sunset"
        f"&forecast_days=7"
    )
    r = requests.get(url, timeout=8)
    return r.json()

def wind_dir(deg):
    dirs = ["N","NE","E","SE","S","SW","W","NW"]
    return dirs[round(deg / 45) % 8]

def uv_label(uv):
    if uv < 3: return "Low", "#4ade80"
    if uv < 6: return "Moderate", "#facc15"
    if uv < 8: return "High", "#fb923c"
    return "Very High", "#f87171"


# ── UI ─────────────────────────────────────────────────────────────────────────

st.markdown('<div class="hero-title">🌤️ Weather Dashboard</div>', unsafe_allow_html=True)
st.markdown('<div class="hero-sub">Real-time weather powered by Open-Meteo · No API key required</div>', unsafe_allow_html=True)

col_input, col_btn = st.columns([4, 1])
with col_input:
    city_input = st.text_input("", placeholder="Search any city — e.g. Tokyo, Paris, Chennai…", label_visibility="collapsed")
with col_btn:
    search = st.button("Search →")

# Default city
city_query = city_input.strip() if city_input.strip() else "Chennai"

if search or city_query:
    loc = geocode(city_query)
    if not loc:
        st.markdown('<div class="error-box">⚠️ City not found. Please try a different name.</div>', unsafe_allow_html=True)
        st.stop()

    data = get_weather(loc["lat"], loc["lon"], loc["timezone"])
    cur = data["current"]
    daily = data["daily"]

    desc, icon = wmo(cur["weather_code"])
    uv_text, uv_color = uv_label(cur.get("uv_index", 0))

    # ── Main card ──────────────────────────────────────────────────────────────
    st.markdown(f"""
    <div class="main-card">
        <div style="font-size:4rem">{icon}</div>
        <div class="temp-big">{cur['temperature_2m']:.0f}°C</div>
        <div class="city-name">{loc['name']}, {loc['country']}</div>
        <div class="weather-desc">{desc} &nbsp;·&nbsp; Feels like {cur['apparent_temperature']:.0f}°C</div>
        <div class="tag">🕒 {datetime.now().strftime('%a, %d %b %Y · %H:%M')}</div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown('<div class="section-title">Current Conditions</div>', unsafe_allow_html=True)

    # ── Stats row ──────────────────────────────────────────────────────────────
    c1, c2, c3, c4 = st.columns(4)
    stats = [
        (c1, "💧 Humidity", f"{cur['relative_humidity_2m']}%"),
        (c2, "💨 Wind", f"{cur['wind_speed_10m']:.1f} km/h {wind_dir(cur['wind_direction_10m'])}"),
        (c3, "🔆 UV Index", f"{cur.get('uv_index', 0):.0f} · {uv_text}"),
        (c4, "🌡️ Pressure", f"{cur['surface_pressure']:.0f} hPa"),
    ]
    for col, label, value in stats:
        with col:
            st.markdown(f"""
            <div class="weather-card">
                <div class="stat-label">{label}</div>
                <div class="stat-value">{value}</div>
            </div>
            """, unsafe_allow_html=True)

    # ── 7-day forecast ─────────────────────────────────────────────────────────
    st.markdown('<div class="section-title">7-Day Forecast</div>', unsafe_allow_html=True)

    cols = st.columns(7)
    for i, col in enumerate(cols):
        date = datetime.strptime(daily["time"][i], "%Y-%m-%d")
        day_label = "Today" if i == 0 else date.strftime("%a")
        d_desc, d_icon = wmo(daily["weather_code"][i])
        tmax = daily["temperature_2m_max"][i]
        tmin = daily["temperature_2m_min"][i]
        rain = daily["precipitation_sum"][i]

        with col:
            st.markdown(f"""
            <div class="weather-card">
                <div class="forecast-day">{day_label}<br><span style="font-size:0.72rem">{date.strftime('%d %b')}</span></div>
                <div class="forecast-icon">{d_icon}</div>
                <div class="forecast-temp">{tmax:.0f}°</div>
                <div style="color:var(--muted);font-size:0.85rem">{tmin:.0f}°</div>
                <div style="color:#60a5fa;font-size:0.75rem;margin-top:0.4rem">🌧 {rain:.1f}mm</div>
            </div>
            """, unsafe_allow_html=True)

    # ── Sunrise / Sunset ───────────────────────────────────────────────────────
    st.markdown('<div class="section-title">Sun Schedule</div>', unsafe_allow_html=True)
    sc1, sc2 = st.columns(2)
    sunrise = datetime.strptime(daily["sunrise"][0], "%Y-%m-%dT%H:%M").strftime("%I:%M %p")
    sunset  = datetime.strptime(daily["sunset"][0],  "%Y-%m-%dT%H:%M").strftime("%I:%M %p")
    with sc1:
        st.markdown(f'<div class="weather-card"><div class="stat-label">🌅 Sunrise</div><div class="stat-value">{sunrise}</div></div>', unsafe_allow_html=True)
    with sc2:
        st.markdown(f'<div class="weather-card"><div class="stat-label">🌇 Sunset</div><div class="stat-value">{sunset}</div></div>', unsafe_allow_html=True)

    st.markdown('<br><div style="text-align:center;color:var(--muted);font-size:0.8rem">Data from <a href="https://open-meteo.com" style="color:var(--accent)">Open-Meteo</a> · Free & No API Key Required</div>', unsafe_allow_html=True)