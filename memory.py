# memory.py - Enhanced memory with vector storage
import json
import hashlib
from pathlib import Path
from datetime import datetime
from collections import deque
import numpy as np
from config import MEMORY_FILE, IMAGE_DATA_FILE, CACHE_FILE

class MemoryManager:
    def __init__(self):
        self.memory_file = MEMORY_FILE
        self.image_file = IMAGE_DATA_FILE
        self.cache_file = Path(CACHE_FILE) if 'CACHE_FILE' in dir() else Path(__file__).parent / "cache.json"
        
        # Memory limits for your device
        self.max_chat_history = 100
        self.max_short_term = 50
        self.max_images = 30
        self.max_cache_size = 200
        
        self.data = {}
        self.image_data = {}
        self.cache = {}
        self.short_term_memory = deque(maxlen=self.max_short_term)
        self.long_term_memory = {}
        self.embeddings_cache = {}
        
        self._load_all()
    
    def _load_all(self):
        """Load all memory files"""
        self._load()
        self._load_images()
        self._load_cache()
        self._load_long_term()
    
    def _load(self):
        if self.memory_file.exists():
            try:
                self.data = json.loads(self.memory_file.read_text(encoding='utf-8'))
            except Exception:
                self.data = {"chat_history": [], "preferences": {}}
        else:
            self.data = {"chat_history": [], "preferences": {}}
    
    def _load_images(self):
        if self.image_file.exists():
            try:
                all_images = json.loads(self.image_file.read_text(encoding='utf-8'))
                # Limit image storage
                if len(all_images) > self.max_images:
                    all_images = dict(list(all_images.items())[-self.max_images:])
                self.image_data = all_images
            except Exception:
                self.image_data = {}
    
    def _load_cache(self):
        if self.cache_file.exists():
            try:
                self.cache = json.loads(self.cache_file.read_text(encoding='utf-8'))
                # Clean old cache
                current_time = datetime.now().timestamp()
                self.cache = {k: v for k, v in self.cache.items() 
                             if current_time - v.get('timestamp', 0) < 3600}
            except Exception:
                self.cache = {}
    
    def _load_long_term(self):
        """Load long-term memory"""
        lt_file = Path(__file__).parent / "long_term_memory.json"
        if lt_file.exists():
            try:
                self.long_term_memory = json.loads(lt_file.read_text(encoding='utf-8'))
            except:
                self.long_term_memory = {}
    
    def _save_all(self):
        """Save all memory files"""
        self._save()
        self._save_images()
        self._save_cache()
        self._save_long_term()
    
    def _save(self):
        try:
            self.memory_file.write_text(json.dumps(self.data, indent=2), encoding='utf-8')
        except Exception as e:
            print(f"[Memory Error] {e}")
    
    def _save_images(self):
        try:
            # Limit before saving
            if len(self.image_data) > self.max_images:
                self.image_data = dict(list(self.image_data.items())[-self.max_images:])
            self.image_file.write_text(json.dumps(self.image_data, indent=2), encoding='utf-8')
        except Exception as e:
            print(f"[Image Memory Error] {e}")
    
    def _save_cache(self):
        try:
            # Limit cache size
            if len(self.cache) > self.max_cache_size:
                self.cache = dict(list(self.cache.items())[-self.max_cache_size:])
            self.cache_file.write_text(json.dumps(self.cache, indent=2), encoding='utf-8')
        except Exception as e:
            print(f"[Cache Error] {e}")
    
    def _save_long_term(self):
        lt_file = Path(__file__).parent / "long_term_memory.json"
        try:
            lt_file.write_text(json.dumps(self.long_term_memory, indent=2), encoding='utf-8')
        except Exception as e:
            print(f"[Long Term Memory Error] {e}")
    
    # ===============================
    # CHAT MEMORY
    # ===============================
    
    def add_chat(self, user_input: str, ai_output: str, context: dict = None):
        """Add chat to memory with context"""
        chat_entry = {
            "user": user_input[:500],
            "ai": ai_output[:1000],
            "timestamp": datetime.now().isoformat(),
            "context": context or {}
        }
        
        # Add to short term
        self.short_term_memory.append(chat_entry)
        
        # Add to persistent history
        if "chat_history" not in self.data:
            self.data["chat_history"] = []
        self.data["chat_history"].append(chat_entry)
        
        # Limit history size
        if len(self.data["chat_history"]) > self.max_chat_history:
            # Move old chats to long-term
            old_chats = self.data["chat_history"][:-self.max_chat_history]
            for chat in old_chats:
                self._add_to_long_term(chat)
            self.data["chat_history"] = self.data["chat_history"][-self.max_chat_history:]
        
        self._save()
    
    def _add_to_long_term(self, chat_entry):
        """Summarize and store in long-term memory"""
        # Simple summarization (can be enhanced with AI)
        summary = f"User asked about {chat_entry['user'][:50]}..."
        key = f"chat_{datetime.now().timestamp()}"
        self.long_term_memory[key] = {
            "summary": summary,
            "original": chat_entry,
            "accessed": 0
        }
        self._save_long_term()
    
    def get_chat_history(self, limit: int = 20) -> list:
        """Get recent chat history"""
        return list(self.short_term_memory)[-limit:]
    
    def get_relevant_context(self, query: str, limit: int = 5) -> str:
        """Get relevant context from history"""
        # Simple keyword matching (can be enhanced with embeddings)
        query_words = set(query.lower().split())
        relevant = []
        
        for chat in reversed(self.short_term_memory):
            chat_text = f"{chat['user']} {chat['ai']}".lower()
            if any(word in chat_text for word in query_words):
                relevant.append(chat)
                if len(relevant) >= limit:
                    break
        
        if relevant:
            context = "Previous relevant conversation:\n"
            for chat in relevant:
                context += f"User: {chat['user'][:100]}\nAI: {chat['ai'][:100]}\n\n"
            return context
        return ""
    
    # ===============================
    # IMAGE MEMORY
    # ===============================
    
    def add_image_embedding(self, name: str, emb_data: dict):
        """Store image embedding"""
        self.image_data[name] = {
            **emb_data,
            "accessed": 0,
            "created": datetime.now().isoformat()
        }
        self._save_images()
    
    def get_image_embedding(self, name: str) -> dict:
        """Get image embedding"""
        if name in self.image_data:
            self.image_data[name]["accessed"] += 1
            return self.image_data[name]
        return None
    
    def all_image_embeddings(self) -> dict:
        return self.image_data
    
    def search_images(self, query: str) -> list:
        """Search images by OCR text"""
        results = []
        query_lower = query.lower()
        for name, data in self.image_data.items():
            ocr_text = data.get("ocr_text", "").lower()
            if query_lower in ocr_text:
                results.append({
                    "name": name,
                    "file": data.get("file"),
                    "snippet": ocr_text[:100]
                })
        return results
    
    # ===============================
    # CACHE
    # ===============================
    
    def get_cache(self, key: str, max_age: int = 300) -> dict:
        """Get cached response (default 5 min)"""
        cache_key = hashlib.md5(key.encode()).hexdigest()
        if cache_key in self.cache:
            entry = self.cache[cache_key]
            if datetime.now().timestamp() - entry.get("timestamp", 0) < max_age:
                return entry.get("data")
        return None
    
    def set_cache(self, key: str, data: dict):
        """Cache response"""
        cache_key = hashlib.md5(key.encode()).hexdigest()
        self.cache[cache_key] = {
            "data": data,
            "timestamp": datetime.now().timestamp()
        }
        self._save_cache()
    
    def clear_cache(self):
        """Clear all cache"""
        self.cache = {}
        self._save_cache()
    
    # ===============================
    # PREFERENCES
    # ===============================
    
    def get_preference(self, key: str, default=None):
        """Get user preference"""
        return self.data.get("preferences", {}).get(key, default)
    
    def set_preference(self, key: str, value):
        """Set user preference"""
        if "preferences" not in self.data:
            self.data["preferences"] = {}
        self.data["preferences"][key] = value
        self._save()
    
    # ===============================
    # MEMORY MAINTENANCE
    # ===============================
    
    def cleanup(self):
        """Clean up old memory"""
        # Clear old cache
        self.clear_cache()
        
        # Reduce short-term if too large
        while len(self.short_term_memory) > self.max_short_term:
            old = self.short_term_memory.popleft()
            self._add_to_long_term(old)
        
        # Reduce images
        if len(self.image_data) > self.max_images:
            # Remove least accessed
            sorted_images = sorted(self.image_data.items(), key=lambda x: x[1].get("accessed", 0))
            for name, _ in sorted_images[:len(self.image_data) - self.max_images]:
                del self.image_data[name]
            self._save_images()
        
        self._save_all()
    
    def get_stats(self) -> dict:
        """Get memory statistics"""
        return {
            "short_term_count": len(self.short_term_memory),
            "long_term_count": len(self.long_term_memory),
            "images_count": len(self.image_data),
            "cache_size": len(self.cache),
            "chat_history": len(self.data.get("chat_history", []))
        }