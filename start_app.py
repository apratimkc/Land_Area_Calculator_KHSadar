"""
Simple server to run the Land Area Calculator web app.
Double-click this file or run: python start_app.py
"""

import http.server
import socketserver
import webbrowser
import os

# Change to the script's directory
os.chdir(os.path.dirname(os.path.abspath(__file__)))

PORT = 8080

Handler = http.server.SimpleHTTPRequestHandler

print(f"Starting Land Area Calculator...")
print(f"Opening browser at http://localhost:{PORT}")
print(f"Press Ctrl+C to stop the server")

# Open browser
webbrowser.open(f'http://localhost:{PORT}/index.html')

# Start server
with socketserver.TCPServer(("", PORT), Handler) as httpd:
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\nServer stopped.")
