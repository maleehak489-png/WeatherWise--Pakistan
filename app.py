import joblib
from groq import Groq
import streamlit as st
import requests
import pandas as pd
import plotly.express as px

# Page configuration
st.set_page_config(
    page_title="WeatherWise Pakistan",
    page_icon="🌤️",
    layout="wide"
)

# Website styling
st.markdown("""
<style>
.stApp {
    background: linear-gradient(135deg, #0b172a, #142c48);
    color: white;
}

h1, h2, h3, p, label {
    color: white !important;
}

div[data-testid="stMetric"] {
    background-color: #1c3552;
    padding: 20px;
    border-radius: 15px;
}

div.stButton > button {
    background-color: #38bdf8;
    color: #07172b;
    border-radius: 10px;
    font-weight: bold;
}
</style>
""", unsafe_allow_html=True)


# Pakistani cities and their coordinates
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


# Weather condition names
def get_weather(condition_code):

    weather_conditions = {
        0: "Clear Sky ☀️",
        1: "Mainly Clear 🌤️",
        2: "Partly Cloudy ⛅",
        3: "Overcast ☁️",
        45: "Foggy 🌫️",
        48: "Foggy 🌫️",
        51: "Light Drizzle 🌦️",
        53: "Drizzle 🌦️",
        55: "Heavy Drizzle 🌧️",
        61: "Light Rain 🌧️",
        63: "Moderate Rain 🌧️",
        65: "Heavy Rain 🌧️",
        71: "Light Snow ❄️",
        73: "Snowfall ❄️",
        75: "Heavy Snow ❄️",
        80: "Rain Showers 🌦️",
        81: "Rain Showers 🌧️",
        82: "Heavy Rain Showers 🌧️",
        85: "Snow Showers ❄️",
        86: "Heavy Snow Showers ❄️",
        95: "Thunderstorm ⛈️",
        96: "Thunderstorm with Hail ⛈️",
        99: "Severe Thunderstorm ⛈️"
    }

    return weather_conditions.get(
        condition_code,
        "Unknown Condition"
    )


# Function to get live weather
def get_weather_data(city):

    latitude, longitude = cities[city]

    url = "https://api.open-meteo.com/v1/forecast"

    parameters = {
        "latitude": latitude,
        "longitude": longitude,
        "current": (
            "temperature_2m,"
            "relative_humidity_2m,"
            "apparent_temperature,"
            "weather_code,"
            "wind_speed_10m"
        ),
        "daily": (
            "weather_code,"
            "temperature_2m_max,"
            "temperature_2m_min,"
            "precipitation_probability_max"
        ),
        "timezone": "Asia/Karachi",
        "forecast_days": 7
    }

    response = requests.get(
        url,
        params=parameters,
        timeout=20
    )

    response.raise_for_status()

    return response.json()


# Main heading
st.title("🌤️ WeatherWise Pakistan")

st.markdown(
    "### Your Smart Weather & Travel Companion"
)

st.write(
    "Explore live weather conditions and forecasts "
    "before travelling to your favourite destinations "
    "in Pakistan."
)

st.divider()


# Sidebar
st.sidebar.title("🌍 Explore Pakistan")

st.sidebar.write(
    "Select your travel destination."
)

city = st.sidebar.selectbox(
    "Choose a City",
    list(cities.keys())
)

st.sidebar.info(
    "Weather information is provided by Open-Meteo."
)


