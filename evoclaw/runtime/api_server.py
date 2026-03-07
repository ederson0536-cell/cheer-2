#!/usr/bin/env python3
"""
Simple API Server for EvoClaw
Receives messages via HTTP and processes them through the runtime
"""

import json
from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import parse_qs
import sys
from pathlib import Path

WORKSPACE = Path("/home/bro/.openclaw/workspace-cheer")
sys.path.insert(0, str(WORKSPACE / "evoclaw" / "runtime"))

from integrated_handler import IntegratedHandler

PORT = 8899

class EvoClawHandler(BaseHTTPRequestHandler):
    """HTTP Handler for EvoClaw"""
    
    handler = IntegratedHandler()
    
    def do_GET(self):
        """Health check"""
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(json.dumps({
            "status": "running",
            "service": "EvoClaw Runtime"
        }).encode())
    
    def do_POST(self):
        """Process message"""
        length = int(self.headers.get("Content-Length", 0))
        body = self.rfile.read(length).decode("utf-8")
        
        # Parse JSON or form data
        try:
            data = json.loads(body)
            message = data.get("message", "")
        except:
            # Try form data
            try:
                params = parse_qs(body)
                message = params.get("message", [""])[0]
            except:
                message = body
        
        # Process through handler
        if message:
            result = self.handler.handle(message)
            response = {
                "success": True,
                "result": result.get("result", result.get("message", ""))
            }
        else:
            response = {"success": False, "error": "No message provided"}
        
        # Send response
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(json.dumps(response, ensure_ascii=False).encode())
    
    def log_message(self, format, *args):
        """Suppress logging"""
        pass


def main():
    """Start server"""
    server = HTTPServer(("", PORT), EvoClawHandler)
    print(f"EvoClaw API Server running on http://localhost:{PORT}")
    print(f"  GET  /health - Health check")
    print(f"  POST /message - Process message")
    print(f"\nExample:")
    print(f"  curl -X POST -d 'message=今天天气怎么样' http://localhost:{PORT}/message")
    
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nShutting down...")
        server.shutdown()


if __name__ == "__main__":
    main()
