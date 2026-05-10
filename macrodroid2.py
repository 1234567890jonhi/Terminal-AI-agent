# macrodroid2.py - Full Android automation via MacroDroid
import requests
import socket
import time
import os
import json
import subprocess
from datetime import datetime
from typing import Optional, Dict, Any, Tuple

# ===============================
# CONFIGURATION
# ===============================
LETTERS = {
    'a': 'a', 'b': 'b', 'c': 'c', 'd': 'd', 'e': 'e', 'f': 'f', 'g': 'g',
    'h': 'h', 'i': 'i', 'j': 'j', 'k': 'k', 'l': 'l', 'm': 'm', 'n': 'n',
    'o': 'o', 'p': 'p', 'q': 'q', 'r': 'r', 's': 's', 't': 't', 'u': 'u',
    'v': 'v', 'w': 'w', 'x': 'x', 'y': 'y', 'z': 'z',
    'A': 'A', 'B': 'B', 'C': 'C', 'D': 'D', 'E': 'E', 'F': 'F', 'G': 'G',
    'H': 'H', 'I': 'I', 'J': 'J', 'K': 'K', 'L': 'L', 'M': 'M', 'N': 'N',
    'O': 'O', 'P': 'P', 'Q': 'Q', 'R': 'R', 'S': 'S', 'T': 'T', 'U': 'U',
    'V': 'V', 'W': 'W', 'X': 'X', 'Y': 'Y', 'Z': 'Z',
    '0': '0', '1': '1', '2': '2', '3': '3', '4': '4',
    '5': '5', '6': '6', '7': '7', '8': '8', '9': '9',
    ' ': ' ', '.': '.', ',': ',', '?': '?', '!': '!',
    '@': '@', '#': '#', '$': '$', '%': '%', '&': '&', '*': '*',
    '(': '(', ')': ')', '-': '-', '_': '_', '=': '=', '+': '+',
    '[': '[', ']': ']', '{': '{', '}': '}', '\\': '\\', '|': '|',
    ';': ';', ':': ':', "'": "'", '"': '"', '<': '<', '>': '>',
    '/': '/', '`': '`', '~': '~'
}

APPS = {
    "settings": "com.android.settings",
    "chrome": "com.android.chrome",
    "messages": "com.google.android.apps.messaging",
    "phone": "com.google.android.dialer",
    "camera": "com.android.camera",
    "whatsapp": "com.whatsapp",
    "telegram": "org.telegram.messenger",
    "telegram x": "org.thunderdog.challegram",
    "discord": "com.discord",
    "twitter": "com.twitter.android",
    "reddit": "com.reddit.frontpage",
    "youtube": "com.google.android.youtube",
    "spotify": "com.spotify.music",
    "netflix": "com.netflix.mediaclient",
    "termux": "com.termux",
    "files": "com.google.android.apps.nbu.files",
    "gallery": "com.google.android.apps.photos",
    "calculator": "com.google.android.calculator",
    "calendar": "com.google.android.calendar",
    "contacts": "com.google.android.contacts",
}

UDP_IP = "127.0.0.1"
UDP_PORT = 9876
UDP_TIMEOUT = 10
WEBHOOK_URL = "http://localhost:8080/macrodroid"

# ===============================
# CORE COMMUNICATION
# ===============================

