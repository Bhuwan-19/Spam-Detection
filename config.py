import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'your-secret-key-here'
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL') or 'sqlite:///spam_detection.db'
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    # IBM Watson/Granite configuration
    IBM_API_KEY = os.environ.get('IBM_API_KEY')
    IBM_URL = os.environ.get('IBM_URL')
    IBM_PROJECT_ID = os.environ.get('IBM_PROJECT_ID')
    IBM_MODEL_ID = os.environ.get('IBM_MODEL_ID')
    
    # For local model fallback
    USE_LOCAL_MODEL = os.environ.get('USE_LOCAL_MODEL', 'True').lower() == 'true'