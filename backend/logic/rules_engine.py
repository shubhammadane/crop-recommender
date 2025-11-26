import json
import os
from typing import List, Dict, Any

def load_crop_profiles():
    """
    Load crop profiles from JSON file
    """
    try:
        file_path = os.path.join(os.path.dirname(__file__), 'crop_profiles.json')
        with open(file_path, 'r') as file:
            return json.load(file)
    except Exception as e:
        print(f"Error loading crop profiles: {e}")
        return get_default_crop_profiles()

def load_regional_rules():
    """
    Load regional crop rules from JSON file
    """
    try:
        file_path = os.path.join(os.path.dirname(__file__), 'regional_rules.json')
        with open(file_path, 'r') as file:
            return json.load(file)
    except Exception as e:
        print(f"Error loading regional rules: {e}")
        return get_default_regional_rules()

def get_crop_recommendations(soil_data: Dict, weather_data: Dict, location: str) -> List[Dict]:
    """
    Main function to generate crop recommendations based on soil, weather, and location
    """
    crop_profiles = load_crop_profiles()
    regional_rules = load_regional_rules()
    
    recommendations = []
    
    for crop_name, crop_profile in crop_profiles.items():
        score, details, explanation = calculate_crop_score(
            crop_name, crop_profile, soil_data, weather_data, location, regional_rules
        )
        
        # Calculate pest risk
        pest_risk = assess_pest_risk(crop_name, weather_data)
        
        recommendations.append({
            'crop': crop_name,
            'score': round(score),
            'details': details,
            'explanation': explanation,
            'pest_risk': pest_risk if pest_risk != "Low" else None
        })
    
    # Sort by score in descending order
    recommendations.sort(key=lambda x: x['score'], reverse=True)
    
    return recommendations[:10]  # Return top 10 recommendations

def calculate_crop_score(crop_name: str, crop_profile: Dict, soil_data: Dict, 
                        weather_data: Dict, location: str, regional_rules: Dict) -> tuple:
    """
    Calculate suitability score for a specific crop
    """
    total_score = 0
    max_possible_score = 0
    details = {}
    explanation = []
    
    # Soil pH suitability (25 points)
    ph_score, ph_explanation = calculate_ph_suitability(
        crop_profile['optimal_ph_range'], soil_data['ph']
    )
    total_score += ph_score
    max_possible_score += 25
    details['ph_suitability'] = f"{ph_score}/25"
    explanation.extend(ph_explanation)
    
    # Soil texture suitability (20 points)
    texture_score, texture_explanation = calculate_soil_texture_suitability(
        crop_profile['preferred_soil_texture'], soil_data['soil_texture']
    )
    total_score += texture_score
    max_possible_score += 20
    details['soil_suitability'] = f"{texture_score}/20"
    explanation.extend(texture_explanation)
    
    # Temperature suitability (25 points)
    temp_score, temp_explanation = calculate_temperature_suitability(
        crop_profile['optimal_temperature_range'], weather_data['average_temperature']
    )
    total_score += temp_score
    max_possible_score += 25
    details['temperature_suitability'] = f"{temp_score}/25"
    explanation.extend(temp_explanation)
    
    # Rainfall suitability (20 points)
    rainfall_score, rainfall_explanation = calculate_rainfall_suitability(
        crop_profile['optimal_rainfall_range'], weather_data['rainfall']
    )
    total_score += rainfall_score
    max_possible_score += 20
    details['rainfall_suitability'] = f"{rainfall_score}/20"
    explanation.extend(rainfall_explanation)
    
    # Regional bonus (10 points)
    regional_score, regional_explanation = calculate_regional_bonus(
        crop_name, location, regional_rules
    )
    total_score += regional_score
    max_possible_score += 10
    explanation.extend(regional_explanation)
    
    # Calculate final percentage score
    final_score = (total_score / max_possible_score) * 100 if max_possible_score > 0 else 0
    
    return final_score, details, explanation

def calculate_ph_suitability(optimal_range: List, actual_ph: float) -> tuple:
    """
    Calculate pH suitability score
    """
    if actual_ph is None:
        return 0, ["pH data unavailable"]
    
    min_ph, max_ph = optimal_range
    
    if min_ph <= actual_ph <= max_ph:
        return 25, [f"pH level {actual_ph} is optimal for this crop"]
    elif min_ph - 0.5 <= actual_ph <= max_ph + 0.5:
        return 20, [f"pH level {actual_ph} is acceptable for this crop"]
    else:
        return 5, [f"pH level {actual_ph} is outside optimal range"]

