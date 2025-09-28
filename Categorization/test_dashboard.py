#!/usr/bin/env python3
"""
Test script to verify dashboard data is accessible
"""

import requests
import json

def test_dashboard():
    base_url = "http://localhost:5000"
    
    print("Testing Dashboard API Endpoints...")
    print("=" * 50)
    
    # Test overview endpoint
    try:
        response = requests.get(f"{base_url}/api/overview")
        if response.status_code == 200:
            data = response.json()
            print("✅ Overview API working")
            print(f"   - Total videos: {data.get('total_videos', 'N/A')}")
            print(f"   - Average engagement: {data.get('average_engagement', 'N/A'):.2f}")
            print(f"   - Average presence: {data.get('average_presence', 'N/A'):.1f}")
        else:
            print(f"❌ Overview API failed: {response.status_code}")
    except Exception as e:
        print(f"❌ Overview API error: {e}")
    
    print()
    
    # Test videos endpoint
    try:
        response = requests.get(f"{base_url}/api/videos")
        if response.status_code == 200:
            data = response.json()
            print("✅ Videos API working")
            print(f"   - Found {len(data)} videos")
            for video in data[:3]:  # Show first 3
                print(f"   - {video.get('video_name', 'Unknown')}: {video.get('average_engagement', 0):.2f} engagement")
        else:
            print(f"❌ Videos API failed: {response.status_code}")
    except Exception as e:
        print(f"❌ Videos API error: {e}")
    
    print()
    
    # Test engagement trends
    try:
        response = requests.get(f"{base_url}/api/engagement-trends")
        if response.status_code == 200:
            data = response.json()
            print("✅ Engagement Trends API working")
            print(f"   - Found data for {len(data)} videos")
        else:
            print(f"❌ Engagement Trends API failed: {response.status_code}")
    except Exception as e:
        print(f"❌ Engagement Trends API error: {e}")
    
    print()
    
    # Test activity analysis
    try:
        response = requests.get(f"{base_url}/api/activity-analysis")
        if response.status_code == 200:
            data = response.json()
            print("✅ Activity Analysis API working")
            print(f"   - Found data for {len(data)} videos")
        else:
            print(f"❌ Activity Analysis API failed: {response.status_code}")
    except Exception as e:
        print(f"❌ Activity Analysis API error: {e}")
    
    print()
    print("=" * 50)
    print("Dashboard should be accessible at: http://localhost:5000")
    print("If all tests pass, you can view the analyzed data in your browser!")

if __name__ == "__main__":
    test_dashboard()
