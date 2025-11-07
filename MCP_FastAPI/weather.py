from fastapi import FastAPI, HTTPException

app = FastAPI(title="Mock Weather API")

# Predefined mock data
MOCK_WEATHER_DATA = {
    "London": {"temperature": 15, "description": "cloudy", "humidity": 70, "wind_speed": 5},
    "Chennai": {"temperature": 32, "description": "sunny", "humidity": 60, "wind_speed": 3},
    "New York": {"temperature": 22, "description": "rainy", "humidity": 80, "wind_speed": 7},
}

@app.get("/weather/{city}")
def get_weather(city: str):
    """
    Return mock weather info for a given city.
    If city not found, returns a random default weather.
    """
    city_title = city.title()  # normalize
    if city_title in MOCK_WEATHER_DATA:
        data = MOCK_WEATHER_DATA[city_title]
    else:
        # Default mock data for unknown cities
        data = {"temperature": 25, "description": "partly cloudy", "humidity": 65, "wind_speed": 4}

    return {"city": city_title, **data}
