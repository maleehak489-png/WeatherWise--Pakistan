import joblib
from groq import Groq
import streamlit as st
import requests
import pandas as pd
import plotly.express as px

st.set_page_config(page_title="WeatherWise Pakistan", page_icon="🌤️", layout="wide")

st.markdown("""
<style>
div[data-testid="stAlert"] * {
    color: #111111 !important;
}
div[data-testid="stSuccess"] *, div[data-testid="stWarning"] *, div[data-testid="stError"] *, div[data-testid="stInfo"] * {
    color: #111111 !important;
}
div.stButton > button {
    background-color: #38bdf8;
    
    color: #07172b;
    border-radius: 10px;
    font-weight: bold;
}
div[data-testid="stAlert"] * {
    color: #111111 !important;
}
.stApp { background: linear-gradient(135deg, #0b172a, #142c48); color: white; }
h1, h2, h3, p, label { color: white !important; }
div[data-testid="stMetric"] { background-color: #1c3552; padding: 20px; border-radius: 15px; }
div.stButton > button { background-color: #38bdf8; color: #07172b; border-radius: 10px; font-weight: bold; }
</style>
""", unsafe_allow_html=True)

# --- LANGUAGE / ZABAN ---
lang = st.sidebar.selectbox("Language / زبان", ["English", "اردو"])
UR = (lang == "اردو")
def T(en, ur):
    return ur if UR else en

# --- ML HELPER - MODEL NA HO TO BHI CHALEGA ---
def predict_travel(temp, rain, wind, humidity):
    try:
        m = joblib.load("model/travel_classifier.pkl")
        inp = pd.DataFrame([{"temperature": float(temp), "rain_probability": float(rain), "wind_speed": float(wind), "humidity": float(humidity)}])
        return m.predict(inp)[0]
    except:
        # Rule-based fallback - agar model file na mile
        if rain >= 70 or wind >= 50 or temp <= -5:
            return "Unfavourable"
        elif rain >= 40 or wind >= 35 or temp >= 38 or temp <= 0:
            return "Use Caution"
        else:
            return "Suitable"

cities = {
    "Hunza": (36.3167, 74.6500), "Skardu": (35.2971, 75.6333),
    "Naran": (34.9092, 73.6500), "Murree": (33.9073, 73.3943),
    "Swat": (34.7795, 72.3628), "Gilgit": (35.9208, 74.3089),
    "Islamabad": (33.6844, 73.0479), "Lahore": (31.5204, 74.3587),
    "Karachi": (24.8607, 67.0011), "Chitral": (35.8518, 71.7864)
}

def get_weather(condition_code):
    weather_conditions = {
        0: "Clear Sky ☀️", 1: "Mainly Clear 🌤️", 2: "Partly Cloudy ⛅", 3: "Overcast ☁️",
        45: "Foggy 🌫️", 48: "Foggy 🌫️", 51: "Light Drizzle 🌦️", 53: "Drizzle 🌦️",
        55: "Heavy Drizzle 🌧️", 61: "Light Rain 🌧️", 63: "Moderate Rain 🌧️", 65: "Heavy Rain 🌧️",
        71: "Light Snow ❄️", 73: "Snowfall ❄️", 75: "Heavy Snow ❄️",
        80: "Rain Showers 🌦️", 81: "Rain Showers 🌧️", 82: "Heavy Rain Showers 🌧️",
        85: "Snow Showers ❄️", 86: "Heavy Snow Showers ❄️",
        95: "Thunderstorm ⛈️", 96: "Thunderstorm with Hail ⛈️", 99: "Severe Thunderstorm ⛈️"
    }
    return weather_conditions.get(condition_code, "Unknown Condition")

def get_weather_data(city):
    latitude, longitude = cities[city]
    url = "https://api.open-meteo.com/v1/forecast"
    parameters = {
        "latitude": latitude, "longitude": longitude,
        "current": "temperature_2m,relative_humidity_2m,apparent_temperature,weather_code,wind_speed_10m",
        "daily": "weather_code,temperature_2m_max,temperature_2m_min,precipitation_probability_max",
        "timezone": "Asia/Karachi", "forecast_days": 7
    }
    response = requests.get(url, params=parameters, timeout=20)
    response.raise_for_status()
    return response.json()

