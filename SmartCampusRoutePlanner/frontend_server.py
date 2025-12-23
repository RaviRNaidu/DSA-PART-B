"""
Simple HTTP Server for Frontend Testing
Serves the Smart Campus Route Planner frontend
"""

import http.server
import socketserver
import os
import sys
from pathlib import Path

# Change to frontend directory
frontend_dir = Path(__file__).parent / 'frontend'
os.chdir(frontend_dir)

PORT = 8000

class MyHTTPRequestHandler(http.server.SimpleHTTPRequestHandler):
    def end_headers(self):
        # Add CORS headers
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
        super().end_headers()
    
    def log_message(self, format, *args):
        # Custom logging
        sys.stderr.write("[%s] %s\n" % (self.log_date_time_string(), format % args))

try:
    Handler = MyHTTPRequestHandler
    with socketserver.TCPServer(("", PORT), Handler) as httpd:
        print("\n" + "="*60)
        print("Smart Campus Route Planner - Frontend Server")
        print("="*60)
        print(f"\n[OK] Frontend server starting on http://localhost:{PORT}")
        print(f"[OK] Serving files from: {frontend_dir}")
        print(f"\n[OK] Make sure the API server is running:")
        print("     python api.py")
        print(f"\n[OK] Open your browser and go to:")
        print(f"     http://localhost:{PORT}")
        print("\n" + "="*60 + "\n")
        
        httpd.serve_forever()
except KeyboardInterrupt:
    print("\n[OK] Server stopped")
    sys.exit(0)
except OSError as e:
    print(f"[ERROR] Could not start server: {e}")
    if "Address already in use" in str(e):
        print(f"Port {PORT} is already in use. Try another port.")
    sys.exit(1)
