import streamlit as st
import requests
import pandas as pd
import plotly.express as px
import joblib
from groq import Groq

st.set_page_config(page_title="WeatherWise Pakistan", page_icon="🌤️", layout="wide")

st.markdown("""
<style>
.stApp { background: linear-gradient(135deg, #0b172a, #142c48); color: white; }
h1, h2, h3, p, label { color: white !important; }
div[data-testid="stMetric"] { background-color: #1c3552; padding: 20px; border-radius: 15px; }
div.stButton > button { background-color: #38bdf8; color: #07172b; border-radius: 10px; font-weight: bold; }
div[data-testid="stAlert"] * { color: #111111 !important; }
div[data-testid="stAlert"] * {
    color: #111111 !important;
}
input, textarea, select {
    color: #111111 !important;
    background-color: white !important;
}
</style>
""", unsafe_allow_html=True)

lang = st.sidebar.selectbox("Language / زبان", ["English", "اردو"])
UR = (lang == "اردو")
def T(en, ur):
    return ur if UR else en

def predict_travel(temp, rain, wind, humidity):
    try:
        m = joblib.load("model/travel_classifier.pkl")
        inp = pd.DataFrame([{"temperature": float(temp), "rain_probability": float(rain), "wind_speed": float(wind), "humidity": float(humidity)}])
        return m.predict(inp)[0]
    except:
        if rain >= 70 or wind >= 50 or temp <= -5:
            return "Unfavourable"
        elif rain >= 40 or wind >= 35 or temp >= 38 or temp <= 0:
            return "Use Caution"
        else:
            return "Suitable"

cities = {
    "Hunza": (36.3167, 74.6500),
    "Skardu": (35.2971, 75.6333),
    "Naran": (34.9092, 73.6500),
    "Murree": (33.9073, 73.3943),
    "Swat": (34.7795, 72.3628),
    "Gilgit": (35.9208, 74.3089),
    "Islamabad": (33.6844, 73.0479),
    "Lahore": (31.5204, 74.3587),
    "Karachi": (24.8607, 67.0011),
    "Chitral": (35.8518, 71.7864)
}

city_images = {
    "Hunza": "https://images.unsplash.com/photo-1506905925346-21bda4d32df4?w=1000",
    "Skardu": "https://images.unsplash.com/photo-1506905925346-21bda4d32df4?w=1000",
    "Naran": "https://images.unsplash.com/photo-1476514525535-07fb3b4ae5f1?w=1000",
    "Murree": "https://images.unsplash.com/photo-1441974231531-c6227db76b6e?w=1000",
    "Swat": "https://images.unsplash.com/photo-1501785888041-af3ef285b470?w=1000",
    "Gilgit": "https://images.unsplash.com/photo-1464822759023-fed622ff2c3b?w=1000",
    "Islamabad": "https://images.unsplash.com/photo-1570018144715-43110363e3c3?w=1000",
    "Lahore": "https://images.unsplash.com/photo-1582510003544-4d00b7f74220?w=1000",
    "Karachi": "https://images.unsplash.com/photo-1533105079780-92b9be482077?w=1000",
    "Chitral": "https://images.unsplash.com/photo-1483729558449-99ef09a8c325?w=1000"
}

def get_weather(code):
    d = {
        0: "Clear Sky ☀️", 1: "Mainly Clear 🌤️", 2: "Partly Cloudy ⛅", 3: "Overcast ☁️",
        45: "Foggy 🌫️", 48: "Foggy 🌫️", 51: "Light Drizzle 🌦️", 53: "Drizzle 🌦️",
        55: "Heavy Drizzle 🌧️", 61: "Light Rain 🌧️", 63: "Moderate Rain 🌧️", 65: "Heavy Rain 🌧️",
        71: "Light Snow ❄️", 73: "Snowfall ❄️", 75: "Heavy Snow ❄️",
        80: "Rain Showers 🌦️", 81: "Rain Showers 🌧️", 82: "Heavy Rain Showers 🌧️",
        85: "Snow Showers ❄️", 86: "Heavy Snow Showers ❄️",
        95: "Thunderstorm ⛈️", 96: "Thunderstorm with Hail ⛈️", 99: "Severe Thunderstorm ⛈️"
    }
    return d.get(code, "Unknown Condition")

