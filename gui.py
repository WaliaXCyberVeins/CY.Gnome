#!/usr/bin/env python3
"""Graphical User Interface for the CY Scanner security scanning tool using a web-based interface."""

import http.server
import socketserver
import json
import threading
import tempfile
import dataclasses
import sys
from pathlib import Path
from urllib.parse import urlparse, parse_qs
from scanner import (
    clone_repo,
    detect_python,
    scan_bandit,
    render_markdown,
    render_json,
    render_text,
)
import webbrowser
import time

PORT = 8765
SCAN_STATE = {
    "is_scanning": False,
    "progress": "Ready",
    "output": "",
    "current_report": None,
    "current_vulns": None,
    "current_repo_label": None,
}


class ScannerRequestHandler(http.server.SimpleHTTPRequestHandler):
    """HTTP request handler for the web GUI."""

    def do_GET(self):
        """Handle GET requests."""
        if self.path == "/":
            self.serve_html()
        elif self.path == "/api/status":
            # Serialize the state, converting Vulnerability objects to dicts
            state_copy = SCAN_STATE.copy()
            state_copy["current_vulns"] = None  # Don't send detailed vulns over API
            self.serve_json({"status": state_copy})
        else:
            self.send_error(404)

    def do_POST(self):
        """Handle POST requests."""
        if self.path == "/api/scan":
            content_length = int(self.headers.get("Content-Length", 0))
            body = self.rfile.read(content_length).decode()
            params = json.loads(body)

            repo_input = params.get("repo_input", "")
            scan_mode = params.get("scan_mode", "local")
            output_format = params.get("output_format", "markdown")
            
            print(f"[DEBUG] Received scan request: repo_input={repo_input}, scan_mode={scan_mode}, output_format={output_format}", file=sys.stderr)

            # Run scan in background thread
            thread = threading.Thread(
                target=self.run_scan,
                args=(repo_input, scan_mode, output_format),
                daemon=True,
            )
            thread.start()

            self.serve_json({"status": "scan started"})
        elif self.path == "/api/export":
            content_length = int(self.headers.get("Content-Length", 0))
            body = self.rfile.read(content_length).decode()
            params = json.loads(body)

            report = SCAN_STATE.get("current_report")
            if report:
                self.serve_json({"report": report, "success": True})
            else:
                self.serve_json({"success": False, "error": "No report to export"})
        else:
            self.send_error(404)

    def run_scan(self, repo_input, scan_mode, output_format):
        """Run the security scan."""
        SCAN_STATE["is_scanning"] = True
        SCAN_STATE["progress"] = "Scanning... please wait"
        SCAN_STATE["output"] = f"Starting scan...\nOriginal input: {repo_input}\nMode: {scan_mode}\n\n"

        tmp_dir = None
        try:
            # Normalize inputs
            scan_mode = str(scan_mode).strip().lower()
            repo_input = str(repo_input).strip().lstrip("/")  # Remove leading slashes
            
            # Auto-detect URL vs path if needed
            if scan_mode not in ("url", "local"):
                scan_mode = "url" if repo_input.startswith(("http://", "https://", "git@")) else "local"
                SCAN_STATE["output"] += f"ℹ Auto-detected mode: {scan_mode}\n"
            
            if scan_mode == "url":
                # Fix common URL mistakes
                repo_input = repo_input.replace("https:/", "https://").replace("http:/", "http://")
                
                # Normalize URL
                if not repo_input.startswith(("http://", "https://", "git@")):
                    # Assume GitHub if no protocol given
                    repo_input = f"https://github.com/{repo_input}"
                    SCAN_STATE["output"] += f"ℹ URL normalized to: {repo_input}\n"
                
                # Ensure .git suffix for GitHub URLs
                if "github.com" in repo_input and not repo_input.endswith(".git"):
                    repo_input = f"{repo_input}.git"
                
                SCAN_STATE["progress"] = "Cloning repository..."
                SCAN_STATE["output"] += f"📥 Cloning from: {repo_input}\n"

                tmp_dir = tempfile.TemporaryDirectory(prefix="ghscan-")
                repo_root = clone_repo(repo_input, Path(tmp_dir.name))
                repo_label = repo_input

                SCAN_STATE["output"] += "✓ Repository cloned successfully\n"
            else:
                repo_root = Path(repo_input).resolve()
                repo_label = str(repo_root)

                if not repo_root.exists():
                    raise Exception(f"Repository path does not exist: {repo_root}")

                SCAN_STATE["output"] += "✓ Repository path verified\n"

            SCAN_STATE["progress"] = "Analyzing repository..."
            vulns = []

            if detect_python(repo_root):
                SCAN_STATE["output"] += "✓ Python files detected, running Bandit...\n"
                bandit_vulns = scan_bandit(repo_root)
                vulns.extend(bandit_vulns)
                SCAN_STATE["output"] += f"✓ Found {len(bandit_vulns)} issues from Bandit\n\n"
            else:
                SCAN_STATE["output"] += "ℹ No Python files detected\n\n"

            # Generate report
            if output_format == "markdown":
                report = render_markdown(repo_label, vulns)
            elif output_format == "json":
                report = render_json(repo_label, vulns)
            else:
                report = render_text(repo_label, vulns)

            SCAN_STATE["output"] += "─" * 70 + "\n\n" + report

            SCAN_STATE["current_report"] = report
            SCAN_STATE["current_vulns"] = vulns
            SCAN_STATE["current_repo_label"] = repo_label
            SCAN_STATE["progress"] = f"✓ Scan completed: {len(vulns)} vulnerabilities found"

        except Exception as e:
            SCAN_STATE["output"] += f"\n❌ Error: {str(e)}\n"
            SCAN_STATE["progress"] = f"Error: {str(e)}"

        finally:
            SCAN_STATE["is_scanning"] = False
            if tmp_dir:
                tmp_dir.cleanup()

    def serve_html(self):
        """Serve the HTML interface."""
        html = """<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>CY.Gnome - Security Scanner</title>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }
        body {
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Oxygen, Ubuntu, Cantarell, sans-serif;
            background: #000000;
            min-height: 100vh;
            padding: 20px;
        }
        .container {
            max-width: 1000px;
            margin: 0 auto;
            background: #0a0a0a;
            border-radius: 12px;
            box-shadow: 0 20px 60px rgba(255, 215, 0, 0.2);
            overflow: hidden;
            border: 2px solid #ffd700;
        }
        .header {
            background: linear-gradient(135deg, #1a1a1a 0%, #2d2d2d 100%);
            border-bottom: 3px solid #ffd700;
            color: #ffd700;
            padding: 40px 20px;
            text-align: center;
        }
        .header h1 {
            font-size: 32px;
            margin-bottom: 10px;
            color: #ffd700;
            text-shadow: 0 0 10px rgba(255, 215, 0, 0.5);
            animation: glow 2s ease-in-out infinite;
        }
        .header p {
            font-size: 16px;
            opacity: 0.9;
            color: #cccccc;
        }
        @keyframes glow {
            0%, 100% { text-shadow: 0 0 10px rgba(255, 215, 0, 0.5); }
            50% { text-shadow: 0 0 20px rgba(255, 215, 0, 0.8); }
        }
        .content {
            padding: 40px;
            background: #0a0a0a;
        }
        .section {
            margin-bottom: 30px;
        }
        .section-title {
            font-size: 18px;
            font-weight: 600;
            color: #ffd700;
            margin-bottom: 15px;
            display: flex;
            align-items: center;
        }
        .section-title::before {
            content: '';
            width: 4px;
            height: 20px;
            background: #ffd700;
            margin-right: 10px;
            border-radius: 2px;
        }
        .form-group {
            margin-bottom: 20px;
        }
        label {
            display: block;
            font-weight: 500;
            color: #ffd700;
            margin-bottom: 8px;
        }
        .radio-group {
            display: flex;
            gap: 20px;
            flex-wrap: wrap;
        }
        .radio-group label {
            display: flex;
            align-items: center;
            margin-bottom: 0;
            cursor: pointer;
        }
        .radio-group label:hover {
            color: #ffed4e;
        }
        input[type="radio"] {
            margin-right: 8px;
            cursor: pointer;
            accent-color: #ffd700;
        }
        input[type="text"],
        select {
            width: 100%;
            padding: 12px;
            border: 2px solid #ffd700;
            background: #1a1a1a;
            color: #ffffff;
            border-radius: 6px;
            font-size: 14px;
            transition: all 0.3s;
        }
        input[type="text"]:focus,
        select:focus {
            outline: none;
            border-color: #ffed4e;
            box-shadow: 0 0 10px rgba(255, 215, 0, 0.3);
        }
        input[type="text"]::placeholder {
            color: #666666;
        }
        select {
            cursor: pointer;
        }
        select option {
            background: #1a1a1a;
            color: #ffd700;
        }
        .input-group {
            display: flex;
            gap: 10px;
        }
        .input-group input {
            flex: 1;
        }
        button {
            padding: 12px 24px;
            border: none;
            border-radius: 6px;
            font-size: 14px;
            font-weight: 600;
            cursor: pointer;
            transition: all 0.3s;
        }
        .btn-primary {
            background: linear-gradient(135deg, #ffd700 0%, #ffed4e 100%);
            color: #000000;
            border: 2px solid #ffd700;
        }
        .btn-primary:hover {
            transform: translateY(-2px);
            box-shadow: 0 10px 25px rgba(255, 215, 0, 0.4);
            background: linear-gradient(135deg, #ffed4e 0%, #ffd700 100%);
        }
        .btn-primary:disabled {
            opacity: 0.5;
            cursor: not-allowed;
            transform: none;
        }
        .btn-secondary {
            background: #1a1a1a;
            color: #ffd700;
            border: 2px solid #ffd700;
        }
        .btn-secondary:hover {
            background: #2d2d2d;
            box-shadow: 0 5px 15px rgba(255, 215, 0, 0.2);
        }
        .btn-secondary:disabled {
            opacity: 0.5;
            cursor: not-allowed;
        }
        .button-group {
            display: flex;
            gap: 10px;
            flex-wrap: wrap;
        }
        .progress {
            padding: 15px;
            background: #1a1a1a;
            border-radius: 6px;
            color: #ffd700;
            font-weight: 500;
            text-align: center;
            margin-bottom: 20px;
            border: 1px solid #ffd700;
        }
        .output {
            background: #0a0a0a;
            color: #ffd700;
            padding: 20px;
            border-radius: 6px;
            font-family: 'Courier New', monospace;
            font-size: 13px;
            max-height: 400px;
            overflow-y: auto;
            white-space: pre-wrap;
            word-wrap: break-word;
            line-height: 1.5;
            border: 1px solid #ffd700;
        }
        .output::-webkit-scrollbar {
            width: 8px;
        }
        .output::-webkit-scrollbar-track {
            background: #1a1a1a;
            border-radius: 4px;
        }
        .output::-webkit-scrollbar-thumb {
            background: #ffd700;
            border-radius: 4px;
        }
        .output::-webkit-scrollbar-thumb:hover {
            background: #ffed4e;
        }
        .empty-state {
            text-align: center;
            color: #666666;
            padding: 40px 20px;
        }
        footer {
            background: #000000;
            color: #ffffff;
            padding: 30px 20px;
            text-align: center;
            border-top: 3px solid #ffd700;
            margin-top: 40px;
            font-size: 14px;
            line-height: 1.8;
        }
        footer .tool-name {
            font-size: 28px;
            font-weight: bold;
            background: linear-gradient(90deg, #ffd700 0%, #ffed4e 50%, #ffd700 100%);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            background-clip: text;
            animation: footerGlow 2s ease-in-out infinite;
            margin-bottom: 15px;
            letter-spacing: 2px;
        }
        @keyframes footerGlow {
            0%, 100% {
                text-shadow: 0 0 15px rgba(255, 215, 0, 0.6);
                opacity: 1;
            }
            50% {
                text-shadow: 0 0 25px rgba(255, 215, 0, 0.9);
                opacity: 1;
            }
        }
        footer .developer-info {
            color: #ffffff;
            margin: 12px 0;
            font-size: 13px;
        }
        footer .developer-info strong {
            color: #ffd700;
            font-weight: bold;
        }
        footer .cyberveins {
            margin-top: 18px;
            padding-top: 18px;
            border-top: 2px solid #ffd700;
            font-style: italic;
            color: #ffd700;
            animation: footerFade 3s ease-in-out infinite;
            font-size: 13px;
        }
        @keyframes footerFade {
            0%, 100% { opacity: 0.7; }
            50% { opacity: 1; }
        }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>CY.Gnome</h1>
            <p>Security Scanner by CyberVeins</p>
        </div>
        
        <div class="content">
            <!-- Repository Selection Section -->
            <div class="section">
                <div class="section-title">Select Repository</div>
                
                <div class="form-group">
                    <label>Scan Mode</label>
                    <div class="radio-group">
                        <label>
                            <input type="radio" name="scan_mode" value="local" checked>
                            Local Path
                        </label>
                        <label>
                            <input type="radio" name="scan_mode" value="url">
                            GitHub URL
                        </label>
                    </div>
                </div>
                
                <div class="form-group">
                    <label for="repo_input">Repository:</label>
                    <div class="input-group">
                        <input type="text" id="repo_input" placeholder="Enter repository path or URL" value="">
                    </div>
                </div>
                
                <div class="form-group">
                    <label for="output_format">Output Format</label>
                    <select id="output_format">
                        <option value="markdown">Markdown</option>
                        <option value="json">JSON</option>
                        <option value="text">Plain Text</option>
                    </select>
                </div>
            </div>
            
            <!-- Controls Section -->
            <div class="section">
                <div class="button-group">
                    <button class="btn-primary" onclick="startScan()" id="scan_btn">Start Scan</button>
                    <button class="btn-secondary" onclick="exportReport()" id="export_btn" disabled>Export Report</button>
                </div>
            </div>
            
            <!-- Progress Section -->
            <div class="section">
                <div class="progress" id="progress">Ready</div>
            </div>
            
            <!-- Output Section -->
            <div class="section">
                <div class="section-title">Scan Results</div>
                <div class="output" id="output">
                    <div class="empty-state">Run a scan to see results here</div>
                </div>
            </div>
        </div>

        <!-- Footer -->
        <footer>
            <div class="tool-name">🔒 CY.Gnome</div>
            <div class="developer-info">
                Developed by <strong>CY202501 - Rakshit Walia</strong>
            </div>
            <div class="developer-info">
                Repository Security Scanning Tool
            </div>
            <div class="cyberveins">
                CY.Gnome by <strong>CyberVeins</strong>
            </div>
        </footer>
    </div>

    <script>
        let currentReport = null;

        async function startScan() {
            const repo = document.getElementById('repo_input').value.trim();
            const scanModeRadio = document.querySelector('input[name="scan_mode"]:checked');
            const scanMode = scanModeRadio ? scanModeRadio.value : 'local';
            const outputFormat = document.getElementById('output_format').value;

            console.log(`Starting scan with: repo=${repo}, mode=${scanMode}, format=${outputFormat}`);

            if (!repo) {
                alert('Please enter a repository path or URL');
                return;
            }

            const scanBtn = document.getElementById('scan_btn');
            const exportBtn = document.getElementById('export_btn');
            scanBtn.disabled = true;
            exportBtn.disabled = true;

            try {
                const payload = {
                    repo_input: repo,
                    scan_mode: scanMode,
                    output_format: outputFormat,
                };
                console.log('Sending payload:', payload);
                
                const response = await fetch('/api/scan', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                    },
                    body: JSON.stringify(payload),
                });

                // Poll for updates
                pollStatus(scanBtn, exportBtn);
            } catch (error) {
                alert('Error starting scan: ' + error.message);
                scanBtn.disabled = false;
            }
        }

        async function pollStatus(scanBtn, exportBtn) {
            const interval = setInterval(async () => {
                try {
                    const response = await fetch('/api/status');
                    const data = await response.json();
                    const state = data.status;

                    document.getElementById('progress').textContent = state.progress;
                    document.getElementById('output').textContent = state.output;

                    // Auto-scroll to bottom
                    const output = document.getElementById('output');
                    output.scrollTop = output.scrollHeight;

                    if (!state.is_scanning) {
                        clearInterval(interval);
                        scanBtn.disabled = false;
                        if (state.current_report) {
                            exportBtn.disabled = false;
                        }
                    }
                } catch (error) {
                    console.error('Error polling status:', error);
                }
            }, 500);
        }

        async function exportReport() {
            try {
                const response = await fetch('/api/export', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                    },
                    body: JSON.stringify({}),
                });

                const data = await response.json();
                if (data.success) {
                    const format = document.getElementById('output_format').value;
                    const ext = format === 'json' ? 'json' : (format === 'markdown' ? 'md' : 'txt');
                    const filename = `security-report.${ext}`;
                    
                    const blob = new Blob([data.report], { type: 'text/plain' });
                    const url = window.URL.createObjectURL(blob);
                    const a = document.createElement('a');
                    a.href = url;
                    a.download = filename;
                    document.body.appendChild(a);
                    a.click();
                    window.URL.revokeObjectURL(url);
                    document.body.removeChild(a);
                    
                    alert('Report exported successfully!');
                } else {
                    alert('Error: ' + data.error);
                }
            } catch (error) {
                alert('Error exporting report: ' + error.message);
            }
        }

        // Update UI when scan mode changes
        document.querySelectorAll('input[name="scan_mode"]').forEach(radio => {
            radio.addEventListener('change', function() {
                const repoInput = document.getElementById('repo_input');
                if (this.value === 'local') {
                    repoInput.placeholder = 'Enter local repository path (e.g., /Users/name/repo)';
                } else {
                    repoInput.placeholder = 'Enter GitHub repository URL (e.g., https://github.com/owner/repo)';
                }
                console.log(`Scan mode changed to: ${this.value}`);
            });
        });

        // Log radio button state on form interaction
        document.getElementById('repo_input').addEventListener('focus', function() {
            const scanMode = document.querySelector('input[name="scan_mode"]:checked').value;
            console.log(`Current scan mode: ${scanMode}`);
        });
    </script>
</body>
</html>
"""
        self.send_response(200)
        self.send_header("Content-type", "text/html; charset=utf-8")
        self.end_headers()
        self.wfile.write(html.encode())

    def serve_json(self, data):
        """Serve JSON response."""
        self.send_response(200)
        self.send_header("Content-type", "application/json")
        self.end_headers()
        self.wfile.write(json.dumps(data).encode())

    def log_message(self, format, *args):
        """Suppress default log messages."""
        return


def main():
    """Run the web GUI application."""
    with socketserver.TCPServer(("", PORT), ScannerRequestHandler) as httpd:
        print(f"🚀 CY.Gnome is running!")
        print(f"📱 Open your browser and go to: http://localhost:{PORT}")
        print(f"Press Ctrl+C to stop the server\n")

        # Open browser automatically
        time.sleep(0.5)
        webbrowser.open(f"http://localhost:{PORT}")

        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\n✋ Server stopped.")


if __name__ == "__main__":
    main()
