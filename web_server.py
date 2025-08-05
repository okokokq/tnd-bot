from flask import Flask, render_template, jsonify
import os
from datetime import datetime, timezone
from match_manager import MatchManager

def create_web_server():
    """Create and configure the Flask web server"""
    app = Flask(__name__)
    match_manager = MatchManager()
    
    @app.route('/')
    def index():
        """Main dashboard page"""
        return render_template('index.html')
    
    @app.route('/api/status')
    def api_status():
        """API endpoint for bot status"""
        try:
            total_matches = match_manager.get_total_matches()
            active_matches = match_manager.get_active_matches_count()
            
            return jsonify({
                'status': 'online',
                'bot_name': 'TND Bot',
                'uptime': 'Running',
                'total_matches': total_matches,
                'active_matches': active_matches,
                'last_updated': datetime.now(timezone.utc).isoformat(),
                'version': '1.0.0'
            })
        except Exception as e:
            return jsonify({
                'status': 'error',
                'error': str(e)
            }), 500
    
    @app.route('/api/matches')
    def api_matches():
        """API endpoint for active matches"""
        try:
            matches = match_manager.get_active_matches()
            return jsonify({
                'matches': matches,
                'count': len(matches)
            })
        except Exception as e:
            return jsonify({
                'error': str(e)
            }), 500
    
    return app
