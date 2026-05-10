# config.py - Multi-model configuration
from pathlib import Path

BASE = Path(__file__).parent

# Model paths - Your collection
MODELS = {
    "coder": BASE / "../models/qwen2.5-coder-1.5b-instruct-q4_k_m.gguf",      # Best for code/actions
    "instruct": BASE / "../models/qwen2.5-1.5b-instruct-q4_k_m.gguf",         # Best for chat
    "reasoning": BASE / "../models/OpenReasoning-Nemotron-1.5B-Q4_K_M.gguf",  # Best for complex tasks
    "smol": BASE / "../models/smollm2-1.7b-instruct-q4_k_m.gguf",             # Best for speed
    "sd": BASE / "../models/sd-v1-5-pruned-emaonly-Q4_0.gguf",                # Image generation
}

# Default model for each task type
DEFAULT_MODELS = {
    "chat": "instruct",           # Conversational
    "code": "coder",              # Code generation
    "reasoning": "reasoning",     # Complex reasoning
    "fast": "smol",              # Quick responses
    "creative": "sd",            # Image generation
}

# Performance settings per model
MODEL_SETTINGS = {
    "coder": {"ctx": 1024, "threads": 2, "batch": 64, "max_tokens": 512},
    "instruct": {"ctx": 512, "threads": 2, "batch": 32, "max_tokens": 256},
    "reasoning": {"ctx": 1024, "threads": 2, "batch": 64, "max_tokens": 1024},
    "smol": {"ctx": 256, "threads": 4, "batch": 128, "max_tokens": 128},
    "sd": {"ctx": 77, "threads": 2, "batch": 1, "max_tokens": 77},  # Stable Diffusion
}

# File paths
MEMORY_FILE = BASE / "memory.json"
CONTACTS_FILE = BASE / "contacts.json"
IMAGE_DATA_FILE = BASE / "imageData.json"
CACHE_FILE = BASE / "cache.json"
PROJECTS_DIR = BASE / "projects"
WORKSPACE_DIR = Path("/sdcard/jarvis_workspace")

# Performance
DEFAULT_CTX = 512
DEFAULT_THREADS = 2
DEFAULT_BATCH = 32
MAX_TOKENS = 256
TEMP = 0.3
TOP_P = 0.9
REPEAT_PENALTY = 1.5

# Autonomous features
AUTO_INSTALL_PACKAGES = True
AUTO_FIX_COMMANDS = True
AUTO_LEARN_FROM_HISTORY = True
MAX_COMMAND_HISTORY = 100