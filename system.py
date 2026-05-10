# system.py - Lightweight for Unisoc
import subprocess
import json
from pathlib import Path
from config import CONTACTS_FILE
import time

class SystemController:
    def __init__(self):
        self.contacts = []
        self._load_contacts()
        self.command_history = []
    
    def _load_contacts(self):
        try:
            if Path(CONTACTS_FILE).exists():
                with open(CONTACTS_FILE, 'r', encoding='utf-8') as f:
                    self.contacts = json.load(f)
        except Exception as e:
            print(f"[System] Error: {e}")
            self.contacts = []
    
    def execute(self, command: str, timeout=20):
        """Lightweight command execution"""
        # Record command
        self.command_history.append({
            'command': command[:100],
            'timestamp': time.time()
        })
        
        if len(self.command_history) > 20:
            self.command_history = self.command_history[-20:]
        
        try:
            # For nmap, use quick scan only
            if 'nmap' in command.lower():
                # Add timing template for speed
                if '-T' not in command:
                    command = command.replace('nmap', 'nmap -T5')
            
            result = subprocess.run(
                command,
                shell=True,
                capture_output=True,
                text=True,
                timeout=timeout,
                executable='/data/data/com.termux/files/usr/bin/bash'
            )
            
            output = result.stdout if result.stdout else result.stderr
            output = output[:2000]  # Limit output size
            
            if result.returncode == 0:
                return output if output else "Done."
            else:
                return f"Error: {output}"
                
        except subprocess.TimeoutExpired:
            return f"Timeout after {timeout}s"
        except Exception as e:
            return f"Error: {e}"
    
    # Simplified methods
    def send_message(self, name: str, message: str):
        contact = next((c for c in self.contacts if c["name"].lower() == name.lower()), None)
        if not contact:
            return f"Contact '{name}' not found"
        
        safe_msg = message.replace('"', '\\"')[:160]  # SMS limit
        cmd = f'termux-sms-send -n {contact["number"]} "{safe_msg}"'
        return self.execute(cmd)
    
    def call_contact(self, name: str):
        contact = next((c for c in self.contacts if c["name"].lower() == name.lower()), None)
        if not contact:
            return f"Contact '{name}' not found"
        return self.execute(f"termux-telephony-call {contact['number']}")
    
    def wifi(self, state: bool):
        cmd = "termux-wifi-enable" if state else "termux-wifi-disable"
        return self.execute(cmd)
    
    def install_pkg(self, package: str):
        if not package:
            return "No package specified"
        return self.execute(f"pkg install -y {package}", timeout=120)
    
    def get_battery(self):
        result = self.execute("termux-battery-status", timeout=5)
        try:
            data = json.loads(result)
            return f"Battery: {data.get('percentage', '?')}%"
        except:
            return result