# Get selected city's weather
try:

    with st.spinner("Fetching live weather data..."):

        weather = get_weather_data(city)

    current = weather["current"]
    daily = weather["daily"]

    st.subheader(f"📍 Weather in {city}, Pakistan")

    # Current weather condition
    condition = get_weather(
        current["weather_code"]
    )

    st.markdown(f"### {condition}")

    # Weather information cards
    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric(
            "Temperature",
            f"{current['temperature_2m']} °C"
        )

    with col2:
        st.metric(
            "Feels Like",
            f"{current['apparent_temperature']} °C"
        )

    with col3:
        st.metric(
            "Humidity",
            f"{current['relative_humidity_2m']} %"
        )

    with col4:
        st.metric(
            "Wind Speed",
            f"{current['wind_speed_10m']} km/h"
        )

    st.caption(
        f"Weather reading time: {current['time']}"
    )

    st.divider()

    # Seven day forecast
    st.subheader("📅 Seven-Day Weather Forecast")

    forecast = pd.DataFrame({
        "Date": daily["time"],
        "Maximum Temperature": daily["temperature_2m_max"],
        "Minimum Temperature": daily["temperature_2m_min"],
        "Rain Probability": daily["precipitation_probability_max"]
    })

    st.dataframe(
        forecast,
        use_container_width=True,
        hide_index=True
    )

    st.divider()

    # Temperature graph
    st.subheader("🌡️ Weekly Temperature Chart")

    chart = px.line(
        forecast,
        x="Date",
        y=[
            "Maximum Temperature",
            "Minimum Temperature"
        ],
        markers=True,
        title=f"Temperature Forecast for {city}"
    )

    chart.update_layout(
        template="plotly_dark",
        paper_bgcolor="#142c48",
        plot_bgcolor="#142c48",
        font_color="white"
    )

    st.plotly_chart(
        chart,
        use_container_width=True
    )

   
    # Machine Learning Travel Predictor

    st.divider()

    st.subheader("🧠 ML Travel Suitability Predictor")

    st.write(
        "Our Machine Learning model analyses "
        "weather conditions and predicts travel suitability."
    )

    # Smart Weather Alerts and Packing Advice

    st.divider()

    st.subheader("⚠️ Smart Weather Alerts")

    temperature = float(current["temperature_2m"])
    wind = float(current["wind_speed_10m"])
    humidity = float(current["relative_humidity_2m"])
    rain = float(daily["precipitation_probability_max"][0])
    weather_code = current["weather_code"]

    alerts = []

    if temperature <= 5:
        alerts.append("🥶 Very cold weather. Carry warm clothes.")

    if temperature >= 35:
        alerts.append("☀️ High temperature. Stay hydrated.")

    if rain >= 70:
        alerts.append("🌧️ High chance of rain. Carry a raincoat.")

    if wind >= 35:
        alerts.append("💨 Strong winds. Take extra precautions.")

    if weather_code in [71, 73, 75, 85, 86]:
        alerts.append("❄️ Snowfall conditions. Prepare for cold weather.")

    if weather_code in [95, 96, 99]:
        alerts.append("⛈️ Thunderstorm conditions. Avoid exposed areas.")

    if alerts:

        for alert in alerts:
            st.warning(alert)

    else:

        st.success("No major weather alerts from the selected checks.")

    # Packing Recommendations

    st.divider()

    st.subheader("🎒 Smart Packing Recommendations")

    packing_items = [
        "Water bottle",
        "Personal medicines",
        "Mobile phone and charger",
        "Identification documents"
    ]

    if temperature <= 15:
        packing_items.append("Warm jacket")

    if temperature <= 5:
        packing_items.append("Gloves and warm socks")

    if temperature >= 30:
        packing_items.append("Sunscreen and sunglasses")

    if rain >= 40:
        packing_items.append("Umbrella or raincoat")

    if weather_code in [71, 73, 75, 85, 86]:
        packing_items.append("Waterproof winter shoes")

    st.write(
        f"Recommended items for your trip to {city}:"
    )

    for item in packing_items:
        st.checkbox(item, value=True, key=f"packing_{city}_{item}")


    # Destination Comparison

    st.divider()

    st.subheader("🏔️ Compare Travel Destinations")

    st.write(
        "Compare weather conditions in different "
        "Pakistani destinations before planning your trip."
    )

    selected_cities = st.multiselect(
        "Select destinations to compare:",
        options=list(cities.keys()),
        default=["Hunza", "Skardu"],
        max_selections=3
    )

    if st.button("Compare Destinations"):

        if len(selected_cities) < 2:

            st.warning(
                "Please select at least two destinations."
            )

        else:

            try:

                comparison_data = []

                # Load trained ML model
                comparison_model = joblib.load(
                    "model/travel_classifier.pkl"
                )

                # Get weather for each selected city
                for destination in selected_cities:

                    city_weather = get_weather_data(
                        destination
                    )

                    city_current = city_weather["current"]
                    city_daily = city_weather["daily"]

                    rain = city_daily[
                        "precipitation_probability_max"
                    ][0]

                    # Prepare ML input
                    city_input = pd.DataFrame([{
                        "temperature": float(
                            city_current["temperature_2m"]
                        ),
                        "rain_probability": float(rain),
                        "wind_speed": float(
                            city_current["wind_speed_10m"]
                        ),
                        "humidity": float(
                            city_current["relative_humidity_2m"]
                        )
                    }])

                    # Predict travel suitability
                    travel_prediction = (
                        comparison_model.predict(city_input)[0]
                    )

                    # Save comparison results
                    comparison_data.append({
                        "Destination": destination,
                        "Temperature (°C)": city_current[
                            "temperature_2m"
                        ],
                        "Rain Probability (%)": rain,
                        "Wind Speed (km/h)": city_current[
                            "wind_speed_10m"
                        ],
                        "Humidity (%)": city_current[
                            "relative_humidity_2m"
                        ],
                        "Travel Suitability": travel_prediction
                    })

                # Convert results into a table
                comparison_df = pd.DataFrame(
                    comparison_data
                )

                st.success(
                    "Destination comparison completed!"
                )

                st.subheader("📊 Weather Comparison")

                st.dataframe(
                    comparison_df,
                    use_container_width=True,
                    hide_index=True
                )

                # Temperature comparison chart
                st.subheader("🌡️ Temperature Comparison")

                comparison_chart = px.bar(
                    comparison_df,
                    x="Destination",
                    y="Temperature (°C)",
                    color="Destination",
                    title="Temperature in Selected Destinations"
                )

                comparison_chart.update_layout(
                    template="plotly_dark",
                    paper_bgcolor="#142c48",
                    plot_bgcolor="#142c48",
                    font_color="white"
                )

                st.plotly_chart(
                    comparison_chart,
                    use_container_width=True
                )

            except Exception as error:

                st.error(
                    "Unable to compare destinations."
                )

                st.exception(error)


    try:

        # Load trained ML model
        model = joblib.load(
            "model/travel_classifier.pkl"
        )

        # Get weather information
        rain_probability = daily[
            "precipitation_probability_max"
        ][0]

        # Prepare input data
        input_data = pd.DataFrame([{
            "temperature": float(current["temperature_2m"]),
            "rain_probability": float(rain_probability),
            "wind_speed": float(current["wind_speed_10m"]),
            "humidity": float(current["relative_humidity_2m"])
        }])

        # Predict travel suitability
        prediction = model.predict(input_data)[0]

        st.write("### Your Travel Result")

        if prediction == "Suitable":

            st.success("🟢 Suitable for Travel")

        elif prediction == "Use Caution":

            st.warning("🟡 Use Caution While Travelling")

        elif prediction == "Unfavourable":

            st.error("🔴 Unfavourable Weather Conditions")

        st.write("### Weather Details Used")

        st.dataframe(
            input_data,
            use_container_width=True
        )

        st.caption(
            "Experimental ML prediction, not an official "
            "travel or road safety assessment."
        )

    except Exception as error:

        st.error("ML Prediction Error")

        st.exception(error)


    # Load the trained model
    model = joblib.load(
        "model/travel_classifier.pkl"
    )

    # Get today's rain probability
    rain_probability = daily[
        "precipitation_probability_max"
    ][0]

    # Prepare weather data for prediction
    input_data = pd.DataFrame([{
        "temperature": current["temperature_2m"],
        "rain_probability": rain_probability,
        "wind_speed": current["wind_speed_10m"],
        "humidity": current["relative_humidity_2m"]
    }])

    # Make prediction
    prediction = model.predict(input_data)[0]

    # Display prediction
    if prediction == "Suitable":

        st.success(
            "🟢 Suitable: Weather conditions appear favourable."
        )

    elif prediction == "Use Caution":

        st.warning(
            "🟡 Use Caution: Some weather conditions "
            "may affect your trip."
        )

    else:

        st.error(
            "🔴 Unfavourable: Weather conditions "
            "may be unsuitable for travelling."
        )

    st.caption(
        "This is an experimental ML estimate based on "
        "weather data, not an official travel safety assessment."
    )


    # AI Travel Advisor
    st.divider()

    st.subheader("🤖 AI Travel Advisor")

    st.write(
        "Ask our AI assistant for travel advice "
        "based on the actual weather forecast."
    )

    question = st.text_input(
        "Ask a travel question",
        placeholder="Should I travel to this city?"
    )

    if st.button("Generate AI Travel Advice"):

        if not question.strip():

            st.warning("Please enter a question.")

        else:

            try:

                # Connect to Groq
                client = Groq(
                    api_key=st.secrets["GROQ_API_KEY"]
                )

                # Prepare weather information
                weather_information = f"""
                Destination: {city}

                Current Temperature:
                {current['temperature_2m']} °C

                Feels Like:
                {current['apparent_temperature']} °C

                Humidity:
                {current['relative_humidity_2m']} %

                Wind Speed:
                {current['wind_speed_10m']} km/h

                Current Condition:
                {condition}

                Seven Day Forecast:
                {forecast.to_string(index=False)}
                """

                # Prompt Engineering
                response = client.chat.completions.create(

                    model="openai/gpt-oss-120b",

                    messages=[
                        {
                            "role": "system",
                            "content": """
                            You are WeatherWise Pakistan's
                            AI Travel Assistant.

                            Help tourists understand weather
                            conditions in Pakistani destinations.

                            Use the supplied weather information
                            to answer questions.

                            Give simple, practical advice about:
                            travel suitability, clothing,
                            packing and weather precautions.

                            Never invent weather information.
                            If information is missing, say so.

                            Do not claim that roads are safe
                            or open based only on weather data.

                            Use simple English and clear points.
                            """
                        },

                        {
                            "role": "user",
                            "content": f"""
                            Weather information:
                            {weather_information}

                            My question:
                            {question}

                            Give me a helpful travel recommendation.
                            """
                        }
                    ],

                    temperature=0.4,
                    max_tokens=600
                )

                # Display AI response
                advice = response.choices[0].message.content

                st.success("Your AI Travel Advice")

                st.markdown(advice)

            except Exception as error:

                st.error(
                    "Unable to generate AI advice. "
                    "Please check your Groq API key "
                    "and internet connection."
                )

                st.caption(str(error))


    st.success(
        f"Live weather information loaded for {city}!"
    )

except requests.exceptions.RequestException:
    st.error(
        "Unable to connect to the weather service. "
        "Please check your internet connection and try again."
    )

except (KeyError, TypeError, ValueError):
    st.error(
        "The weather information could not be processed. "
        "Please try again later."
    )

except Exception as error:
    st.error(
        f"Something went wrong: {error}"
    )


# Footer
st.divider()

st.caption(
    "WeatherWise Pakistan | AI-Powered Weather "
    "Forecasting & Travel Assistant"
)