st.title(T("🌤️ WeatherWise Pakistan", "🌤️ ویدر وائز پاکستان"))
st.markdown(T("### Your Smart Weather & Travel Companion", "### آپ کا سمارٹ موسم اور سفر کا ساتھی"))
st.write(T("Explore live weather conditions and forecasts before travelling to your favourite destinations in Pakistan.", "پاکستان کے اپنے پسندیدہ مقامات پر سفر سے پہلے براہ راست موسم دیکھیں۔"))
st.divider()

st.sidebar.title(T("🌍 Explore Pakistan", "🌍 پاکستان دیکھیں"))
st.sidebar.write(T("Select your travel destination.", "اپنی منزل منتخب کریں۔"))
city = st.sidebar.selectbox(T("Choose a City", "شہر منتخب کریں"), list(cities.keys()))
st.sidebar.info(T("Weather information is provided by Open-Meteo.", "موسم کی معلومات Open-Meteo فراہم کرتا ہے۔"))

try:
    with st.spinner(T("Fetching live weather data...", "موسم کی معلومات حاصل کی جا رہی ہیں...")):
        weather = get_weather_data(city)
    current = weather["current"]
    daily = weather["daily"]
        # --- MAP + PICTURES PART ---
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
    st.image(city_images[city], caption=f"Beautiful view of {city} 🏔️", use_container_width=True)
    st.subheader(f"🗺️ Live Map - {city}")
    lat, lon = cities[city]
    map_data = pd.DataFrame([{"lat": lat, "lon": lon}])
    st.map(map_data, zoom=10)
    st.caption(f"📍 Location: {lat}, {lon} - {city}, Pakistan")
    # --- MAP + PICTURES PART END ---

  
    st.subheader(T(f"📍 Weather in {city}, Pakistan", f"📍 {city}، پاکستان میں موسم"))
    condition = get_weather(current["weather_code"])
    st.markdown(f"### {condition}")

    col1, col2, col3, col4 = st.columns(4)
    with col1: st.metric(T("Temperature", "درجہ حرارت"), f"{current['temperature_2m']} °C")
    with col2: st.metric(T("Feels Like", "محسوس ہوتا ہے"), f"{current['apparent_temperature']} °C")
    with col3: st.metric(T("Humidity", "نمی"), f"{current['relative_humidity_2m']} %")
    with col4: st.metric(T("Wind Speed", "ہوا کی رفتار"), f"{current['wind_speed_10m']} km/h")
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

    # ML Predictor - AB SIRF 1 BAAR, NO ERROR
    st.divider()
    st.subheader(T("🧠 ML Travel Suitability Predictor", "🧠 سفر کی پیشگوئی"))
    st.write(T("Our Machine Learning model analyses weather conditions and predicts travel suitability.", "ہمارا ماڈل موسم دیکھ کر بتاتا ہے کہ سفر کیسا رہے گا۔"))
    temperature = float(current["temperature_2m"]); wind = float(current["wind_speed_10m"]); humidity = float(current["relative_humidity_2m"]); rain = float(daily["precipitation_probability_max"][0])
    prediction = predict_travel(temperature, rain, wind, humidity)
    st.write(T("### Your Travel Result", "### آپ کے سفر کا نتیجہ"))
    if prediction == "Suitable": st.success(T("🟢 Suitable for Travel", "🟢 سفر کے لیے موزوں"))
    elif prediction == "Use Caution": st.warning(T("🟡 Use Caution While Travelling", "🟡 احتیاط سے سفر کریں"))
    else: st.error(T("🔴 Unfavourable Weather Conditions", "🔴 موسم سفر کے لیے ٹھیک نہیں"))
    st.caption(T("Experimental ML prediction, not an official travel or road safety assessment.", "یہ ایک تجرباتی پیشگوئی ہے، سرکاری حفاظتی رائے نہیں۔"))

    # Alerts
    st.divider()
    st.subheader(T("⚠️ Smart Weather Alerts", "⚠️ موسم کی وارننگ"))
    weather_code = current["weather_code"]
    alerts = []
    if temperature <= 5: alerts.append(T("🥶 Very cold weather. Carry warm clothes.", "🥶 بہت سردی ہے۔ گرم کپڑے ساتھ رکھیں۔"))
    if temperature >= 35: alerts.append(T("☀️ High temperature. Stay hydrated.", "☀️ بہت گرمی ہے۔ پانی زیادہ پیئیں۔"))
    if rain >= 70: alerts.append(T("🌧️ High chance of rain. Carry a raincoat.", "🌧️ بارش کا زیادہ امکان ہے۔ رین کوٹ رکھیں۔"))
    if wind >= 35: alerts.append(T("💨 Strong winds. Take extra precautions.", "💨 تیز ہوا ہے۔ احتیاط کریں۔"))
    if weather_code in [71,73,75,85,86]: alerts.append(T("❄️ Snowfall conditions. Prepare for cold weather.", "❄️ برفباری ہو سکتی ہے۔"))
    if weather_code in [95,96,99]: alerts.append(T("⛈️ Thunderstorm conditions. Avoid exposed areas.", "⛈️ طوفان کا خطرہ ہے۔ کھلی جگہ سے بچیں۔"))
    if alerts:
        for alert in alerts: st.warning(alert)
    else: st.success(T("No major weather alerts from the selected checks.", "کوئی بڑی وارننگ نہیں ہے۔"))

    # Packing
    st.divider()
    st.subheader(T("🎒 Smart Packing Recommendations", "🎒 سامان کی تجاویز"))
    packing_items = [T("Water bottle", "پانی کی بوتل"), T("Personal medicines", "ذاتی دوائیں"), T("Mobile phone and charger", "موبائل اور چارجر"), T("Identification documents", "شناختی کاغذات")]
    if temperature <= 15: packing_items.append(T("Warm jacket", "گرم جیکٹ"))
    if temperature <= 5: packing_items.append(T("Gloves and warm socks", "دستانے اور گرم موزے"))
    if temperature >= 30: packing_items.append(T("Sunscreen and sunglasses", "سن اسکرین اور دھوپ کا چشمہ"))
    if rain >= 40: packing_items.append(T("Umbrella or raincoat", "چھتری یا رین کوٹ"))
    if weather_code in [71,73,75,85,86]: packing_items.append(T("Waterproof winter shoes", "واٹر پروف جوتے"))
    st.write(T(f"Recommended items for your trip to {city}:", f"{city} کے سفر کے لیے تجویز کردہ سامان:"))
    for item in packing_items: st.checkbox(item, value=True, key=f"packing_{city}_{item}")

    # Compare - AB FIXED
    st.divider()
    st.subheader(T("🏔️ Compare Travel Destinations", "🏔️ مقامات کا موازنہ"))
    st.write(T("Compare weather conditions in different Pakistani destinations before planning your trip.", "سفر سے پہلے مختلف مقامات کا موسم دیکھیں۔"))
    selected_cities = st.multiselect(T("Select destinations to compare:", "موازنہ کے لیے مقامات منتخب کریں:"), options=list(cities.keys()), default=["Hunza", "Skardu"], max_selections=3)
    if st.button(T("Compare Destinations", "موازنہ کریں")):
        if len(selected_cities) < 2:
            st.warning(T("Please select at least two destinations.", "کم از کم دو مقامات منتخب کریں۔"))
        else:
            try:
                comparison_data = []
                for destination in selected_cities:
                    city_weather = get_weather_data(destination)
                    city_current = city_weather["current"]; city_daily = city_weather["daily"]
                    r = city_daily["precipitation_probability_max"][0]
                    pred = predict_travel(city_current["temperature_2m"], r, city_current["wind_speed_10m"], city_current["relative_humidity_2m"])
                    comparison_data.append({"Destination": destination, "Temperature (°C)": city_current["temperature_2m"], "Rain Probability (%)": r, "Wind Speed (km/h)": city_current["wind_speed_10m"], "Humidity (%)": city_current["relative_humidity_2m"], "Travel Suitability": pred})
                comparison_df = pd.DataFrame(comparison_data)
                st.success(T("Destination comparison completed!", "موازنہ مکمل ہو گیا!"))
                st.subheader(T("📊 Weather Comparison", "📊 موسم کا موازنہ"))
                st.dataframe(comparison_df, use_container_width=True, hide_index=True)
                st.subheader(T("🌡️ Temperature Comparison", "🌡️ درجہ حرارت کا موازنہ"))
                                 st.bar_chart(comparison_df, x="Destination", y="Temperature (°C)")           
                comparison_chart = px.bar(
                    comparison_df,
                    x="Destination",
                    y="Temperature (°C)",
                    color="Destination",
                    text="Temperature (°C)",
                    title="Temperature in Selected Destinations"
                )
                comparison_chart.update_layout(
                    template="plotly_dark",
                    paper_bgcolor="#142c48",
                    plot_bgcolor="#142c48",
                    font_color="white"
                )
                comparison_chart.update_traces(texttemplate='%{text}°C', textposition='outside')
                st.plotly_chart(comparison_chart, use_container_width=True)

    
    st.divider()
    st.subheader(T("🤖 AI Travel Advisor", "🤖 اے آئی سفری مشیر"))
    st.write(T("Ask our AI assistant for travel advice based on the actual weather forecast.", "موسم کے مطابق اے آئی سے سفر کا مشورہ لیں۔"))
    question = st.text_input(T("Ask a travel question", "سفر کا سوال پوچھیں"), placeholder=T("Should I travel to this city?", "کیا مجھے اس شہر جانا چاہیے؟"))
    if st.button(T("Generate AI Travel Advice", "اے آئی مشورہ لیں")):
        if not question.strip(): st.warning(T("Please enter a question.", "براہ کرم سوال لکھیں۔"))
        else:
            try:
                client = Groq(api_key=st.secrets["GROQ_API_KEY"])
                weather_information = f"Destination: {city}, Temp: {current['temperature_2m']} C, Feels: {current['apparent_temperature']} C, Humidity: {current['relative_humidity_2m']} %, Wind: {current['wind_speed_10m']} km/h, Condition: {condition}, Forecast: {forecast.to_string(index=False)}"
                response = client.chat.completions.create(model="openai/gpt-oss-120b", messages=[{"role": "system", "content": "You are WeatherWise Pakistan's AI Travel Assistant. Help tourists understand weather in Pakistani destinations. Use supplied weather info. Give simple practical advice about travel suitability, clothing, packing and precautions. Never invent weather. Do not claim roads are safe based only on weather. Use simple English and clear points. If user asks in Urdu, answer in Urdu."}, {"role": "user", "content": f"Weather: {weather_information}\nQuestion: {question}\nGive helpful travel recommendation."}], temperature=0.4, max_tokens=600)
                st.success(T("Your AI Travel Advice", "آپ کا اے آئی مشورہ"))
                st.markdown(response.choices[0].message.content)
            except Exception as error:
                st.error(T("Unable to generate AI advice. Please check your Groq API key and internet connection.", "اے آئی مشورہ نہیں مل سکا۔"))
                st.caption(str(error))
    st.success(T(f"Live weather information loaded for {city}!", f"{city} کا براہ راست موسم لوڈ ہو گیا!"))

except requests.exceptions.RequestException:
    st.error(T("Unable to connect to the weather service. Please check your internet connection and try again.", "موسم کی سروس سے رابطہ نہیں ہو سکا۔ انٹرنیٹ چیک کریں۔"))
except (KeyError, TypeError, ValueError):
    st.error(T("The weather information could not be processed. Please try again later.", "موسم کی معلومات سمجھ نہیں آئیں۔ دوبارہ کوشش کریں۔"))
except Exception as error:
    st.error(f"Something went wrong: {error}")

st.divider()
st.caption("WeatherWise Pakistan | AI-Powered Weather Forecasting & Travel Assistant")
