import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    # IBM WatsonX Configuration
    WATSONX_API_KEY = os.getenv("WATSONX_API_KEY", "aqc4vFZ4XbRqRfbc8MgJDugG53-eSPnDtFFSoTMPkuaH")
    WATSONX_PROJECT_ID = os.getenv("WATSONX_PROJECT_ID", "0052baaa-0cc5-4de9-8076-3ea0c1c8e1e8")
    WATSONX_URL = os.getenv("WATSONX_URL", "https://us-south.ml.cloud.ibm.com")

    # Default LLM model
    DEFAULT_MODEL = os.getenv("DEFAULT_MODEL", "ibm/granite-13b-instruct-v2")

    # Flask config
    FLASK_HOST = os.getenv("FLASK_HOST", "0.0.0.0")
    FLASK_PORT = int(os.getenv("FLASK_PORT", 5001))
    FLASK_DEBUG = os.getenv("FLASK_DEBUG", "false").lower() == "true"
    SECRET_KEY = os.getenv("SECRET_KEY", "research-agent-secret-key-2024")

    # Search config
    MAX_SEARCH_RESULTS = int(os.getenv("MAX_SEARCH_RESULTS", 5))
    MAX_TOKENS = int(os.getenv("MAX_TOKENS", 2048))
    TEMPERATURE = float(os.getenv("TEMPERATURE", 0.7))

    # Streamlit config
    STREAMLIT_PORT = int(os.getenv("STREAMLIT_PORT", 8501))
    FLASK_API_URL = os.getenv("FLASK_API_URL", "http://localhost:5001")