def get_weather_data(city):
    lat, lon = cities[city]
    url = "https://api.open-meteo.com/v1/forecast"
    params = {
        "latitude": lat, "longitude": lon,
        "current": "temperature_2m,relative_humidity_2m,apparent_temperature,weather_code,wind_speed_10m",
        "daily": "weather_code,temperature_2m_max,temperature_2m_min,precipitation_probability_max",
        "timezone": "Asia/Karachi", "forecast_days": 7
    }
    r = requests.get(url, params=params, timeout=20)
    r.raise_for_status()
    return r.json()

st.title(T("🌤️ WeatherWise Pakistan", "🌤️ ویدر وائز پاکستان"))
st.markdown(T("### Your Smart Weather & Travel Companion", "### آپ کا سمارٹ موسم اور سفر کا ساتھی"))
st.write(T("Explore live weather conditions and forecasts before travelling to your favourite destinations in Pakistan.", "پاکستان کے اپنے پسندیدہ مقامات پر سفر سے پہلے براہ راست موسم دیکھیں۔"))
st.divider()

st.sidebar.title(T("🌍 Explore Pakistan", "🌍 پاکستان دیکھیں"))
city = st.sidebar.selectbox(T("Choose a City", "شہر منتخب کریں"), list(cities.keys()))
st.sidebar.info(T("Weather information is provided by Open-Meteo.", "موسم کی معلومات Open-Meteo فراہم کرتا ہے۔"))

