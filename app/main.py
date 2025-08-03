# app/main.py

"""
GitHub Copilot, implement all three Flask endpoints as per the prompt above.
Import storage, analytics, and validators.
Ensure clean routing and proper status codes.
"""

from flask import Flask, jsonify, request, redirect
from . import storage, validators, analytics

app = Flask(__name__)

@app.route('/')
def health_check():
    return jsonify({
        "status": "healthy",
        "service": "URL Shortener API"
    })

@app.route('/api/health')
def api_health():
    return jsonify({
        "status": "ok",
        "message": "URL Shortener API is running"
    })

@app.route('/api/shorten', methods=['POST'])
def shorten_url():
    """
    POST /api/shorten
    Accepts JSON: { "url": "https://long-url.com" }
    Validates the URL format.
    Generates a unique 6-character alphanumeric short code.
    Stores mapping in in-memory dictionary.
    Returns: { "short_code": "abc123", "short_url": "http://localhost:5000/abc123" }
    """
    try:
        # Get JSON data from request
        data = request.get_json()
        
        # Validate input
        is_valid, error_message = validators.validate_url_input(data)
        if not is_valid:
            return analytics.create_error_response(error_message, 400)
        
        url = data['url']
        
        # Create short code and store URL
        try:
            short_code = storage.create_short_code(url)
        except RuntimeError as e:
            return analytics.create_error_response(str(e), 500)
        
        # Create response
        response_data = analytics.create_shorten_response(short_code, request.host_url.rstrip('/'))
        return analytics.create_success_response(response_data, 201)
        
    except Exception as e:
        return analytics.create_error_response("Internal server error", 500)

@app.route('/<short_code>')
def redirect_to_url(short_code):
    """
    GET /<short_code>
    Redirects to the original long URL.
    Returns 404 if code not found.
    Increments click count.
    """
    try:
        # Validate short code format (6 alphanumeric characters)
        if not short_code or len(short_code) != 6 or not short_code.isalnum():
            return analytics.create_error_response("Invalid short code format", 400)
        
        # Get original URL
        original_url = storage.get_url(short_code)
        
        if not original_url:
            return analytics.create_error_response("Short code not found", 404)
        
        # Increment click count
        storage.increment_click(short_code)
        
        # Redirect to original URL
        return redirect(original_url)
        
    except Exception as e:
        return analytics.create_error_response("Internal server error", 500)

@app.route('/api/stats/<short_code>')
def get_url_stats(short_code):
    """
    GET /api/stats/<short_code>
    Returns JSON: { "url": ..., "clicks": ..., "created_at": ... }
    """
    try:
        # Validate short code format
        if not short_code or len(short_code) != 6 or not short_code.isalnum():
            return analytics.create_error_response("Invalid short code format", 400)
        
        # Get statistics
        stats_data = storage.get_stats(short_code)
        
        if not stats_data:
            return analytics.create_error_response("Short code not found", 404)
        
        # Format response
        response_data = analytics.format_stats_response(stats_data)
        return analytics.create_success_response(response_data, 200)
        
    except Exception as e:
        return analytics.create_error_response("Internal server error", 500)

@app.errorhandler(404)
def not_found(error):
    return analytics.create_error_response("Endpoint not found", 404)

@app.errorhandler(405)
def method_not_allowed(error):
    return analytics.create_error_response("Method not allowed", 405)

@app.errorhandler(500)
def internal_error(error):
    return analytics.create_error_response("Internal server error", 500)

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)