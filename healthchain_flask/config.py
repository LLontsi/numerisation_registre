import os

class Config:
    """Configuration principale de l'application"""
    
    # Configuration Flask
    SECRET_KEY = 'healthchain-ai-hackathon-2025-super-secret-key'
    DEBUG = True
    
    # Configuration PostgreSQL
    DB_HOST = 'localhost'
    DB_PORT = 5432
    DB_NAME = 'healthchain_db'
    DB_USER = 'postgres'
    DB_PASSWORD = 'password'
    
    # URI de connexion PostgreSQL
    SQLALCHEMY_DATABASE_URI = f'postgresql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}'
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SQLALCHEMY_ECHO = True  # Pour voir les requêtes SQL en dev
    
    # Configuration des uploads
    UPLOAD_FOLDER = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data', 'uploads')
    EXPORT_FOLDER = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data', 'exports')
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16MB max
    
    # Extensions autorisées
    ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'bmp', 'tiff'}
    
    # Configuration OCR
    OCR_CONFIDENCE_THRESHOLD = 0.8
    MAX_IMAGE_SIZE = 10 * 1024 * 1024  # 10MB
    TrOCR_MODEL = 'microsoft/trocr-base-handwritten'
    
    # Configuration Blockchain
    BLOCKCHAIN_DIFFICULTY = 4
    GENESIS_BLOCK_DATA = "HealthChain Genesis Block - Cameroun Medical Records"
    
    # Configuration API
    API_PREFIX = '/api/v1'
    CORS_ORIGINS = ['http://localhost:3000', 'http://127.0.0.1:3000']  # Pour Flutter web si besoin
    
    # Pagination
    ITEMS_PER_PAGE = 20
    MAX_ITEMS_PER_PAGE = 100
    
    # Cache
    CACHE_TIMEOUT = 300  # 5 minutes
    
    @staticmethod
    def init_app(app):
        """Initialisation spécifique de l'app"""
        # Créer les dossiers s'ils n'existent pas
        os.makedirs(Config.UPLOAD_FOLDER, exist_ok=True)
        os.makedirs(Config.EXPORT_FOLDER, exist_ok=True)

class DevelopmentConfig(Config):
    """Configuration pour le développement"""
    DEBUG = True
    SQLALCHEMY_ECHO = True

class ProductionConfig(Config):
    """Configuration pour la production"""
    DEBUG = False
    SQLALCHEMY_ECHO = False
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'production-secret-key-change-me'

class TestingConfig(Config):
    """Configuration pour les tests"""
    TESTING = True
    SQLALCHEMY_DATABASE_URI = 'sqlite:///:memory:'

# Configuration par défaut
config = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'testing': TestingConfig,
    'default': DevelopmentConfig
}