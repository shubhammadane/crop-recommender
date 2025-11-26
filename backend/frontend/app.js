// Language Toggle
const langToggle = document.getElementById('langToggle');
let currentLang = 'en';

const translations = {
    en: {
        title: "Smart Crop Recommendation System",
        subtitle: "AI-powered insights for better farming decisions",
        locationLabel: "Enter Location",
        locationPlaceholder: "e.g., Nashik, Maharashtra",
        getRecommendation: "Get Recommendation",
        ourTeam: "Our Expert Team",
        marathi: "मराठी"
    },
    mr: {
        title: "स्मार्ट पीक शिफारस प्रणाली",
        subtitle: "चांझल्या शेतीच्या निर्णयांसाठी AI-चालित अंतर्दृष्टी",
        locationLabel: "स्थान प्रविष्ट करा",
        locationPlaceholder: "उदा., नाशिक, महाराष्ट्र",
        getRecommendation: "शिफारस मिळवा",
        ourTeam: "आमची तज्ञ टीम",
        marathi: "English"
    }
};

langToggle.addEventListener('click', () => {
    currentLang = currentLang === 'en' ? 'mr' : 'en';
    updateLanguage();
});

function updateLanguage() {
    document.querySelector('.hero-title').textContent = translations[currentLang].title;
    document.querySelector('.hero-subtitle').textContent = translations[currentLang].subtitle;
    document.querySelector('.input-group label').textContent = translations[currentLang].locationLabel;
    document.getElementById('location').placeholder = translations[currentLang].locationPlaceholder;
    document.getElementById('getRecommendation').innerHTML = `<i class="fas fa-search"></i> ${translations[currentLang].getRecommendation}`;
    document.querySelector('.team-section .section-title').textContent = translations[currentLang].ourTeam;
    langToggle.textContent = translations[currentLang].marathi;
}

// Get Current Location
document.getElementById('getLocation').addEventListener('click', () => {
    if (navigator.geolocation) {
        const button = document.getElementById('getLocation');
        const originalHtml = button.innerHTML;
        button.innerHTML = '<div class="loading"></div>';
        
        navigator.geolocation.getCurrentPosition(
            (position) => {
                const lat = position.coords.latitude;
                const lng = position.coords.longitude;
                
                // Use a simple reverse geocoding service
                fetch(`https://api.bigdatacloud.net/data/reverse-geocode-client?latitude=${lat}&longitude=${lng}&localityLanguage=en`)
                    .then(response => response.json())
                    .then(data => {
                        const locationName = `${data.city}, ${data.principalSubdivision}`;
                        document.getElementById('location').value = locationName;
                        updateMapPreview(lat, lng);
                        button.innerHTML = originalHtml;
                    })
                    .catch(error => {
                        console.error('Error getting location name:', error);
                        document.getElementById('location').value = `${lat.toFixed(4)}, ${lng.toFixed(4)}`;
                        updateMapPreview(lat, lng);
                        button.innerHTML = originalHtml;
                    });
            },
            (error) => {
                alert('Unable to retrieve your location. Please enter manually.');
                console.error('Geolocation error:', error);
                button.innerHTML = originalHtml;
            }
        );
    } else {
        alert('Geolocation is not supported by this browser.');
    }
});

function updateMapPreview(lat, lng) {
    const mapPreview = document.getElementById('mapPreview');
    mapPreview.innerHTML = `
        <iframe 
            width="100%" 
            height="100%" 
            frameborder="0" 
            style="border:0; border-radius: 10px;"
            src="https://www.openstreetmap.org/export/embed.html?bbox=${lng-0.01}%2C${lat-0.01}%2C${lng+0.01}%2C${lat+0.01}&layer=mapnik&marker=${lat}%2C${lng}"
            allowfullscreen>
        </iframe>
    `;
}

// Get Crop Recommendation
document.getElementById('getRecommendation').addEventListener('click', async () => {
    const location = document.getElementById('location').value.trim();
    
    if (!location) {
        alert('Please enter a location');
        return;
    }

    const button = document.getElementById('getRecommendation');
    const originalText = button.innerHTML;
    button.innerHTML = '<div class="loading"></div> Processing...';
    button.disabled = true;

    try {
        const response = await fetch('/api/recommend', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ location })
        });

        if (!response.ok) {
            throw new Error(`Server error: ${response.status}`);
        }

        const data = await response.json();
        displayResults(data.recommendations);
    } catch (error) {
        console.error('Error:', error);
        alert('Error getting crop recommendation. Please make sure the backend server is running on port 5000.');
    } finally {
        button.innerHTML = originalText;
        button.disabled = false;
    }
});

