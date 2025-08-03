# tests/test_app.py

"""
GitHub Copilot, write pytest tests for:
1. POST /api/shorten - valid URL
2. POST /api/shorten - invalid URL
3. GET /<short_code> - valid and invalid cases
4. GET /api/stats/<short_code> - returns click count, URL, created_at
5. Simulate a few redirects and verify click increment
"""

import pytest
import json
from app.main import app
from app import storage

@pytest.fixture
def client():
    """Create a test client for the Flask application."""
    app.config['TESTING'] = True
    with app.test_client() as client:
        # Clear storage before each test
        storage.clear_storage()
        yield client

def test_health_check(client):
    """Test the health check endpoint."""
    response = client.get('/')
    assert response.status_code == 200
    data = response.get_json()
    assert data['status'] == 'healthy'
    assert data['service'] == 'URL Shortener API'

def test_api_health(client):
    """Test the API health endpoint."""
    response = client.get('/api/health')
    assert response.status_code == 200
    data = response.get_json()
    assert data['status'] == 'ok'

class TestShortenURL:
    """Test cases for POST /api/shorten endpoint."""
    
    def test_shorten_valid_url(self, client):
        """Test shortening a valid URL."""
        data = {"url": "https://www.example.com"}
        response = client.post('/api/shorten', 
                             data=json.dumps(data),
                             content_type='application/json')
        
        assert response.status_code == 201
        response_data = response.get_json()
        
        assert "short_code" in response_data
        assert "short_url" in response_data
        assert len(response_data["short_code"]) == 6
        assert response_data["short_code"].isalnum()
        assert "http://localhost" in response_data["short_url"]
    
    def test_shorten_valid_url_with_path(self, client):
        """Test shortening a valid URL with path and query parameters."""
        data = {"url": "https://www.google.com/search?q=test"}
        response = client.post('/api/shorten',
                             data=json.dumps(data),
                             content_type='application/json')
        
        assert response.status_code == 201
        response_data = response.get_json()
        assert "short_code" in response_data
        assert len(response_data["short_code"]) == 6
    
    def test_shorten_invalid_url_format(self, client):
        """Test shortening an invalid URL format."""
        data = {"url": "not-a-valid-url"}
        response = client.post('/api/shorten',
                             data=json.dumps(data),
                             content_type='application/json')
        
        assert response.status_code == 400
        response_data = response.get_json()
        assert "error" in response_data
        assert "Invalid URL format" in response_data["error"]
    
    def test_shorten_missing_url_field(self, client):
        """Test shortening with missing URL field."""
        data = {"not_url": "https://www.example.com"}
        response = client.post('/api/shorten',
                             data=json.dumps(data),
                             content_type='application/json')
        
        assert response.status_code == 400
        response_data = response.get_json()
        assert "error" in response_data
        assert "URL field is required" in response_data["error"]
    
    def test_shorten_empty_url(self, client):
        """Test shortening with empty URL."""
        data = {"url": ""}
        response = client.post('/api/shorten',
                             data=json.dumps(data),
                             content_type='application/json')
        
        assert response.status_code == 400
        response_data = response.get_json()
        assert "error" in response_data
        assert "URL cannot be empty" in response_data["error"]
    
    def test_shorten_no_request_body(self, client):
        """Test shortening with no request body."""
        response = client.post('/api/shorten', 
                             content_type='application/json')
        
        assert response.status_code == 400
        response_data = response.get_json()
        assert "error" in response_data

class TestRedirectURL:
    """Test cases for GET /<short_code> endpoint."""
    
    def test_redirect_valid_short_code(self, client):
        """Test redirecting with a valid short code."""
        # First create a short URL
        data = {"url": "https://www.example.com"}
        response = client.post('/api/shorten',
                             data=json.dumps(data),
                             content_type='application/json')
        short_code = response.get_json()["short_code"]
        
        # Test the redirect
        response = client.get(f'/{short_code}')
        assert response.status_code == 302
        assert response.location == "https://www.example.com"
    
    def test_redirect_invalid_short_code(self, client):
        """Test redirecting with an invalid short code."""
        response = client.get('/invalidcode123')
        assert response.status_code == 400
        response_data = response.get_json()
        assert "error" in response_data
        assert "Invalid short code format" in response_data["error"]
    
    def test_redirect_nonexistent_short_code(self, client):
        """Test redirecting with a non-existent but valid format short code."""
        response = client.get('/abc123')
        assert response.status_code == 404
        response_data = response.get_json()
        assert "error" in response_data
        assert "Short code not found" in response_data["error"]
    
    def test_redirect_increments_click_count(self, client):
        """Test that redirecting increments the click count."""
        # Create a short URL
        data = {"url": "https://www.example.com"}
        response = client.post('/api/shorten',
                             data=json.dumps(data),
                             content_type='application/json')
        short_code = response.get_json()["short_code"]
        
        # Check initial stats
        response = client.get(f'/api/stats/{short_code}')
        initial_clicks = response.get_json()["clicks"]
        assert initial_clicks == 0
        
        # Make a redirect
        client.get(f'/{short_code}')
        
        # Check updated stats
        response = client.get(f'/api/stats/{short_code}')
        updated_clicks = response.get_json()["clicks"]
        assert updated_clicks == initial_clicks + 1
    
    def test_multiple_redirects_increment_count(self, client):
        """Test that multiple redirects properly increment the click count."""
        # Create a short URL
        data = {"url": "https://www.example.com"}
        response = client.post('/api/shorten',
                             data=json.dumps(data),
                             content_type='application/json')
        short_code = response.get_json()["short_code"]
        
        # Make multiple redirects
        for i in range(5):
            client.get(f'/{short_code}')
        
        # Check final stats
        response = client.get(f'/api/stats/{short_code}')
        final_clicks = response.get_json()["clicks"]
        assert final_clicks == 5

