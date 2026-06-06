import json
import random
import time
from http.server import BaseHTTPRequestHandler, HTTPServer
import urllib.parse
import os

# State to hold global settings
app_state = {
    "is_ray_tracing": True,
    "active_material": None,
    "impulse_response": "Current Room (Default)",
    "loopback_cap": 75,
    "solver_active": False,
    "camera_active": True
}

class AcousticServer(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == '/api/metrics':
            self.send_response(200)
            self.send_header('Content-Type', 'application/json')
            self.send_header('Access-Control-Allow-Origin', '*')
            self.end_headers()
            
            # Generate somewhat realistic, dynamic acoustic metrics
            rt60 = round(random.uniform(1.20, 1.35), 2)
            dsp_load = random.randint(38, 48)
            
            response = {
                "rt60": rt60,
                "dsp_load": dsp_load,
                "state": app_state
            }
            self.wfile.write(json.dumps(response).encode('utf-8'))
        
        elif self.path == '/' or self.path == '/index.html':
            self.send_response(200)
            self.send_header('Content-Type', 'text/html')
            self.end_headers()
            # Fallback for serving the file directly if the user goes to http://localhost:8000
            file_path = 'Acoustic_Architect_Prototype.html'
            if os.path.exists(file_path):
                with open(file_path, 'rb') as f:
                    self.wfile.write(f.read())
            else:
                self.wfile.write(b"Frontend file Acoustic_Architect_Prototype.html not found.")
        else:
            self.send_error(404, "Not Found")

    def do_POST(self):
        global app_state
        if self.path == '/api/settings':
            content_length = int(self.headers.get('Content-Length', 0))
            if content_length > 0:
                post_data = self.rfile.read(content_length)
                try:
                    data = json.loads(post_data.decode('utf-8'))
                    # Update specific keys
                    for key in data:
                        app_state[key] = data[key]
                        print(f"Backend updated state: {key} -> {data[key]}")
                    
                    self.send_response(200)
                    self.send_header('Content-Type', 'application/json')
                    self.send_header('Access-Control-Allow-Origin', '*')
                    self.end_headers()
                    
                    self.wfile.write(json.dumps({"status": "success", "state": app_state}).encode('utf-8'))
                except Exception as e:
                    print("Error parsing JSON:", e)
                    self.send_error(400, "Bad Request")
            else:
                self.send_error(400, "Bad Request - No body")
        else:
            self.send_error(404, "Not Found")

    def do_OPTIONS(self):
        self.send_response(200)
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
        self.end_headers()

def run(server_class=HTTPServer, handler_class=AcousticServer, port=8000):
    server_address = ('', port)
    httpd = server_class(server_address, handler_class)
    print(f'\n======================================================')
    print(f'Starting Acoustic Architect backend on port {port}')
    print(f'Open your browser at: http://localhost:{port}')
    print(f'Waiting for frontend connections...')
    print(f'Press Ctrl+C to stop.')
    print(f'======================================================\n')
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        pass
    httpd.server_close()
    print('Server stopped.')

if __name__ == '__main__':
    run()
