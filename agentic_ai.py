# agentic_ai.py - Full agentic capabilities with multi-model support
import subprocess
import os
import json
import re
import time
import threading
import shutil
from pathlib import Path
from datetime import datetime
from model_manager import model_manager
from macrodroid2 import AndroidAutomation

class AgenticAI:
    def __init__(self):
        self.android = AndroidAutomation()
        self.workspace = Path("/sdcard/jarvis_workspace")
        self.workspace.mkdir(exist_ok=True, parents=True)
        self.projects_dir = self.workspace / "projects"
        self.projects_dir.mkdir(exist_ok=True)
        self.saved_paths = {}
        self.current_path = self.workspace
        self.command_history = []
        self.installed_packages = set()
        self.knowledge_base = {}
        self.tasks = []
        self._load_state()
        self._load_installed_packages()
    
    def _load_state(self):
        """Load saved state"""
        state_file = self.workspace / "agent_state.json"
        if state_file.exists():
            try:
                with open(state_file) as f:
                    data = json.load(f)
                    self.saved_paths = data.get('paths', {})
                    self.knowledge_base = data.get('knowledge', {})
            except:
                pass
    
    def _save_state(self):
        """Save agent state"""
        state_file = self.workspace / "agent_state.json"
        with open(state_file, 'w') as f:
            json.dump({
                'paths': self.saved_paths,
                'knowledge': self.knowledge_base,
                'last_updated': datetime.now().isoformat()
            }, f, indent=2)
    
    def _load_installed_packages(self):
        """Track installed packages"""
        try:
            result = subprocess.run("pkg list-installed", shell=True, capture_output=True, text=True)
            for line in result.stdout.split('\n'):
                if '/' in line:
                    pkg = line.split('/')[0].strip()
                    self.installed_packages.add(pkg)
        except:
            pass
    
    def _ensure_package(self, package):
        """Auto-install missing packages"""
        if package in self.installed_packages:
            return True
        
        print(f"[Auto-Install] Installing {package}...")
        result = subprocess.run(f"pkg install -y {package}", shell=True, capture_output=True, text=True)
        
        if result.returncode == 0:
            self.installed_packages.add(package)
            return True
        return False
    
    def _get_local_ip(self):
        """Get local IP address"""
        try:
            result = subprocess.run("termux-wifi-connectioninfo", shell=True, capture_output=True, text=True)
            if result.returncode == 0:
                data = json.loads(result.stdout)
                return data.get('ip', '192.168.1.1')
        except:
            pass
        
        result = subprocess.run("ip addr show wlan0", shell=True, capture_output=True, text=True)
        ip_match = re.search(r'inet (\d+\.\d+\.\d+\.\d+)', result.stdout)
        if ip_match:
            return ip_match.group(1)
        
        return "192.168.1.1"
    
    # ===============================
    # PATH & PROJECT MANAGEMENT
    # ===============================
    
    def save_path(self, name: str, path: str = None):
        if path is None:
            path = str(self.current_path)
        self.saved_paths[name] = path
        self._save_state()
        return f"✅ Saved '{name}' -> {path}"
    
    def goto(self, name_or_path: str):
        if name_or_path in self.saved_paths:
            target = Path(self.saved_paths[name_or_path])
        else:
            target = Path(name_or_path)
        
        if target.exists() and target.is_dir():
            os.chdir(target)
            self.current_path = target
            return f"📁 Moved to: {target}"
        return f"❌ Path not found: {name_or_path}"
    
    def list_paths(self):
        if not self.saved_paths:
            return "No saved paths"
        output = "📂 Saved Paths:\n"
        for name, path in self.saved_paths.items():
            output += f"  • {name}: {path}\n"
        return output
    
    def create_project(self, name, project_type="web"):
        """Create a new project with full structure"""
        project_dir = self.projects_dir / name
        project_dir.mkdir(exist_ok=True)
        
        templates = {
            "web": {
                "index.html": f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{name}</title>
    <link rel="stylesheet" href="style.css">
</head>
<body>
    <h1>{name}</h1>
    <p>Created by Jarvis AI at {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
    <script src="script.js"></script>
</body>
</html>""",
                "style.css": f"""/* {name} Styles */
body {{
    font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
    margin: 0;
    padding: 20px;
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    color: white;
    min-height: 100vh;
}}
h1 {{
    text-align: center;
}}""",
                "script.js": f"""// {name} JavaScript
console.log('{name} loaded');"""
            },
            "python": {
                "main.py": f"""#!/usr/bin/env python3
# {name} - Created by Jarvis AI
# Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

def main():
    print("Welcome to {name}!")
    print("=" * 40)
    # Your code here

if __name__ == "__main__":
    main()
""",
                "requirements.txt": "# Dependencies for this project\n",
                "README.md": f"# {name}\n\nCreated by Jarvis AI\n\n## Description\n\n## Usage\n\n```bash\npython main.py\n```\n"
            },
            "react": {
                "package.json": f"""{{
  "name": "{name}",
  "version": "1.0.0",
  "private": true,
  "dependencies": {{
    "react": "^18.2.0",
    "react-dom": "^18.2.0"
  }},
  "scripts": {{
    "start": "react-scripts start",
    "build": "react-scripts build"
  }}
}}""",
                "src/App.js": f"""import React from 'react';

function App() {{
  return (
    <div className="App">
      <h1>{name}</h1>
      <p>Created by Jarvis AI</p>
    </div>
  );
}}

export default App;"""
            },
            "flask": {
                "app.py": f"""from flask import Flask, render_template, jsonify
import datetime

app = Flask(__name__)

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/api/status')
def status():
    return jsondict({{"status": "running", "project": "{name}"}})

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
""",
                "templates/index.html": f"""<!DOCTYPE html>
<html>
<head>
    <title>{name}</title>
</head>
<body>
    <h1>{name}</h1>
    <p>Flask app by Jarvis AI</p>
</body>
</html>"""
            }
        }
        
        if project_type not in templates:
            return f"Unknown project type: {project_type}. Available: web, python, react, flask"
        
        for filename, content in templates[project_type].items():
            filepath = project_dir / filename
            filepath.parent.mkdir(exist_ok=True)
            filepath.write_text(content)
        
        self.save_path(name, str(project_dir))
        
        return f"""
✅ Project '{name}' created successfully!

📁 Location: {project_dir}
📂 Type: {project_type}
💾 Saved as: '{name}'

📦 Created files:
{chr(10).join(['  • ' + f for f in templates[project_type].keys()])}

Quick start:
  • goto {name}
  • cd {name}
  • Open index.html or run python main.py
"""
    
    # ===============================
    # NETWORK & SYSTEM
    # ===============================
    
    def smart_scan(self, target=None, scan_type="full"):
        """Intelligent network scanning with multiple scan types"""
        if not self._ensure_package("nmap"):
            return "❌ Failed to install nmap"
        
        if not target:
            my_ip = self._get_local_ip()
            network = '.'.join(my_ip.split('.')[:-1]) + '.0/24'
            target = network
        
        output = f"""
╔══════════════════════════════════════════════════════════════╗
║                    NETWORK SCAN RESULTS                      ║
╚══════════════════════════════════════════════════════════════╝

🌐 Target: {target}
🔍 Scan type: {scan_type.upper()}
📡 Started at: {datetime.now().strftime('%H:%M:%S')}

"""
        
        if scan_type == "quick":
            result = subprocess.run(f"nmap -sn {target}", shell=True, capture_output=True, text=True, timeout=30)
            hosts = re.findall(r'Nmap scan report for (\d+\.\d+\.\d+\.\d+)', result.stdout)
            output += f"📡 Active hosts: {len(hosts)}\n\n"
            for host in hosts[:5]:
                output += f"  • {host}\n"
        
        elif scan_type == "ports":
            result = subprocess.run(f"nmap -p- --min-rate=1000 -T4 {target}", shell=True, capture_output=True, text=True, timeout=120)
            open_ports = re.findall(r'(\d+)/tcp\s+open', result.stdout)
            output += f"🔓 Open ports found: {len(open_ports)}\n\n"
            for port in open_ports[:20]:
                output += f"  • Port {port}\n"
        
        else:  # full scan
            # Ping scan
            result = subprocess.run(f"nmap -sn {target}", shell=True, capture_output=True, text=True, timeout=30)
            hosts = re.findall(r'Nmap scan report for (\d+\.\d+\.\d+\.\d+)', result.stdout)
            output += f"📡 Active hosts: {len(hosts)}\n\n"
            
            for host in hosts[:10]:
                output += f"┌── 📱 {host}\n"
                port_result = subprocess.run(f"nmap -p 22,80,443,8080,3306,5432,8000,3000 -T4 {host}", 
                                            shell=True, capture_output=True, text=True, timeout=30)
                open_ports = re.findall(r'(\d+)/tcp\s+open', port_result.stdout)
                if open_ports:
                    output += f"│  🔓 Open ports: {', '.join(open_ports)}\n"
                else:
                    output += "│  🔒 No common ports open\n"
                output += "└──\n"
        
        output += f"\n✅ Scan completed at {datetime.now().strftime('%H:%M:%S')}"
        return output
    
    def setup_server(self, port=8000, server_type="python"):
        """Setup web server with auto-reload"""
        server_dir = self.current_path / "server"
        server_dir.mkdir(exist_ok=True)
        
        if server_type == "python":
            index_file = server_dir / "index.html"
            index_file.write_text(f"""
<!DOCTYPE html>
<html>
<head>
    <title>Jarvis Server</title>
    <style>
        body {{ font-family: monospace; text-align: center; padding: 50px; background: #0a0e27; color: #00ff88; }}
        h1 {{ font-size: 3em; }}
        .info {{ background: rgba(0,255,136,0.1); padding: 20px; border-radius: 10px; }}
    </style>
</head>
<body>
    <h1>🤖 Jarvis AI Server</h1>
    <div class="info">
        <p>✅ Server running on port {port}</p>
        <p>📁 {server_dir}</p>
        <p>🕒 Started: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
    </div>
</body>
</html>
            """)
            
            def run():
                subprocess.run(f"cd {server_dir} && python -m http.server {port}", shell=True)
            
            thread = threading.Thread(target=run, daemon=True)
            thread.start()
            
            return f"""
╔══════════════════════════════════════════════════════════╗
║                   WEB SERVER ACTIVE                      ║
╚══════════════════════════════════════════════════════════╝

🌐 Type: Python HTTP Server
📍 Port: {port}
📁 Directory: {server_dir}
🔗 Local: http://localhost:{port}
📱 Network: http://{self._get_local_ip()}:{port}

✅ Server running in background
"""
        
        elif server_type == "live":
            # Live reload server
            if not self._ensure_package("nodejs"):
                return "Need Node.js for live server"
            
            subprocess.Popen(f"cd {server_dir} && npx live-server --port={port}", shell=True)
            return f"✅ Live server started on port {port} with auto-reload"
        
        return f"Unknown server type: {server_type}"
    
    # ===============================
    # INTELLIGENT COMMAND EXECUTION
    # ===============================
    
    def execute_command(self, command: str, auto_fix=True):
        """Execute command with intelligent error handling"""
        print(f"[Exec] {command}")
        
        try:
            result = subprocess.run(command, shell=True, capture_output=True, text=True, timeout=60)
            output = result.stdout if result.stdout else result.stderr
            
            # Log for learning
            self.command_history.append({
                'command': command,
                'success': result.returncode == 0,
                'output': output[:200],
                'timestamp': datetime.now().isoformat()
            })
            
            if len(self.command_history) > 100:
                self.command_history = self.command_history[-100:]
            
            # Auto-fix common errors
            if result.returncode != 0 and auto_fix and self._can_fix_error(command, output):
                fixed_cmd = self._fix_command(command, output)
                if fixed_cmd and fixed_cmd != command:
                    print(f"[Auto-Fix] Retrying: {fixed_cmd}")
                    return self.execute_command(fixed_cmd, auto_fix=False)
            
            if not output:
                output = "✅ Command executed successfully"
            
            return output[:2000]
            
        except subprocess.TimeoutExpired:
            return "⏰ Command timed out after 60 seconds"
        except Exception as e:
            return f"❌ Error: {e}"
    
    def _can_fix_error(self, command, error_output):
        """Check if error is fixable"""
        error_lower = error_output.lower()
        return any(phrase in error_lower for phrase in [
            'not found', 'no such file', 'permission denied', 'command not found'
        ])
    
    def _fix_command(self, command, error_output):
        """Attempt to fix command"""
        error_lower = error_output.lower()
        
        if 'not found' in error_lower or 'command not found' in error_lower:
            # Try to install missing command
            cmd_parts = command.split()
            if cmd_parts:
                pkg_name = cmd_parts[0]
                if self._ensure_package(pkg_name):
                    return command
        
        return None
    
    # ===============================
    # ANDROID AUTOMATION (Enhanced)
    # ===============================
    
    def automate_telegram(self, action, target=None, message=None):
        """Full Telegram automation"""
        if action == "open":
            self.android.open_app("telegram")
            time.sleep(2)
            return "✅ Telegram opened"
        
        elif action == "open_group":
            self.android.open_app("telegram")
            time.sleep(2)
            self.android.click_on_text("Search")
            time.sleep(1)
            self.android.type_text(target)
            time.sleep(2)
            self.android.click_on_text(target)
            return f"✅ Opened group: {target}"
        
        elif action == "send":
            self.automate_telegram("open_group", target)
            time.sleep(1)
            self.android.click_on_text("Message")
            time.sleep(0.5)
            self.android.type_text(message)
            time.sleep(0.5)
            self.android.press_key("enter")
            return f"✅ Message sent to {target}"
        
        elif action == "scroll":
            for _ in range(target if isinstance(target, int) else 5):
                self.android.swipe(500, 1000, 500, 500, 300)
                time.sleep(0.5)
            return "✅ Scrolled"
        
        return "Unknown action"
    
    def get_screen_content(self):
        """Get current screen content as text"""
        return self.android.get_screen_info()
    
    # ===============================
    # AI-POWERED FEATURES
    # ===============================
    
    def smart_chat(self, user_input, context=None):
        """Intelligent chat with model routing"""
        model_name = model_manager.select_model("chat", user_input)
        prompt = f"User: {user_input}\nAssistant: "
        
        if context:
            prompt = f"Context: {context}\n{prompt}"
        
        response, tokens, elapsed = model_manager.infer(prompt, model_name=model_name)
        return response
    
    def generate_code(self, description, language="python"):
        """Generate code using coder model"""
        prompt = f"""Generate {language} code for: {description}
        
Requirements:
- Complete, working code
- Include comments
- Handle errors
- Output ONLY code, no explanations

Code:"""
        
        code, tokens, elapsed = model_manager.infer(prompt, model_name="coder")
        return code
    
    def analyze_data(self, data, analysis_type="summary"):
        """Analyze data using reasoning model"""
        prompt = f"""Analyze this data and provide {analysis_type}:
{data}

Analysis:"""
        
        analysis, tokens, elapsed = model_manager.infer(prompt, model_name="reasoning")
        return analysis
    
    # ===============================
    # SYSTEM MONITORING
    # ===============================
    
    def get_system_status(self):
        """Get comprehensive system status"""
        # RAM info
        ram = subprocess.run("free -h", shell=True, capture_output=True, text=True).stdout
        
        # Storage
        storage = subprocess.run("df -h /data", shell=True, capture_output=True, text=True).stdout
        
        # Battery
        battery = subprocess.run("termux-battery-status", shell=True, capture_output=True, text=True).stdout
        try:
            battery_data = json.loads(battery)
            battery_status = f"{battery_data.get('percentage', '?')}% - {battery_data.get('status', 'Unknown')}"
        except:
            battery_status = battery.strip()
        
        # Network
        ip = self._get_local_ip()
        
        # Model status
        models_status = {}
        for name, path in model_manager.MODELS.items():
            models_status[name] = path.exists()
        
        return f"""
╔══════════════════════════════════════════════════════════════╗
║                    SYSTEM STATUS REPORT                      ║
╚══════════════════════════════════════════════════════════════╝

🔋 BATTERY: {battery_status}
💾 RAM:
{ram}
💿 STORAGE:
{storage}
🌐 NETWORK:
  • Local IP: {ip}
  • Gateway: {'.'.join(ip.split('.')[:-1]) + '.1'}

🤖 MODELS:
{chr(10).join([f'  • {name}: {"✅" if exists else "❌"}' for name, exists in models_status.items()])}

📊 STATS:
  • Saved paths: {len(self.saved_paths)}
  • Command history: {len(self.command_history)}
  • Installed packages: {len(self.installed_packages)}
  • Projects: {len(list(self.projects_dir.glob('*')))}

📁 Current path: {self.current_path}
"""
    
    # ===============================
    # TASK SCHEDULING
    # ===============================
    
    def schedule_task(self, command, delay_seconds):
        """Schedule a task to run later"""
        def run_task():
            time.sleep(delay_seconds)
            result = self.execute_command(command)
            print(f"\n[Scheduled Task] {command}\nResult: {result}")
        
        thread = threading.Thread(target=run_task, daemon=True)
        thread.start()
        self.tasks.append({'command': command, 'delay': delay_seconds, 'time': datetime.now()})
        
        return f"✅ Task scheduled: '{command}' in {delay_seconds} seconds"
    
    def list_tasks(self):
        if not self.tasks:
            return "No scheduled tasks"
        
        output = "📋 Scheduled Tasks:\n"
        for i, task in enumerate(self.tasks, 1):
            output += f"  {i}. {task['command']} (in {task['delay']}s, scheduled at {task['time'].strftime('%H:%M:%S')})\n"
        return output
    
    # ===============================
    # KNOWLEDGE BASE
    # ===============================
    
    def learn(self, topic, information):
        """Store information in knowledge base"""
        self.knowledge_base[topic] = {
            'info': information,
            'learned_at': datetime.now().isoformat(),
            'accessed': 0
        }
        self._save_state()
        return f"✅ Learned about '{topic}'"
    
    def recall(self, topic):
        """Recall stored information"""
        if topic in self.knowledge_base:
            self.knowledge_base[topic]['accessed'] += 1
            return self.knowledge_base[topic]['info']
        return f"I don't know about '{topic}' yet. Teach me using 'learn {topic} [info]'"
    
    def search_knowledge(self, query):
        """Search knowledge base"""
        results = []
        for topic, data in self.knowledge_base.items():
            if query.lower() in topic.lower() or query.lower() in data['info'].lower():
                results.append(f"• {topic}: {data['info'][:100]}")
        
        if results:
            return "🔍 Found:\n" + "\n".join(results[:5])
        return "No matches found"