"""
Configuration and environment variables for Autonomous Dev Agent
Using Google Gemini API
"""
import os
from dotenv import load_dotenv

load_dotenv()

# API Keys - GEMINI
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
E2B_API_KEY = os.getenv("E2B_API_KEY")
LANGSMITH_API_KEY = os.getenv("LANGSMITH_API_KEY")

# Model Configuration - Gemini 2.5 Flash
LLM_MODEL = os.getenv("LLM_MODEL", "gemini-2.5-flash")
LLM_TEMPERATURE = float(os.getenv("LLM_TEMPERATURE", "0.7"))
LLM_MAX_TOKENS = int(os.getenv("LLM_MAX_TOKENS", "4096"))

# Database Configuration
DATABASE_PATH = os.getenv("DATABASE_PATH", "./langgraph.db")
SQLITE_URL = f"sqlite:///{DATABASE_PATH}"

# Agent Configuration
MAX_RETRIES = int(os.getenv("MAX_RETRIES", "3"))
AGENT_TIMEOUT = int(os.getenv("AGENT_TIMEOUT", "300"))  # 5 minutes per agent

# E2B Sandbox Configuration
E2B_TIMEOUT = int(os.getenv("E2B_TIMEOUT", "60"))  # seconds for code execution

# UI Configuration
STREAMLIT_PORT = int(os.getenv("STREAMLIT_PORT", "8501"))
FASTAPI_PORT = int(os.getenv("FASTAPI_PORT", "8000"))

# Logging
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")

# Node names in graph (for routing)
AGENT_NODES = {
    "pm": "pm_agent",
    "architect": "architect_agent",
    "coder": "coder_agent",
    "reviewer": "reviewer_agent",
    "tester": "tester_agent",
    "critic": "critic_agent",
}

# API endpoints
API_BASE_URL = os.getenv("API_BASE_URL", "http://localhost:8000")

# Gemini API Configuration
GEMINI_TEMPERATURE = LLM_TEMPERATURE
GEMINI_MAX_TOKENS = LLM_MAX_TOKENS
GEMINI_MODEL = LLM_MODEL