class MacroDroidBridge:
    def __init__(self, webhook_url: str = WEBHOOK_URL, udp_ip: str = UDP_IP, udp_port: int = UDP_PORT):
        self.webhook_url = webhook_url
        self.udp_ip = udp_ip
        self.udp_port = udp_port
        self.last_response = None
        self.connected = False
        self._test_connection()
    
    def _test_connection(self):
        """Test if MacroDroid is responding"""
        try:
            # Try to send a ping
            result = self.send_via_webhook({"command": "ping"})
            self.connected = result
            if result:
                print("[MacroDroid] Connected successfully")
            else:
                print("[MacroDroid] Warning: Could not connect. Make sure MacroDroid webhook is running")
        except:
            self.connected = False
            print("[MacroDroid] Warning: MacroDroid not detected. UI automation will be limited")
    
    def send_via_webhook(self, data: Dict[str, Any]) -> bool:
        """Send command to MacroDroid via webhook"""
        try:
            r = requests.post(self.webhook_url, json=data, timeout=5)
            return r.status_code in (200, 201, 204)
        except Exception as e:
            print(f"[Webhook Error] {e}")
            return False
    
    def wait_for_udp_response(self, timeout: int = UDP_TIMEOUT) -> Optional[str]:
        """Wait for UDP response from MacroDroid"""
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        try:
            s.bind((self.udp_ip, self.udp_port))
            s.settimeout(timeout)
            msg, addr = s.recvfrom(65535)
            self.last_response = msg.decode("utf-8")
            return self.last_response
        except socket.timeout:
            return None
        except Exception as e:
            print(f"[UDP Error] {e}")
            return None
        finally:
            s.close()
    
    def execute(self, command: str, wait: bool = True, timeout: int = UDP_TIMEOUT) -> Optional[str]:
        """Execute any MacroDroid command and optionally wait for response"""
        data = {"command": command}
        if not self.send_via_webhook(data):
            return None
        if wait:
            return self.wait_for_udp_response(timeout)
        return "sent"

# ===============================
# ANDROID AUTOMATION CLASS
# ===============================

