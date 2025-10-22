#!/usr/bin/env python3
"""
Test download endpoint for arbitrage reports
"""
import sys
import requests
import json
from flask import Flask

def test_download():
    # Load test session data
    try:
        with open('test_session_data.json', 'r') as f:
            session_data = json.load(f)
        
        report_filename = session_data['pdf_filename']
        print(f"Testing download for: {report_filename}")
        
        # Test direct download endpoint
        download_url = f"http://localhost:5000/direct-download/{report_filename}"
        print(f"Download URL: {download_url}")
        
        response = requests.get(download_url)
        if response.status_code == 200:
            print("✅ Download endpoint working - file served successfully")
            print(f"Content-Type: {response.headers.get('Content-Type')}")
            print(f"Content-Length: {len(response.content)} bytes")
            return True
        else:
            print(f"❌ Download failed with status: {response.status_code}")
            return False
            
    except Exception as e:
        print(f"❌ Test failed: {e}")
        return False

if __name__ == "__main__":
    test_download()