def calculate_soil_texture_suitability(preferred_textures: List, actual_texture: str) -> tuple:
    """
    Calculate soil texture suitability score
    """
    if actual_texture in preferred_textures:
        return 20, [f"Soil texture ({actual_texture}) is ideal"]
    elif any(texture in actual_texture.lower() for texture in [t.lower() for t in preferred_textures]):
        return 15, [f"Soil texture ({actual_texture}) is suitable"]
    else:
        return 8, [f"Soil texture ({actual_texture}) may require amendments"]

def calculate_temperature_suitability(optimal_range: List, actual_temp: float) -> tuple:
    """
    Calculate temperature suitability score
    """
    if actual_temp is None:
        return 0, ["Temperature data unavailable"]
    
    min_temp, max_temp = optimal_range
    
    if min_temp <= actual_temp <= max_temp:
        return 25, [f"Temperature {actual_temp}°C is optimal"]
    elif min_temp - 5 <= actual_temp <= max_temp + 5:
        return 20, [f"Temperature {actual_temp}°C is within acceptable range"]
    else:
        return 10, [f"Temperature {actual_temp}°C is outside optimal range"]

def calculate_rainfall_suitability(optimal_range: List, actual_rainfall: float) -> tuple:
    """
    Calculate rainfall suitability score
    """
    if actual_rainfall is None:
        return 0, ["Rainfall data unavailable"]
    
    min_rain, max_rain = optimal_range
    
    if min_rain <= actual_rainfall <= max_rain:
        return 20, [f"Rainfall {actual_rainfall}mm is optimal"]
    elif actual_rainfall < min_rain:
        irrigation_needed = min_rain - actual_rainfall
        return 15, [f"Rainfall is low, irrigation of {irrigation_needed:.1f}mm needed"]
    else:
        drainage_needed = actual_rainfall - max_rain
        return 12, [f"Rainfall is high, ensure proper drainage"]

def calculate_regional_bonus(crop_name: str, location: str, regional_rules: Dict) -> tuple:
    """
    Calculate regional bonus based on traditional crop patterns
    """
    location_lower = location.lower()
    
    for region, crops in regional_rules.items():
        if region.lower() in location_lower:
            if crop_name in crops['primary_crops']:
                return 10, [f"Traditionally grown as primary crop in {region}"]
            elif crop_name in crops['secondary_crops']:
                return 7, [f"Commonly grown in {region}"]
            elif crop_name in crops['suitable_crops']:
                return 5, [f"Suitable for {region} climate"]
    
    return 0, []

def assess_pest_risk(crop_name: str, weather_data: Dict) -> str:
    """
    Assess pest risk based on weather conditions
    """
    humidity = weather_data.get('humidity', 50)
    temperature = weather_data.get('average_temperature', 25)
    
    risk_factors = 0
    
    # High humidity increases fungal disease risk
    if humidity > 80:
        risk_factors += 2
    elif humidity > 70:
        risk_factors += 1
    
    # Moderate temperatures favor many pests
    if 20 <= temperature <= 30:
        risk_factors += 1
    
    # Crop-specific vulnerabilities
    high_risk_crops = ['Cotton', 'Tomato', 'Potato', 'Rice']
    if crop_name in high_risk_crops:
        risk_factors += 1
    
    if risk_factors >= 3:
        return "High"
    elif risk_factors >= 2:
        return "Medium"
    else:
        return "Low"

