# autonomous_tasks.py - Background autonomous tasks
import threading
import time
import subprocess
from datetime import datetime
from typing import Callable, Dict, Any

class AutonomousTaskManager:
    def __init__(self, agent):
        self.agent = agent
        self.tasks = []
        self.running = True
        self.task_history = []
    
    def start_background_tasks(self):
        """Start all background tasks"""
        tasks = [
            self.network_monitor,
            self.system_health_monitor,
            self.memory_cleanup,
            self.auto_backup
        ]
        
        for task in tasks:
            thread = threading.Thread(target=task, daemon=True)
            thread.start()
            self.tasks.append(thread)
        
        print(f"[Tasks] Started {len(tasks)} background tasks")
    
    def network_monitor(self):
        """Monitor network connectivity"""
        last_status = None
        while self.running:
            time.sleep(60)  # Check every minute
            
            try:
                result = subprocess.run("ping -c 1 8.8.8.8", shell=True, capture_output=True, timeout=5)
                is_connected = result.returncode == 0
                
                if is_connected != last_status:
                    status = "connected" if is_connected else "disconnected"
                    print(f"[Network] Device {status}")
                    last_status = is_connected
                    
                    # Log network change
                    self.task_history.append({
                        'task': 'network_monitor',
                        'status': status,
                        'time': datetime.now().isoformat()
                    })
            except:
                pass
    
    def system_health_monitor(self):
        """Monitor system health"""
        while self.running:
            time.sleep(300)  # Every 5 minutes
            
            try:
                # Check battery
                result = subprocess.run("termux-battery-status", shell=True, capture_output=True, text=True)
                if result.returncode == 0:
                    import json
                    data = json.loads(result.stdout)
                    battery_level = data.get('percentage', 100)
                    
                    if battery_level < 15:
                        print(f"[Alert] Low battery: {battery_level}%")
                    elif battery_level < 5:
                        print(f"[Critical] Very low battery: {battery_level}%")
                
                # Check storage
                result = subprocess.run("df -h /data", shell=True, capture_output=True, text=True)
                if result.returncode == 0:
                    lines = result.stdout.split('\n')
                    if len(lines) > 1:
                        parts = lines[1].split()
                        if len(parts) >= 5:
                            used_percent = parts[4].replace('%', '')
                            if int(used_percent) > 90:
                                print(f"[Alert] Storage almost full: {used_percent}%")
                
            except Exception as e:
                print(f"[Health Monitor Error] {e}")
    
    def memory_cleanup(self):
        """Periodic memory cleanup"""
        while self.running:
            time.sleep(600)  # Every 10 minutes
            
            try:
                if self.agent:
                    # Clear cache if needed
                    if hasattr(self.agent, 'memory'):
                        stats = self.agent.memory.get_stats()
                        if stats['cache_size'] > 100:
                            self.agent.memory.clear_cache()
                            print("[Cleanup] Cache cleared")
                
                # Run garbage collection
                import gc
                gc.collect()
                
            except Exception as e:
                print(f"[Cleanup Error] {e}")
    
    def auto_backup(self):
        """Auto backup important data"""
        while self.running:
            time.sleep(3600)  # Every hour
            
            try:
                backup_dir = self.agent.workspace / "backups"
                backup_dir.mkdir(exist_ok=True)
                
                # Backup memory
                if hasattr(self.agent, 'memory'):
                    backup_file = backup_dir / f"memory_backup_{int(time.time())}.json"
                    import json
                    with open(backup_file, 'w') as f:
                        json.dump({
                            'timestamp': datetime.now().isoformat(),
                            'memory': self.agent.memory.data
                        }, f)
                    
                    # Keep only last 10 backups
                    backups = sorted(backup_dir.glob("memory_backup_*.json"))
                    for old_backup in backups[:-10]:
                        old_backup.unlink()
                
            except Exception as e:
                print(f"[Backup Error] {e}")
    
    def schedule_task(self, name: str, func: Callable, interval: int, **kwargs):
        """Schedule a custom task"""
        def run():
            while self.running:
                try:
                    func(**kwargs)
                except Exception as e:
                    print(f"[Task {name} Error] {e}")
                time.sleep(interval)
        
        thread = threading.Thread(target=run, daemon=True)
        thread.start()
        self.tasks.append(thread)
        print(f"[Tasks] Scheduled: {name} (every {interval}s)")
    
    def stop(self):
        """Stop all background tasks"""
        self.running = False
        print("[Tasks] Stopping all background tasks")
    
    def get_task_status(self) -> dict:
        """Get status of all tasks"""
        return {
            'active_tasks': len([t for t in self.tasks if t.is_alive()]),
            'total_tasks': len(self.tasks),
            'history_count': len(self.task_history),
            'last_events': self.task_history[-5:] if self.task_history else []
        }