class AppConfig {
  // API Configuration
  static const String baseUrl = 'http://192.168.1.157:5000';
  static const String apiVersion = 'v1';
  static const String apiBaseUrl = '$baseUrl/api/$apiVersion';
  
  // Endpoints
  static const String uploadEndpoint = '/upload';
  static const String ocrEndpoint = '/ocr';
  static const String blockchainEndpoint = '/blockchain';
  static const String datasetsEndpoint = '/datasets';
  static const String authEndpoint = '/auth';
  
  // Timeouts (en secondes)
  static const int connectTimeout = 30;
  static const int receiveTimeout = 60;
  static const int sendTimeout = 60;
  
  // Limites
  static const int maxImageSize = 10 * 1024 * 1024; // 10MB
  static const int maxRetries = 3;
  
  // Cache
  static const String cacheKeyPrefix = 'healthchain_';
  static const Duration cacheExpiry = Duration(hours: 24);
  
  // Stockage local
  static const String storageKeyOnboarding = 'onboarding_completed';
  static const String storageKeyUser = 'user_data';
  static const String storageKeyToken = 'auth_token';
  
  // Animation durées
  static const Duration splashDuration = Duration(seconds: 3);
  static const Duration animationDuration = Duration(milliseconds: 300);
  static const Duration longAnimationDuration = Duration(milliseconds: 800);
  
  // OCR Configuration
  static const double ocrConfidenceThreshold = 0.8;
  static const int maxOcrRetries = 2;
  
  // Blockchain Configuration
  static const String blockchainNetwork = 'healthchain_network';
  static const int blockSize = 100;
  
  // Datasets Configuration
  static const int maxDatasetSize = 1000;
  static const List<String> supportedImageFormats = ['jpg', 'jpeg', 'png'];
  static const List<String> supportedDataFormats = ['json', 'csv'];
  
  // Environnement
  static const bool isProduction = false;
  static const bool enableLogging = true;
  static const bool enableAnalytics = false;
}