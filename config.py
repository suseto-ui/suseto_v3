# config.py
import os
from dotenv import load_dotenv

basedir = os.path.abspath(os.path.dirname(__file__))
load_dotenv(os.path.join(basedir, '.env'))

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'suseto-v2-super-secret-dev-key'
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL') or \
        'sqlite:///' + os.path.join(basedir, 'suseto.db')
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    # Storage pro nahrané a generované kódy
    STORAGE_PATH = os.path.join(basedir, 'storage')
    UPLOAD_FOLDER = os.path.join(STORAGE_PATH, 'uploads')
    
    # Bezpečnostní limity (zamezení zaplnění hostingu)
    MAX_CONTENT_LENGTH = 5 * 1024 * 1024  # Max 5MB pro upload obrázku