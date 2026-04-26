# -*- coding: utf-8 -*-
"""
Mock API Server for GitHub Branch Selector Testing.

This server provides endpoints to:
1. Return success responses with branch lists
2. Return failure responses
3. Delay responses (for testing race conditions)

Usage:
    python mock_api_server.py
"""

import threading
import time
from flask import Flask, jsonify, request
from werkzeug.serving import make_server

app = Flask(__name__)

class MockApiServer:
    """
    A controllable mock API server for testing.
    
    Allows:
    - Setting response delays
    - Setting success/failure modes
    - Tracking request counts
    """
    
    def __init__(self, port=5001):
        self.port = port
        self.server = None
        self.server_thread = None
        
        self._response_delay = 0
        self._should_fail = False
        self._fail_reason = "Mock failure"
        self._request_count = 0
        self._last_url = None
        self._lock = threading.Lock()
        
        @app.route('/mock/api/get_git_branches')
        def get_git_branches():
            with self._lock:
                self._request_count += 1
                self._last_url = request.args.get('url', '')
            
            if self._response_delay > 0:
                time.sleep(self._response_delay)
            
            with self._lock:
                should_fail = self._should_fail
                fail_reason = self._fail_reason
                last_url = self._last_url
            
            if should_fail:
                return jsonify({
                    'success': False,
                    'reason': fail_reason
                })
            
            if 'repo1' in last_url:
                branches = [
                    {'name': 'main', 'commit': {'sha': 'abc123'}},
                    {'name': 'feature1', 'commit': {'sha': 'def456'}},
                    {'name': 'develop', 'commit': {'sha': 'ghi789'}}
                ]
            elif 'repo2' in last_url:
                branches = [
                    {'name': 'master', 'commit': {'sha': '123abc'}},
                    {'name': 'feature2', 'commit': {'sha': '456def'}}
                ]
            else:
                branches = [
                    {'name': 'main', 'commit': {'sha': 'main123'}}
                ]
            
            return jsonify({
                'success': True,
                'result': branches
            })
        
        @app.route('/mock/reset')
        def reset():
            with self._lock:
                self._response_delay = 0
                self._should_fail = False
                self._fail_reason = "Mock failure"
                self._request_count = 0
                self._last_url = None
            return jsonify({'status': 'reset'})
        
        @app.route('/mock/config')
        def config():
            with self._lock:
                self._response_delay = float(request.args.get('delay', 0))
                self._should_fail = request.args.get('fail', 'false').lower() == 'true'
                self._fail_reason = request.args.get('reason', 'Mock failure')
            return jsonify({
                'delay': self._response_delay,
                'should_fail': self._should_fail,
                'fail_reason': self._fail_reason
            })
        
        @app.route('/mock/status')
        def status():
            with self._lock:
                return jsonify({
                    'request_count': self._request_count,
                    'last_url': self._last_url,
                    'delay': self._response_delay,
                    'should_fail': self._should_fail
                })
        
        @app.route('/')
        def index():
            return "Mock API Server Running"
    
    def start(self):
        """Start the server in a background thread."""
        self.server = make_server('127.0.0.1', self.port, app)
        self.server_thread = threading.Thread(target=self.server.serve_forever)
        self.server_thread.daemon = True
        self.server_thread.start()
        time.sleep(0.2)
    
    def stop(self):
        """Stop the server."""
        if self.server:
            self.server.shutdown()
            self.server = None
    
    @property
    def base_url(self):
        return f"http://127.0.0.1:{self.port}"
    
    @property
    def api_url(self):
        return f"{self.base_url}/mock/api/get_git_branches"


if __name__ == '__main__':
    print("Starting mock API server on port 5001...")
    server = MockApiServer(port=5001)
    server.start()
    print(f"Server running at {server.base_url}")
    print(f"API endpoint: {server.api_url}")
    print("\nAvailable endpoints:")
    print("  GET /mock/api/get_git_branches?url=<repo_url>")
    print("  GET /mock/config?delay=<seconds>&fail=<true|false>&reason=<message>")
    print("  GET /mock/status")
    print("  GET /mock/reset")
    print("\nPress Ctrl+C to stop")
    
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\nStopping server...")
        server.stop()