function displayResults(recommendations) {
    const resultsContainer = document.getElementById('results');
    resultsContainer.innerHTML = '';

    if (!recommendations || recommendations.length === 0) {
        resultsContainer.innerHTML = `
            <div class="no-results">
                <i class="fas fa-exclamation-triangle"></i>
                <h3>No recommendations found</h3>
                <p>Try entering a different location or check the server connection.</p>
            </div>
        `;
        return;
    }

    recommendations.forEach(crop => {
        const scoreClass = crop.score >= 80 ? 'high-score' : 
                          crop.score >= 60 ? 'medium-score' : 'low-score';
        
        const cropCard = document.createElement('div');
        cropCard.className = `crop-card ${scoreClass} fade-in`;
        cropCard.innerHTML = `
            <div class="crop-header">
                <h3 class="crop-name">${crop.crop}</h3>
                <span class="crop-score">${crop.score}%</span>
            </div>
            <div class="crop-details">
                <div class="detail-item">
                    <i class="fas fa-thermometer-half"></i>
                    <span>Temp: ${crop.details.temperature_suitability}</span>
                </div>
                <div class="detail-item">
                    <i class="fas fa-tint"></i>
                    <span>Rain: ${crop.details.rainfall_suitability}</span>
                </div>
                <div class="detail-item">
                    <i class="fas fa-flask"></i>
                    <span>pH: ${crop.details.ph_suitability}</span>
                </div>
                <div class="detail-item">
                    <i class="fas fa-mountain"></i>
                    <span>Soil: ${crop.details.soil_suitability}</span>
                </div>
            </div>
            <div class="explanation">
                <h4>Why this crop?</h4>
                <ul>
                    ${crop.explanation.map(exp => `<li>${exp}</li>`).join('')}
                </ul>
            </div>
            ${crop.pest_risk && crop.pest_risk !== 'Low' ? `
            <div class="pest-warning">
                <i class="fas fa-exclamation-triangle"></i>
                <span>Pest Risk: ${crop.pest_risk}</span>
            </div>
            ` : ''}
        `;
        
        resultsContainer.appendChild(cropCard);
    });

    // Trigger fade-in animation
    setTimeout(() => {
        document.querySelectorAll('.fade-in').forEach(el => {
            el.classList.add('visible');
        });
    }, 100);
}

// Create placeholder team images
function createPlaceholderImages() {
    const teamCards = document.querySelectorAll('.team-card');
    teamCards.forEach(card => {
        const img = card.querySelector('img');
        const name = card.querySelector('h3').textContent;
        
        // Create a colored placeholder with initials
        const canvas = document.createElement('canvas');
        canvas.width = 120;
        canvas.height = 120;
        const ctx = canvas.getContext('2d');
        
        // Generate color based on name
        const colors = ['#2ecc71', '#3498db', '#9b59b6', '#e74c3c', '#f39c12'];
        const color = colors[Math.abs(name.length) % colors.length];
        
        // Draw background
        ctx.fillStyle = color;
        ctx.fillRect(0, 0, 120, 120);
        
        // Draw text
        ctx.fillStyle = '#ffffff';
        ctx.font = 'bold 40px Inter';
        ctx.textAlign = 'center';
        ctx.textBaseline = 'middle';
        const initials = name.split(' ').map(n => n[0]).join('').toUpperCase();
        ctx.fillText(initials, 60, 60);
        
        // Replace image with canvas
        img.src = canvas.toDataURL();
    });
}

// Scroll animations
const observerOptions = {
    threshold: 0.1,
    rootMargin: '0px 0px -50px 0px'
};

const observer = new IntersectionObserver((entries) => {
    entries.forEach(entry => {
        if (entry.isIntersecting) {
            entry.target.classList.add('visible');
        }
    });
}, observerOptions);

document.addEventListener('DOMContentLoaded', () => {
    // Create placeholder images for team members
    createPlaceholderImages();
    
    // Observe team cards and crop cards for scroll animation
    document.querySelectorAll('.team-card, .crop-card').forEach(el => {
        el.classList.add('fade-in');
        observer.observe(el);
    });
});