import requests
import os
from .utils import get_coordinates, retry_api_call

# You would need to set these environment variables with your actual API keys
OPENWEATHER_API_KEY = os.getenv('OPENWEATHER_API_KEY', 'demo_key')

@retry_api_call
def get_weather_data(location_name):
    """
    Fetch current weather and climate data from OpenWeatherMap API
    """
    try:
        # Get coordinates
        coords = get_coordinates(location_name)
        if not coords:
            return None
        
        lat, lon = coords['latitude'], coords['longitude']
        
        # Current weather endpoint
        current_weather_url = f"http://api.openweathermap.org/data/2.5/weather?lat={lat}&lon={lon}&appid={OPENWEATHER_API_KEY}&units=metric"
        
        # 5-day forecast for climate patterns
        forecast_url = f"http://api.openweathermap.org/data/2.5/forecast?lat={lat}&lon={lon}&appid={OPENWEATHER_API_KEY}&units=metric"
        
        current_response = requests.get(current_weather_url)
        forecast_response = requests.get(forecast_url)
        
        if current_response.status_code == 200 and forecast_response.status_code == 200:
            current_data = current_response.json()
            forecast_data = forecast_response.json()
            return process_weather_data(current_data, forecast_data, coords)
        else:
            print(f"Weather API error: Current={current_response.status_code}, Forecast={forecast_response.status_code}")
            return get_mock_weather_data(lat, lon)
            
    except Exception as e:
        print(f"Error fetching weather data: {e}")
        return get_mock_weather_data(lat, lon)

def process_weather_data(current_data, forecast_data, coords):
    """
    Process and extract relevant weather and climate information
    """
    try:
        # Current weather
        current_weather = current_data['main']
        weather_desc = current_data['weather'][0]['description']
        
        # Calculate average temperature and rainfall from forecast
        temp_sum = 0
        rainfall_sum = 0
        count = 0
        
        for forecast in forecast_data['list'][:8]:  # Next 24 hours
            temp_sum += forecast['main']['temp']
            if 'rain' in forecast:
                rainfall_sum += forecast['rain'].get('3h', 0)
            count += 1
        
        avg_temperature = temp_sum / count if count > 0 else current_weather['temp']
        avg_rainfall = rainfall_sum
        
        weather_data = {
            'location': coords['address'],
            'latitude': coords['latitude'],
            'longitude': coords['longitude'],
            'current_temperature': current_weather['temp'],
            'average_temperature': round(avg_temperature, 1),
            'humidity': current_weather['humidity'],
            'pressure': current_weather['pressure'],
            'rainfall': round(avg_rainfall, 1),
            'weather_description': weather_desc,
            'wind_speed': current_data['wind']['speed'],
            'climate_zone': classify_climate_zone(coords['latitude'], avg_temperature, avg_rainfall)
        }
        
        return weather_data
        
    except Exception as e:
        print(f"Error processing weather data: {e}")
        return get_mock_weather_data(coords['latitude'], coords['longitude'])

def classify_climate_zone(latitude, temperature, rainfall):
    """
    Simplified climate zone classification
    """
    if latitude < 23.5:  # Tropical
        if rainfall > 150:
            return "Tropical Rainforest"
        else:
            return "Tropical Savanna"
    elif latitude < 35:  # Subtropical
        if rainfall > 100:
            return "Humid Subtropical"
        else:
            return "Dry Subtropical"
    else:  # Temperate
        if rainfall > 80:
            return "Temperate Oceanic"
        else:
            return "Temperate Continental"

def get_mock_weather_data(lat, lon):
    """
    Fallback mock data when API is unavailable
    """
    import random
    return {
        'location': f"Mock location near {lat:.4f}, {lon:.4f}",
        'latitude': lat,
        'longitude': lon,
        'current_temperature': round(random.uniform(15, 35), 1),
        'average_temperature': round(random.uniform(18, 32), 1),
        'humidity': random.randint(40, 85),
        'pressure': random.randint(1000, 1020),
        'rainfall': round(random.uniform(0, 50), 1),
        'weather_description': random.choice(["Clear sky", "Partly cloudy", "Light rain", "Overcast"]),
        'wind_speed': round(random.uniform(1, 15), 1),
        'climate_zone': random.choice(["Tropical Savanna", "Humid Subtropical", "Temperate Oceanic"])
    }