class TestURLStats:
    """Test cases for GET /api/stats/<short_code> endpoint."""
    
    def test_stats_valid_short_code(self, client):
        """Test getting stats for a valid short code."""
        # Create a short URL
        data = {"url": "https://www.example.com"}
        response = client.post('/api/shorten',
                             data=json.dumps(data),
                             content_type='application/json')
        short_code = response.get_json()["short_code"]
        
        # Get stats
        response = client.get(f'/api/stats/{short_code}')
        assert response.status_code == 200
        
        stats_data = response.get_json()
        assert "url" in stats_data
        assert "clicks" in stats_data
        assert "created_at" in stats_data
        assert stats_data["url"] == "https://www.example.com"
        assert stats_data["clicks"] == 0
        assert stats_data["created_at"] is not None
    
    def test_stats_invalid_short_code(self, client):
        """Test getting stats for an invalid short code format."""
        response = client.get('/api/stats/invalid')
        assert response.status_code == 400
        response_data = response.get_json()
        assert "error" in response_data
        assert "Invalid short code format" in response_data["error"]
    
    def test_stats_nonexistent_short_code(self, client):
        """Test getting stats for a non-existent short code."""
        response = client.get('/api/stats/abc123')
        assert response.status_code == 404
        response_data = response.get_json()
        assert "error" in response_data
        assert "Short code not found" in response_data["error"]
    
    def test_stats_after_clicks(self, client):
        """Test that stats reflect click count after redirects."""
        # Create a short URL
        data = {"url": "https://www.example.com/path"}
        response = client.post('/api/shorten',
                             data=json.dumps(data),
                             content_type='application/json')
        short_code = response.get_json()["short_code"]
        
        # Make some clicks
        for _ in range(3):
            client.get(f'/{short_code}')
        
        # Check stats
        response = client.get(f'/api/stats/{short_code}')
        stats_data = response.get_json()
        assert stats_data["clicks"] == 3
        assert stats_data["url"] == "https://www.example.com/path"

class TestEdgeCases:
    """Test edge cases and error handling."""
    
    def test_different_urls_generate_different_codes(self, client):
        """Test that different URLs generate different short codes."""
        url1 = {"url": "https://www.example1.com"}
        url2 = {"url": "https://www.example2.com"}
        
        response1 = client.post('/api/shorten',
                              data=json.dumps(url1),
                              content_type='application/json')
        response2 = client.post('/api/shorten',
                              data=json.dumps(url2),
                              content_type='application/json')
        
        code1 = response1.get_json()["short_code"]
        code2 = response2.get_json()["short_code"]
        
        assert code1 != code2
    
    def test_same_url_can_generate_new_code(self, client):
        """Test that the same URL can generate a new code each time."""
        url_data = {"url": "https://www.example.com"}
        
        response1 = client.post('/api/shorten',
                              data=json.dumps(url_data),
                              content_type='application/json')
        response2 = client.post('/api/shorten',
                              data=json.dumps(url_data),
                              content_type='application/json')
        
        code1 = response1.get_json()["short_code"]
        code2 = response2.get_json()["short_code"]
        
        # The implementation allows new codes for same URLs
        assert code1 != code2
    
    def test_url_with_special_characters(self, client):
        """Test URL with special characters and query parameters."""
        data = {"url": "https://www.example.com/path?param=value&other=123#fragment"}
        response = client.post('/api/shorten',
                             data=json.dumps(data),
                             content_type='application/json')
        
        assert response.status_code == 201
        short_code = response.get_json()["short_code"]
        
        # Test redirect
        redirect_response = client.get(f'/{short_code}')
        assert redirect_response.status_code == 302
        assert redirect_response.location == data["url"]
