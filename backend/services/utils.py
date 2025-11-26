from geopy.geocoders import Nominatim
import time

def get_coordinates(location_name):
    """
    Get latitude and longitude from location name
    """
    try:
        geolocator = Nominatim(user_agent="crop_recommendation_system")
        location = geolocator.geocode(location_name)
        
        if location:
            return {
                'latitude': location.latitude,
                'longitude': location.longitude,
                'address': location.address
            }
        return None
    except Exception as e:
        print(f"Error getting coordinates: {e}")
        return None

def retry_api_call(func, max_retries=3, delay=1):
    """
    Retry decorator for API calls
    """
    def wrapper(*args, **kwargs):
        for attempt in range(max_retries):
            try:
                return func(*args, **kwargs)
            except Exception as e:
                if attempt == max_retries - 1:
                    raise e
                time.sleep(delay * (2 ** attempt))  # Exponential backoff
        return None
    return wrapper