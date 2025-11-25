
import os
from dotenv import load_dotenv

load_dotenv()

# Ollama Configuration
OLLAMA_HOST = os.getenv("OLLAMA_HOST", "http://localhost:11434")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "llama3")

# Server Configuration
MCP_PORT = int(os.getenv("MCP_PORT", "3000"))
DEBUG = os.getenv("DEBUG", "False").lower() == "true"

# Timeout Configuration
FETCH_TIMEOUT = 10  
OLLAMA_TIMEOUT = 60  

# Prompt Configuration
CRO_ANALYSIS_TEMP = 0.3  
CRO_ANALYSIS_MAX_TOKENS = 1000

print(f"✓ Config loaded: Using {OLLAMA_MODEL} on {OLLAMA_HOST}")