try:
    with st.spinner(T("Fetching live weather data...", "موسم کی معلومات حاصل کی جا رہی ہیں...")):
        weather = get_weather_data(city)
    current = weather["current"]
    daily = weather["daily"]
    st.subheader(T(f"📍 Weather in {city}, Pakistan", f"📍 {city}، پاکستان میں موسم"))
    condition = get_weather(current["weather_code"])
    st.markdown(f"### {condition}")
    st.image(city_images[city], caption=f"Beautiful view of {city} 🏔️", use_container_width=True)
    st.subheader(f"🗺️ Live Map - {city}")
    lat, lon = cities[city]
    st.map(pd.DataFrame([{"lat": lat, "lon": lon}]), zoom=10)
    st.caption(f"📍 Location: {lat}, {lon} - {city}, Pakistan")
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric(T("Temperature", "درجہ حرارت"), f"{current['temperature_2m']} °C")
    with col2:
        st.metric(T("Feels Like", "محسوس ہوتا ہے"), f"{current['apparent_temperature']} °C")
    with col3:
        st.metric(T("Humidity", "نمی"), f"{current['relative_humidity_2m']} %")
    with col4:
        st.metric(T("Wind Speed", "ہوا کی رفتار"), f"{current['wind_speed_10m']} km/h")
    st.caption(f"{T('Weather reading time:', 'موسم کا وقت:')} {current['time']}")
    st.divider()
    st.subheader(T("📅 Seven-Day Weather Forecast", "📅 سات دن کی پیشگوئی"))
    forecast = pd.DataFrame({"Date": daily["time"], "Maximum Temperature": daily["temperature_2m_max"], "Minimum Temperature": daily["temperature_2m_min"], "Rain Probability": daily["precipitation_probability_max"]})
    st.dataframe(forecast, use_container_width=True, hide_index=True)
    st.divider()
    st.subheader(T("🌡️ Weekly Temperature Chart", "🌡️ ہفتہ وار درجہ حرارت چارٹ"))
    chart = px.line(forecast, x="Date", y=["Maximum Temperature", "Minimum Temperature"], markers=True, title=f"Temperature Forecast for {city}")
    chart.update_layout(template="plotly_dark", paper_bgcolor="#142c48", plot_bgcolor="#142c48", font_color="white")
    st.plotly_chart(chart, use_container_width=True)
    st.divider()
    st.subheader(T("🧠 ML Travel Suitability Predictor", "🧠 سفر کی پیشگوئی"))
    temperature = float(current["temperature_2m"])
    wind = float(current["wind_speed_10m"])
    humidity = float(current["relative_humidity_2m"])
    rain = float(daily["precipitation_probability_max"][0])
    weather_code = current["weather_code"]
    prediction = predict_travel(temperature, rain, wind, humidity)
    st.write(T("### Your Travel Result", "### آپ کے سفر کا نتیجہ"))
    if prediction == "Suitable":
        st.success(T("🟢 Suitable for Travel", "🟢 سفر کے لیے موزوں"))
    elif prediction == "Use Caution":
        st.warning(T("🟡 Use Caution While Travelling", "🟡 احتیاط سے سفر کریں"))
    else:
        st.error(T("🔴 Unfavourable Weather Conditions", "🔴 موسم سفر کے لیے ٹھیک نہیں"))
    st.caption(T("Experimental ML prediction, not an official travel or road safety assessment.", "یہ ایک تجرباتی پیشگوئی ہے، سرکاری حفاظتی رائے نہیں۔"))
    st.divider()
    st.subheader(T("⚠️ Smart Weather Alerts", "⚠️ موسم کی وارننگ"))
    alerts = []
    if temperature <= 5:
        alerts.append(T("🥶 Very cold weather. Carry warm clothes.", "🥶 بہت سردی ہے۔ گرم کپڑے ساتھ رکھیں۔"))
    if temperature >= 35:
        alerts.append(T("☀️ High temperature. Stay hydrated.", "☀️ بہت گرمی ہے۔ پانی زیادہ پیئیں۔"))
    if rain >= 70:
        alerts.append(T("🌧️ High chance of rain. Carry a raincoat.", "🌧️ بارش کا زیادہ امکان ہے۔ رین کوٹ رکھیں۔"))
    if wind >= 35:
        alerts.append(T("💨 Strong winds. Take extra precautions.", "💨 تیز ہوا ہے۔ احتیاط کریں۔"))
    if weather_code in [71, 73, 75, 85, 86]:
        alerts.append(T("❄️ Snowfall conditions. Prepare for cold weather.", "❄️ برفباری ہو سکتی ہے۔"))
    if weather_code in [95, 96, 99]:
        alerts.append(T("⛈️ Thunderstorm conditions. Avoid exposed areas.", "⛈️ طوفان کا خطرہ ہے۔ کھلی جگہ سے بچیں۔"))
    if alerts:
        for a in alerts:
            st.warning(a)
    else:
        st.success(T("No major weather alerts.", "کوئی بڑی وارننگ نہیں ہے۔"))
    st.divider()
    st.subheader(T("🎒 Smart Packing Recommendations", "🎒 سامان کی تجاویز"))
    packing = [T("Water bottle", "پانی کی بوتل"), T("Personal medicines", "ذاتی دوائیں"), T("Mobile phone and charger", "موبائل اور چارجر"), T("Identification documents", "شناختی کاغذات")]
    if temperature <= 15:
        packing.append(T("Warm jacket", "گرم جیکٹ"))
    if temperature <= 5:
        packing.append(T("Gloves and warm socks", "دستانے اور گرم موزے"))
    if temperature >= 30:
        packing.append(T("Sunscreen and sunglasses", "سن اسکرین اور دھوپ کا چشمہ"))
    if rain >= 40:
        packing.append(T("Umbrella or raincoat", "چھتری یا رین کوٹ"))
    if weather_code in [71, 73, 75, 85, 86]:
        packing.append(T("Waterproof winter shoes", "واٹر پروف جوتے"))
    st.write(T(f"Recommended items for your trip to {city}:", f"{city} کے سفر کے لیے تجویز کردہ سامان:"))
    for item in packing:
        st.checkbox(item, value=True, key=f"packing_{city}_{item}")
    st.divider()
    st.subheader(T("🏔️ Compare Travel Destinations", "🏔️ مقامات کا موازنہ"))
    selected_cities = st.multiselect(T("Select destinations to compare:", "موازنہ کے لیے مقامات منتخب کریں:"), options=list(cities.keys()), default=["Hunza", "Skardu"], max_selections=3)
    if st.button(T("Compare Destinations", "موازنہ کریں")):
        if len(selected_cities) < 2:
            st.warning(T("Please select at least two destinations.", "کم از کم دو مقامات منتخب کریں۔"))
        else:
            comp_data = []
            for dest in selected_cities:
                w = get_weather_data(dest)
                cc = w["current"]
                dd = w["daily"]
                rr = dd["precipitation_probability_max"][0]
                pp = predict_travel(cc["temperature_2m"], rr, cc["wind_speed_10m"], cc["relative_humidity_2m"])
                comp_data.append({"Destination": dest, "Temperature (°C)": cc["temperature_2m"], "Rain Probability (%)": rr, "Wind Speed (km/h)": cc["wind_speed_10m"], "Humidity (%)": cc["relative_humidity_2m"], "Travel Suitability": pp})
            comp_df = pd.DataFrame(comp_data)
            st.success(T("Destination comparison completed!", "موازنہ مکمل ہو گیا!"))
            st.subheader(T("📊 Weather Comparison", "📊 موسم کا موازنہ"))
            st.dataframe(comp_df, use_container_width=True, hide_index=True)
    st.divider()
    st.subheader(T("🤖 AI Travel Advisor", "🤖 اے آئی سفری مشیر"))
    question = st.text_input(T("Ask a travel question", "سفر کا سوال پوچھیں"), placeholder=T("Should I travel to this city?", "کیا مجھے اس شہر جانا چاہیے؟"))
    if st.button(T("Generate AI Travel Advice", "اے آئی مشورہ لیں")):
        if not question.strip():
            st.warning(T("Please enter a question.", "براہ کرم سوال لکھیں۔"))
        else:
            try:
                client = Groq(api_key=st.secrets["GROQ_API_KEY"])
                info = f"Destination: {city}, Temp: {current['temperature_2m']} C, Feels: {current['apparent_temperature']} C, Humidity: {current['relative_humidity_2m']} %, Wind: {current['wind_speed_10m']} km/h, Condition: {condition}, Forecast: {forecast.to_string(index=False)}"
                resp = client.chat.completions.create(model="openai/gpt-oss-120b", messages=[{"role": "system", "content": "You are WeatherWise Pakistan AI Travel Assistant. Help tourists understand weather in Pakistani destinations. Use supplied weather info. Give simple practical advice about travel suitability, clothing, packing and precautions. Never invent weather. Do not claim roads are safe based only on weather. If user asks in Urdu, answer in Urdu."}, {"role": "user", "content": f"Weather: {info}\nQuestion: {question}\nGive helpful travel recommendation."}], temperature=0.4, max_tokens=600)
                st.success(T("Your AI Travel Advice", "آپ کا اے آئی مشورہ"))
                st.markdown(resp.choices[0].message.content)
            except Exception as e:
                st.error(T("Unable to generate AI advice.", "اے آئی مشورہ نہیں مل سکا۔"))
                st.caption(str(e))
    st.success(T(f"Live weather information loaded for {city}!", f"{city} کا براہ راست موسم لوڈ ہو گیا!"))
