"""
Vercel-compatible dashboard API
Serverless function for web dashboard
"""

import os
import sys
import json
from http.server import BaseHTTPRequestHandler
from urllib.parse import parse_qs, urlparse

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

try:
    from database.models import init_db, Gift, MonitoredChannel
    session, engine = init_db()
except Exception as e:
    print(f"Database init error: {e}")
    session = None


class handler(BaseHTTPRequestHandler):
    """API handler for dashboard"""
    
    def do_GET(self):
        """Handle GET requests"""
        try:
            parsed = urlparse(self.path)
            path = parsed.path
            
            # CORS headers
            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.send_header('Access-Control-Allow-Origin', '*')
            self.end_headers()
            
            if not session:
                response = {"error": "Database not initialized"}
                self.wfile.write(json.dumps(response).encode())
                return
            
            # Route handling
            if path == '/api/dashboard/gifts' or path == '/api/dashboard':
                # Get all gifts
                gifts = session.query(Gift).order_by(
                    Gift.discovered_at.desc()
                ).limit(50).all()
                
                response = {
                    "gifts": [gift.to_dict() for gift in gifts],
                    "total": session.query(Gift).count()
                }
            
            elif path == '/api/dashboard/stats':
                # Get statistics
                total = session.query(Gift).count()
                claimed = session.query(Gift).filter_by(claimed=True).count()
                channels = session.query(MonitoredChannel).filter_by(active=True).count()
                
                response = {
                    "total_gifts": total,
                    "claimed": claimed,
                    "unclaimed": total - claimed,
                    "active_channels": channels
                }
            
            else:
                response = {
                    "status": "ok",
                    "endpoints": [
                        "/api/dashboard/gifts",
                        "/api/dashboard/stats"
                    ]
                }
            
            self.wfile.write(json.dumps(response).encode())
            
        except Exception as e:
            self.send_response(500)
            self.send_header('Content-type', 'application/json')
            self.end_headers()
            error = {"error": str(e)}
            self.wfile.write(json.dumps(error).encode())
    
    def do_OPTIONS(self):
        """Handle OPTIONS for CORS"""
        self.send_response(200)
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
        self.end_headers()
