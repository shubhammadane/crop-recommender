from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
import os
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)
CORS(app)

# Serve frontend files
@app.route('/')
def serve_frontend():
    return send_from_directory('./frontend', 'index.html')

@app.route('/<path:path>')
def serve_static_files(path):
    return send_from_directory('./frontend', path)

# API Routes
@app.route('/api/health', methods=['GET'])
def health_check():
    return jsonify({"status": "healthy", "message": "Crop Recommendation API is running"})

@app.route('/api/recommend', methods=['POST'])
def recommend_crops():
    try:
        data = request.get_json()
        location = data.get('location', '').strip()
        
        if not location:
            return jsonify({"error": "Location is required"}), 400
        
        logger.info(f"Processing recommendation request for location: {location}")
        
        # For now, return mock data - we'll integrate the actual logic later
        mock_recommendations = generate_mock_recommendations(location)
        
        response = {
            "location": location,
            "recommendations": mock_recommendations
        }
        
        return jsonify(response)
        
    except Exception as e:
        logger.error(f"Error in recommend_crops: {str(e)}")
        return jsonify({"error": "Internal server error"}), 500

def generate_mock_recommendations(location):
    """Generate mock crop recommendations for testing"""
    
    # Regional crops based on location
    location_lower = location.lower()
    
    if 'nashik' in location_lower:
        primary_crops = ["Grapes", "Onion", "Tomato"]
    elif 'nagpur' in location_lower:
        primary_crops = ["Oranges", "Cotton", "Soybean"]
    elif 'pune' in location_lower:
        primary_crops = ["Sugarcane", "Wheat", "Soybean"]
    else:
        primary_crops = ["Wheat", "Rice", "Maize"]
    
    recommendations = []
    
    for i, crop in enumerate(primary_crops):
        score = 85 - (i * 10)  # Decreasing scores
        recommendations.append({
            'crop': crop,
            'score': score,
            'details': {
                'temperature_suitability': 'Optimal',
                'rainfall_suitability': 'Good',
                'ph_suitability': 'Excellent', 
                'soil_suitability': 'Ideal'
            },
            'explanation': [
                f"Excellent climate match for {crop}",
                f"Soil conditions are ideal in {location}",
                f"Traditional crop with proven success rates"
            ],
            'pest_risk': 'Low' if score > 70 else 'Medium'
        })
    
    # Add some additional crops
    additional_crops = ["Sunflower", "Jowar", "Chickpea", "Groundnut"]
    for crop in additional_crops:
        score = 65
        recommendations.append({
            'crop': crop,
            'score': score,
            'details': {
                'temperature_suitability': 'Good',
                'rainfall_suitability': 'Adequate',
                'ph_suitability': 'Suitable',
                'soil_suitability': 'Acceptable'
            },
            'explanation': [
                f"Good alternative crop for {location}",
                "Moderate climate suitability",
                "May require some soil amendments"
            ],
            'pest_risk': 'Low'
        })
    
    return recommendations

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)