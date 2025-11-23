"""
Test script for the documentation bot webhook.
Use this to test the webhook locally without GitHub.
"""

import json
import requests
from datetime import datetime

# Test webhook payload (simulates GitHub PR merge event)
test_payload = {
    "action": "closed",
    "pull_request": {
        "number": 123,
        "title": "Add user authentication feature",
        "body": "This PR adds JWT-based authentication to the API.\n\n- Added login endpoint\n- Added token refresh\n- Updated middleware",
        "merged": True,
        "base": {
            "ref": "main"
        },
        "head": {
            "ref": "feature/auth"
        },
        "merge_commit_sha": "abc123def456"
    },
    "repository": {
        "full_name": "testuser/testrepo"
    }
}

# GitHub webhook headers
headers = {
    "X-GitHub-Event": "pull_request",
    "Content-Type": "application/json",
    # Note: In real usage, you'd need to compute X-Hub-Signature-256
    # For testing, you can temporarily disable signature verification
}

def test_webhook():
    """Test the webhook endpoint."""
    url = "http://localhost:5000/webhook"
    
    print(f"Sending test webhook to {url}...")
    print(f"PR: #{test_payload['pull_request']['number']} - {test_payload['pull_request']['title']}")
    
    try:
        response = requests.post(url, json=test_payload, headers=headers)
        print(f"\nStatus Code: {response.status_code}")
        print(f"Response: {response.json()}")
        
        if response.status_code == 200:
            print("\n✅ Webhook processed successfully!")
            print("Check the ./docs directory for generated documentation.")
        else:
            print(f"\n❌ Error: {response.status_code}")
    
    except requests.exceptions.ConnectionError:
        print("\n❌ Error: Could not connect to server.")
        print("Make sure the bot is running: python app.py")
    except Exception as e:
        print(f"\n❌ Error: {str(e)}")

if __name__ == "__main__":
    test_webhook()