except requests.exceptions.RequestException:
    st.error(T("Unable to connect to the weather service.", "موسم کی سروس سے رابطہ نہیں ہو سکا۔"))
except Exception as e:
    st.error(f"Something went wrong: {e}")

# --- HUGGING FACE FEATURES - SAB SE NEECHE ---
st.divider()
st.subheader("🤗 Hugging Face Features")
st.write("Hugging Face DistilBERT model is running inside your app - No API credits needed:")
review = st.text_area("Write your travel review", placeholder="Hunza was beautiful and weather was amazing!")
if st.button("Check My Review Mood"):
    if review.strip():
        with st.spinner("Analysing with Hugging Face model..."):
            try:
                from transformers import pipeline
                classifier = pipeline("sentiment-analysis", model="distilbert/distilbert-base-uncased-finetuned-sst-2-english")
                result = classifier(review)[0]
                label = result["label"]
                score = result["score"]
                if label == "POSITIVE":
                    st.success(f"😊 Positive Review! Confidence: {score*100:.1f}%")
                else:
                    st.error(f"😔 Negative Review! Confidence: {score*100:.1f}%")
            except Exception as e:
                st.error(f"Failed: {e}")
    else:
        st.warning("Please write a review first.")
st.write("Translate to Urdu:")
text_to_translate = st.text_input("Enter English text to translate", placeholder="The weather is good")
if st.button("Translate to Urdu 🇵🇰"):
    if text_to_translate.strip():
        with st.spinner("Translating..."):
            try:
                client = Groq(api_key=st.secrets["GROQ_API_KEY"])
                resp = client.chat.completions.create(
                    model="openai/gpt-oss-120b",
                    messages=[
                        {"role": "system", "content": "You are an English to Urdu translator. Translate only, output only Urdu translation in Urdu script, no English explanation."},
                        {"role": "user", "content": f"Translate to Urdu: {text_to_translate}"}
                    ],
                    temperature=0.2, max_tokens=200)
                st.success("Urdu Translation:")
                st.markdown(f"### {resp.choices[0].message.content}")
            except Exception as e:
                st.error(f"Failed: {e}")
    else:
        st.warning("Please enter some text.")
}
text_to_translate = st.text_input("Enter English text to translate", placeholder="The weather is good")
if st.button("Translate to Urdu 🇵🇰"):
    key = text_to_translate.strip().lower()
    if key in urdu_dict:
        st.success("Urdu Translation:")
        st.markdown(f"### {urdu_dict[key]}")
    elif key == "":
        st.warning("Please enter some text.")
    else:
        st.info("Try one of these: The weather is good / Hunza is beautiful / It is cold")
st.divider()
st.caption("WeatherWise Pakistan | AI-Powered Weather Forecasting & Travel Assistant")