class AndroidAutomation:
    def __init__(self):
        self.bridge = MacroDroidBridge()
        self.screen_width = 1080  # Default, will update
        self.screen_height = 2400  # Default, will update
        self._get_screen_size()
    
    def _get_screen_size(self):
        """Get actual screen dimensions"""
        try:
            result = subprocess.run("wm size", shell=True, capture_output=True, text=True)
            if result.returncode == 0:
                size_line = result.stdout.strip()
                if 'x' in size_line:
                    size = size_line.split()[-1]
                    self.screen_width, self.screen_height = map(int, size.split('x'))
        except:
            pass
    
    # ===============================
    # BASIC TOUCH ACTIONS
    # ===============================
    
    def click(self, x: int, y: int):
        """Tap at coordinates"""
        self.bridge.send_via_webhook({"command": "tap", "x": x, "y": y})
    
    def long_press(self, x: int, y: int, duration: int = 1000):
        """Long press at coordinates"""
        self.bridge.send_via_webhook({"command": "longPress", "x": x, "y": y, "duration": duration})
    
    def swipe(self, x1: int, y1: int, x2: int, y2: int, duration: int = 300):
        """Swipe gesture"""
        data = {"command": "swipe", "x1": x1, "y1": y1, "x2": x2, "y2": y2, "duration": duration}
        self.bridge.send_via_webhook(data)
    
    def double_tap(self, x: int, y: int):
        """Double tap"""
        self.click(x, y)
        time.sleep(0.1)
        self.click(x, y)
    
    # ===============================
    # APP CONTROL
    # ===============================
    
    def open_app(self, app_name: str) -> bool:
        """Open an app by name"""
        try:
            app_package = APPS.get(app_name.lower())
            if not app_package:
                # Try to find by partial match
                for key, value in APPS.items():
                    if app_name.lower() in key:
                        app_package = value
                        break
                if not app_package:
                    print(f"[MacroDroid] App not found: {app_name}")
                    return False
            
            self.bridge.send_via_webhook({"command": "openApp", "appName": app_package})
            time.sleep(2)  # Wait for app to open
            return True
        except Exception as e:
            print(f"[MacroDroid] Error opening app: {e}")
            return False
    
    def close_app(self, app_name: str):
        """Close an app"""
        app_package = APPS.get(app_name.lower(), app_name)
        self.bridge.send_via_webhook({"command": "closeApp", "appName": app_package})
    
    def go_home(self):
        """Go to home screen"""
        self.bridge.send_via_webhook({"command": "key", "key": "home"})
    
    def go_back(self):
        """Go back"""
        self.bridge.send_via_webhook({"command": "key", "key": "back"})
    
    def open_recents(self):
        """Open recent apps"""
        self.bridge.send_via_webhook({"command": "key", "key": "recent"})
    
    # ===============================
    # TEXT INPUT
    # ===============================
    
    def type_text(self, text: str, delay: float = 0.05):
        """Type text character by character"""
        for char in text:
            if char in LETTERS:
                self.bridge.send_via_webhook({"command": "type", "text": LETTERS[char]})
            else:
                # Try to paste for unsupported chars
                self.paste_text(char)
            time.sleep(delay)
    
    def paste_text(self, text: str):
        """Paste text (for special characters)"""
        # Copy to clipboard first
        self.bridge.send_via_webhook({"command": "setClipboard", "text": text})
        time.sleep(0.1)
        self.bridge.send_via_webhook({"command": "paste"})
    
    def clear_text(self, length: int = 100):
        """Clear text field"""
        for _ in range(length):
            self.bridge.send_via_webhook({"command": "key", "key": "delete"})
    
    # ===============================
    # SCREEN INTERACTION
    # ===============================
    
    def take_screenshot(self, filename: str = None) -> Optional[str]:
        """Take screenshot and return path"""
        if not filename:
            filename = f"screenshot_{int(time.time())}.png"
        
        self.bridge.send_via_webhook({"command": "screenshot", "filename": filename})
        time.sleep(1)
        return f"/sdcard/Pictures/{filename}"
    
    def get_screen_info(self) -> Optional[Dict]:
        """Get current screen content and UI elements"""
        self.bridge.send_via_webhook({"command": "screen"})
        response = self.bridge.wait_for_udp_response()
        if response:
            try:
                return json.loads(response)
            except:
                return {"text": response, "raw": True}
        return None
    
    def get_text_from_screen(self) -> Optional[str]:
        """Extract all text from current screen"""
        info = self.get_screen_info()
        if info and "text" in info:
            return info["text"]
        return None
    
    def find_text(self, text: str, timeout: int = 5) -> Optional[Dict]:
        """Find text on screen and return coordinates"""
        self.bridge.send_via_webhook({"command": "findText", "value": text})
        response = self.bridge.wait_for_udp_response(timeout)
        if response:
            try:
                return json.loads(response)
            except:
                return {"found": response, "x": -1, "y": -1}
        return None
    
    def click_on_text(self, text: str, timeout: int = 5) -> bool:
        """Find text on screen and click it"""
        result = self.find_text(text, timeout)
        if result and "x" in result and "y" in result and result["x"] >= 0:
            self.click(result["x"], result["y"])
            return True
        return False
    
    def wait_for_text(self, text: str, timeout: int = 10) -> bool:
        """Wait for text to appear on screen"""
        for i in range(timeout):
            if self.find_text(text, timeout=1):
                return True
            time.sleep(1)
        return False
    
    # ===============================
    # SCROLLING ACTIONS
    # ===============================
    
    def scroll_down(self, times: int = 1):
        """Scroll down multiple times"""
        center_x = self.screen_width // 2
        for _ in range(times):
            self.swipe(center_x, self.screen_height - 200, center_x, 200, 300)
            time.sleep(0.5)
    
    def scroll_up(self, times: int = 1):
        """Scroll up multiple times"""
        center_x = self.screen_width // 2
        for _ in range(times):
            self.swipe(center_x, 200, center_x, self.screen_height - 200, 300)
            time.sleep(0.5)
    
    def scroll_to_text(self, text: str, max_scrolls: int = 10) -> bool:
        """Scroll until text is found"""
        for i in range(max_scrolls):
            if self.find_text(text, timeout=1):
                return True
            self.scroll_down()
            time.sleep(1)
        return False
    
    # ===============================
    # NOTIFICATION & SYSTEM
    # ===============================
    
    def expand_notifications(self):
        """Expand notification shade"""
        self.swipe(0, 0, 0, self.screen_height // 2, 300)
    
    def expand_quick_settings(self):
        """Expand quick settings (requires two-finger swipe or double swipe)"""
        self.expand_notifications()
        time.sleep(0.5)
        self.scroll_down()
    
    def set_brightness(self, level: int):
        """Set screen brightness (0-255)"""
        self.bridge.send_via_webhook({"command": "brightness", "value": level})
    
    def set_volume(self, level: int, stream: str = "media"):
        """Set volume level (0-100)"""
        self.bridge.send_via_webhook({"command": "volume", "stream": stream, "value": level})
    
    # ===============================
    # FILE OPERATIONS
    # ===============================
    
    def write_file(self, path: str, filename: str, content: str):
        """Write content to file"""
        data = {"command": "writeTo", "path": path, "file": filename, "data": content}
        self.bridge.send_via_webhook(data)
    
    def read_file(self, path: str, filename: str) -> Optional[str]:
        """Read file content"""
        data = {"command": "readFile", "path": path, "file": filename}
        self.bridge.send_via_webhook(data)
        return self.bridge.wait_for_udp_response()
    
    def edit_file(self, path: str, filename: str, content: str):
        """Edit existing file"""
        data = {"command": "editFile", "path": path, "file": filename, "data": content}
        self.bridge.send_via_webhook(data)
    
    # ===============================
    # TELEGRAM SPECIFIC
    # ===============================
    
    def open_telegram(self):
        """Open Telegram app"""
        return self.open_app("telegram")
    
    def open_telegram_chat(self, chat_name: str):
        """Open specific Telegram chat"""
        self.open_telegram()
        time.sleep(2)
        
        # Click search
        self.click_on_text("Search")
        time.sleep(1)
        
        # Type chat name
        self.type_text(chat_name)
        time.sleep(2)
        
        # Click on chat
        self.click_on_text(chat_name)
        return True
    
    def send_telegram_message(self, chat_name: str, message: str):
        """Send message to Telegram chat"""
        self.open_telegram_chat(chat_name)
        time.sleep(1)
        
        # Click message input
        self.click_on_text("Message")
        time.sleep(0.5)
        
        # Type message
        self.type_text(message)
        time.sleep(0.5)
        
        # Send
        self.bridge.send_via_webhook({"command": "key", "key": "enter"})
        return True
    
    # ===============================
    # WHATSAPP SPECIFIC
    # ===============================
    
    def open_whatsapp(self):
        """Open WhatsApp"""
        return self.open_app("whatsapp")
    
    def send_whatsapp_message(self, contact: str, message: str):
        """Send WhatsApp message"""
        self.open_whatsapp()
        time.sleep(2)
        
        # Click new chat
        self.click_on_text("New chat")
        time.sleep(1)
        
        # Type contact name
        self.type_text(contact)
        time.sleep(2)
        
        # Click contact
        self.click_on_text(contact)
        time.sleep(1)
        
        # Type message
        self.type_text(message)
        time.sleep(0.5)
        
        # Send
        self.bridge.send_via_webhook({"command": "key", "key": "enter"})
        return True

# ===============================
# TEST & MAIN
# ===============================

if __name__ == "__main__":
    print("Testing Android Automation...")
    android = AndroidAutomation()
    
    # Test basic actions
    print("1. Going home...")
    android.go_home()
    time.sleep(1)
    
    print("2. Opening settings...")
    android.open_app("settings")
    time.sleep(2)
    
    print("3. Taking screenshot...")
    screenshot = android.take_screenshot()
    print(f"   Screenshot saved: {screenshot}")
    
    print("✅ Test complete!")