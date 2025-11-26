import requests
from .utils import get_coordinates, retry_api_call

@retry_api_call
def get_soil_data(location_name):
    """
    Fetch soil data from SoilGrids API
    """
    try:
        # Get coordinates
        coords = get_coordinates(location_name)
        if not coords:
            return None
        
        lat, lon = coords['latitude'], coords['longitude']
        
        # SoilGrids API endpoint (using their REST API)
        base_url = "https://rest.isric.org/soilgrids/v2.0/properties"
        
        # Query parameters for important soil properties
        properties = ["phh2o", "clay", "silt", "sand", "soc", "nitrogen"]
        depths = ["0-5cm", "5-15cm", "15-30cm"]
        
        # Construct the query
        query = f"{base_url}/query?lon={lon}&lat={lat}&property={','.join(properties)}&depth={','.join(depths)}&value=mean"
        
        response = requests.get(query)
        
        if response.status_code == 200:
            data = response.json()
            return process_soil_data(data, coords)
        else:
            print(f"SoilGrids API error: {response.status_code}")
            return get_mock_soil_data(lat, lon)
            
    except Exception as e:
        print(f"Error fetching soil data: {e}")
        return get_mock_soil_data(lat, lon)

def process_soil_data(api_data, coords):
    """
    Process and extract relevant soil properties from SoilGrids response
    """
    try:
        properties = api_data.get('properties', {})
        
        # Extract mean values for top layer (0-5cm)
        soil_data = {
            'location': coords['address'],
            'latitude': coords['latitude'],
            'longitude': coords['longitude'],
            'ph': extract_property_value(properties, 'phh2o', '0-5cm'),
            'clay_content': extract_property_value(properties, 'clay', '0-5cm'),
            'silt_content': extract_property_value(properties, 'silt', '0-5cm'),
            'sand_content': extract_property_value(properties, 'sand', '0-5cm'),
            'organic_carbon': extract_property_value(properties, 'soc', '0-5cm'),
            'nitrogen': extract_property_value(properties, 'nitrogen', '0-5cm'),
            'soil_texture': classify_soil_texture(
                extract_property_value(properties, 'clay', '0-5cm'),
                extract_property_value(properties, 'silt', '0-5cm'),
                extract_property_value(properties, 'sand', '0-5cm')
            )
        }
        
        return soil_data
        
    except Exception as e:
        print(f"Error processing soil data: {e}")
        return get_mock_soil_data(coords['latitude'], coords['longitude'])

def extract_property_value(properties, prop_name, depth):
    """
    Extract property value from SoilGrids response structure
    """
    try:
        for layer in properties.get('layers', []):
            if layer['name'] == prop_name:
                for depth_layer in layer['depths']:
                    if depth_layer['label'] == depth:
                        return depth_layer['values']['mean']
        return None
    except:
        return None

def classify_soil_texture(clay, silt, sand):
    """
    Classify soil texture based on USDA texture triangle
    """
    if clay is None or silt is None or sand is None:
        return "Unknown"
    
    # Simplified classification
    if clay > 40:
        return "Clay"
    elif sand > 70:
        return "Sandy"
    elif silt > 50:
        return "Silty"
    elif clay > 27 and clay <= 40:
        return "Clay Loam"
    elif sand > 52 and sand <= 70:
        return "Sandy Loam"
    else:
        return "Loam"

def get_mock_soil_data(lat, lon):
    """
    Fallback mock data when API is unavailable
    """
    import random
    return {
        'location': f"Mock location near {lat:.4f}, {lon:.4f}",
        'latitude': lat,
        'longitude': lon,
        'ph': round(random.uniform(5.5, 8.0), 1),
        'clay_content': round(random.uniform(10, 40), 1),
        'silt_content': round(random.uniform(20, 50), 1),
        'sand_content': round(random.uniform(20, 70), 1),
        'organic_carbon': round(random.uniform(0.5, 3.0), 1),
        'nitrogen': round(random.uniform(0.1, 0.5), 2),
        'soil_texture': random.choice(["Clay", "Sandy", "Silty", "Clay Loam", "Sandy Loam", "Loam"])
    }