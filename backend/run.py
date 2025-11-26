#!/usr/bin/env python3
"""
Simple startup script for Crop Recommendation System
"""
import os
import sys
import webbrowser
import threading
import time

def start_backend():
    """Start the Flask backend server"""
    os.chdir('backend')
    os.system('python app.py')

def start_frontend():
    """Start a simple HTTP server for the frontend"""
    time.sleep(3)  # Wait for backend to start
    os.chdir('../frontend')
    os.system('python -m http.server 8000')

if __name__ == '__main__':
    print("🚀 Starting Crop Recommendation System...")
    print("📡 Backend will run on: http://localhost:5000")
    print("🌍 Frontend will run on: http://localhost:8000")
    print("⏳ Please wait for servers to start...")
    
    # Start backend in a separate thread
    backend_thread = threading.Thread(target=start_backend)
    backend_thread.daemon = True
    backend_thread.start()
    
    # Start frontend
    start_frontend()