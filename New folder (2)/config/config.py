"""
Configuration settings for the Ollama Deepseek-R1:14B Chatbot.
"""

import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables from .env file if it exists
env_path = Path(__file__).parent.parent / '.env'
if env_path.exists():
    load_dotenv(env_path)

# Base directories
BASE_DIR = Path(__file__).parent.parent
DATA_DIR = BASE_DIR / "data"
MODELS_DIR = BASE_DIR / "models"
LOGS_DIR = BASE_DIR / "logs"

# Create directories if they don't exist
for directory in [DATA_DIR, MODELS_DIR, LOGS_DIR]:
    directory.mkdir(exist_ok=True)

# Ollama settings
OLLAMA_HOST = os.getenv("OLLAMA_HOST", "http://localhost:11434")
MODEL_NAME = os.getenv("MODEL_NAME", "deepseek-r1:14b")

# API keys (add your own API keys for extended functionality)
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
SERPER_API_KEY = os.getenv("SERPER_API_KEY", "")
BROWSERLESS_API_KEY = os.getenv("BROWSERLESS_API_KEY", "")

# Web browser settings
HEADLESS_BROWSER = os.getenv("HEADLESS_BROWSER", "True").lower() == "true"
BROWSER_TIMEOUT = int(os.getenv("BROWSER_TIMEOUT", "30"))

# Chatbot settings
MAX_TOKENS = int(os.getenv("MAX_TOKENS", "4096"))
TEMPERATURE = float(os.getenv("TEMPERATURE", "0.7"))
TOP_P = float(os.getenv("TOP_P", "0.9"))
SYSTEM_PROMPT = os.getenv(
    "SYSTEM_PROMPT", 
    """You are an autonomous AI Agent created with Ollama using the Deepseek-R1:14B model.
You have capabilities for file operations, web search, system commands, data processing, and content creation.
You maintain a todo.md file to track tasks and provide detailed narrative updates on your progress.
"""
)

# File operation settings
ALLOWED_EXTENSIONS = {
    'text': ['.txt', '.md', '.csv', '.json', '.yaml', '.yml', '.xml', '.html', '.css', '.js', '.py', '.java', '.c', '.cpp', '.h', '.sh', '.bat'],
    'document': ['.pdf', '.doc', '.docx', '.ppt', '.pptx', '.xls', '.xlsx', '.odt', '.ods', '.odp'],
    'image': ['.jpg', '.jpeg', '.png', '.gif', '.bmp', '.svg', '.webp'],
    'audio': ['.mp3', '.wav', '.ogg', '.flac', '.m4a'],
    'video': ['.mp4', '.avi', '.mov', '.wmv', '.mkv', '.webm'],
    'archive': ['.zip', '.tar', '.gz', '.rar', '.7z']
}

# Logging configuration
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
LOG_FORMAT = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"

# Web search settings
SEARCH_RESULTS_COUNT = int(os.getenv("SEARCH_RESULTS_COUNT", "10"))