def get_default_crop_profiles():
    """
    Default crop profiles when JSON file is not available
    """
    return {
        "Rice": {
            "optimal_ph_range": [5.5, 6.5],
            "preferred_soil_texture": ["Clay", "Clay Loam"],
            "optimal_temperature_range": [20, 35],
            "optimal_rainfall_range": [150, 300]
        },
        "Wheat": {
            "optimal_ph_range": [6.0, 7.5],
            "preferred_soil_texture": ["Loam", "Clay Loam"],
            "optimal_temperature_range": [15, 25],
            "optimal_rainfall_range": [50, 100]
        },
        "Maize": {
            "optimal_ph_range": [5.5, 7.0],
            "preferred_soil_texture": ["Sandy Loam", "Loam"],
            "optimal_temperature_range": [18, 30],
            "optimal_rainfall_range": [60, 120]
        },
        "Cotton": {
            "optimal_ph_range": [5.5, 8.0],
            "preferred_soil_texture": ["Sandy Loam", "Loam"],
            "optimal_temperature_range": [20, 35],
            "optimal_rainfall_range": [50, 120]
        },
        "Sugarcane": {
            "optimal_ph_range": [6.0, 7.5],
            "preferred_soil_texture": ["Clay", "Clay Loam"],
            "optimal_temperature_range": [20, 35],
            "optimal_rainfall_range": [150, 250]
        },
        "Soybean": {
            "optimal_ph_range": [6.0, 7.0],
            "preferred_soil_texture": ["Loam", "Clay Loam"],
            "optimal_temperature_range": [20, 30],
            "optimal_rainfall_range": [60, 100]
        },
        "Tomato": {
            "optimal_ph_range": [6.0, 6.8],
            "preferred_soil_texture": ["Sandy Loam", "Loam"],
            "optimal_temperature_range": [18, 27],
            "optimal_rainfall_range": [60, 150]
        },
        "Potato": {
            "optimal_ph_range": [5.0, 6.5],
            "preferred_soil_texture": ["Sandy Loam", "Loam"],
            "optimal_temperature_range": [15, 20],
            "optimal_rainfall_range": [50, 100]
        },
        "Onion": {
            "optimal_ph_range": [6.0, 7.0],
            "preferred_soil_texture": ["Sandy Loam", "Loam"],
            "optimal_temperature_range": [13, 24],
            "optimal_rainfall_range": [30, 50]
        },
        "Grapes": {
            "optimal_ph_range": [5.5, 6.5],
            "preferred_soil_texture": ["Sandy Loam", "Loam"],
            "optimal_temperature_range": [15, 35],
            "optimal_rainfall_range": [50, 100]
        },
        "Oranges": {
            "optimal_ph_range": [6.0, 7.5],
            "preferred_soil_texture": ["Sandy Loam", "Loam"],
            "optimal_temperature_range": [13, 35],
            "optimal_rainfall_range": [100, 200]
        },
        "Mango": {
            "optimal_ph_range": [5.5, 7.5],
            "preferred_soil_texture": ["Sandy Loam", "Loam"],
            "optimal_temperature_range": [24, 30],
            "optimal_rainfall_range": [75, 250]
        },
        "Banana": {
            "optimal_ph_range": [6.0, 7.5],
            "preferred_soil_texture": ["Clay Loam", "Loam"],
            "optimal_temperature_range": [20, 35],
            "optimal_rainfall_range": [200, 250]
        },
        "Coconut": {
            "optimal_ph_range": [5.0, 8.0],
            "preferred_soil_texture": ["Sandy Loam", "Loam"],
            "optimal_temperature_range": [20, 32],
            "optimal_rainfall_range": [150, 300]
        },
        "Groundnut": {
            "optimal_ph_range": [5.5, 7.0],
            "preferred_soil_texture": ["Sandy Loam", "Loam"],
            "optimal_temperature_range": [25, 35],
            "optimal_rainfall_range": [50, 125]
        },
        "Chickpea": {
            "optimal_ph_range": [6.0, 7.5],
            "preferred_soil_texture": ["Sandy Loam", "Loam"],
            "optimal_temperature_range": [18, 26],
            "optimal_rainfall_range": [40, 80]
        },
        "Pigeonpea": {
            "optimal_ph_range": [5.0, 7.0],
            "preferred_soil_texture": ["Sandy Loam", "Loam"],
            "optimal_temperature_range": [20, 35],
            "optimal_rainfall_range": [60, 140]
        },
        "Sunflower": {
            "optimal_ph_range": [6.0, 8.0],
            "preferred_soil_texture": ["Sandy Loam", "Loam"],
            "optimal_temperature_range": [18, 30],
            "optimal_rainfall_range": [50, 100]
        },
        "Mustard": {
            "optimal_ph_range": [6.0, 7.5],
            "preferred_soil_texture": ["Loam", "Clay Loam"],
            "optimal_temperature_range": [10, 25],
            "optimal_rainfall_range": [35, 50]
        },
        "Jowar": {
            "optimal_ph_range": [5.5, 8.5],
            "preferred_soil_texture": ["Sandy Loam", "Loam"],
            "optimal_temperature_range": [25, 35],
            "optimal_rainfall_range": [40, 100]
        }
    }

def get_default_regional_rules():
    """
    Default regional rules when JSON file is not available
    """
    return {
        "Nashik": {
            "primary_crops": ["Grapes", "Onion", "Tomato"],
            "secondary_crops": ["Wheat", "Soybean", "Sunflower"],
            "suitable_crops": ["Maize", "Jowar", "Chickpea"]
        },
        "Nagpur": {
            "primary_crops": ["Oranges", "Cotton", "Soybean"],
            "secondary_crops": ["Wheat", "Jowar", "Chickpea"],
            "suitable_crops": ["Maize", "Sunflower", "Pigeonpea"]
        },
        "Pune": {
            "primary_crops": ["Sugarcane", "Wheat", "Soybean"],
            "secondary_crops": ["Grapes", "Onion", "Tomato"],
            "suitable_crops": ["Maize", "Jowar", "Chickpea"]
        },
        "Maharashtra": {
            "primary_crops": ["Sugarcane", "Cotton", "Soybean"],
            "secondary_crops": ["Wheat", "Jowar", "Rice"],
            "suitable_crops": ["Maize", "Pigeonpea", "Chickpea"]
        }
    }