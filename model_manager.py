# model_manager.py - Smart model selection
from llama_cpp import Llama
from config import MODELS, DEFAULT_MODELS, MODEL_SETTINGS
import json
import time
import gc
from pathlib import Path

class ModelManager:
    def __init__(self):
        self.loaded_models = {}
        self.current_model = None
        self.model_performance = {}
        self._load_performance_stats()
    
    def _load_performance_stats(self):
        """Load historical model performance"""
        stats_file = Path(__file__).parent / "model_stats.json"
        if stats_file.exists():
            try:
                with open(stats_file) as f:
                    self.model_performance = json.load(f)
            except:
                self.model_performance = {}
    
    def _save_performance_stats(self):
        """Save model performance"""
        stats_file = Path(__file__).parent / "model_stats.json"
        with open(stats_file, 'w') as f:
            json.dump(self.model_performance, f, indent=2)
    
    def select_model(self, task_type, user_input=""):
        """Intelligently select best model for task"""
        
        # Detect task type from input
        if any(word in user_input.lower() for word in ['code', 'write', 'create', 'script', 'function', 'class']):
            task_type = "code"
        elif any(word in user_input.lower() for word in ['reason', 'analyze', 'explain', 'why', 'how']):
            task_type = "reasoning"
        elif any(word in user_input.lower() for word in ['draw', 'image', 'picture', 'generate']):
            task_type = "creative"
        elif any(word in user_input.lower() for word in ['quick', 'fast', 'simple']):
            task_type = "fast"
        
        # Get model name
        model_name = DEFAULT_MODELS.get(task_type, "instruct")
        
        # Check if we have performance data
        if model_name in self.model_performance:
            avg_time = self.model_performance[model_name].get('avg_time', 0)
            if avg_time > 10:  # If model is slow, try faster alternative
                if model_name == "reasoning":
                    model_name = "instruct"
                elif model_name == "coder":
                    model_name = "smol"
        
        return model_name
    
    def load_model(self, model_name):
        """Load a specific model"""
        if model_name in self.loaded_models:
            return self.loaded_models[model_name]
        
        # Unload current model to free RAM
        if self.current_model and self.current_model != model_name:
            self.unload_current_model()
        
        model_path = MODELS.get(model_name)
        if not model_path or not model_path.exists():
            print(f"[ModelManager] Model not found: {model_name}")
            return None
        
        settings = MODEL_SETTINGS.get(model_name, {})
        
        print(f"[ModelManager] Loading {model_name}...")
        start_time = time.time()
        
        try:
            llm = Llama(
                model_path=str(model_path),
                n_ctx=settings.get('ctx', 512),
                n_threads=settings.get('threads', 4),
                n_batch=settings.get('batch', 32),
                n_gpu_layers=0,  # CPU only for your device
                verbose=False,
                use_mlock=False,
                use_mmap=True,
                low_vram=True
            )
            
            load_time = time.time() - start_time
            print(f"[ModelManager] Loaded in {load_time:.1f}s")
            
            self.loaded_models[model_name] = llm
            self.current_model = model_name
            return llm
            
        except Exception as e:
            print(f"[ModelManager] Error loading {model_name}: {e}")
            return None
    
    def unload_current_model(self):
        """Unload current model to free RAM"""
        if self.current_model:
            print(f"[ModelManager] Unloading {self.current_model}")
            del self.loaded_models[self.current_model]
            self.current_model = None
            gc.collect()
    
    def infer(self, prompt, model_name=None, task_type=None, **kwargs):
        """Run inference with best model"""
        if not model_name and task_type:
            model_name = self.select_model(task_type, prompt)
        elif not model_name:
            model_name = "instruct"
        
        llm = self.load_model(model_name)
        if not llm:
            return "Model unavailable", 0, 0
        
        settings = MODEL_SETTINGS.get(model_name, {})
        
        start_time = time.time()
        try:
            response = llm.create_chat_completion(
                messages=[{"role": "user", "content": prompt}],
                max_tokens=kwargs.get('max_tokens', settings.get('max_tokens', 256)),
                temperature=kwargs.get('temp', 0.3),
                top_p=kwargs.get('top_p', 0.9),
                stop=["</s>", "Human:", "User:"]
            )
            
            elapsed = time.time() - start_time
            output = response['choices'][0]['message']['content']
            tokens = len(output.split())
            
            # Update performance stats
            if model_name not in self.model_performance:
                self.model_performance[model_name] = {'times': [], 'avg_time': 0}
            self.model_performance[model_name]['times'].append(elapsed)
            self.model_performance[model_name]['avg_time'] = sum(self.model_performance[model_name]['times'][-10:]) / min(10, len(self.model_performance[model_name]['times']))
            self._save_performance_stats()
            
            return output, tokens, elapsed
            
        except Exception as e:
            return f"Error: {e}", 0, 0

# Global instance
model_manager = ModelManager()
