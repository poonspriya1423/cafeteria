import os
from dotenv import load_dotenv

# Load environment variables from the root directory
load_dotenv(os.path.join(os.path.dirname(os.path.dirname(__file__)), '.env'))

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY', 'nocap_secret_key_vibe_check_123')
    
    # Read database URL
    db_url = os.environ.get('DATABASE_URL', 'sqlite:///cafeteria.db')
    
    # Handle Supabase/Heroku postgres:// -> postgresql:// issue
    if db_url.startswith('postgres://'):
        db_url = db_url.replace('postgres://', 'postgresql://', 1)
        
    SQLALCHEMY_DATABASE_URI = db_url
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    # Gemini API Key
    GEMINI_API_KEY = os.environ.get('GEMINI_API_KEY', '')
    
    # Server port
    PORT = int(os.environ.get('PORT', 5000))
