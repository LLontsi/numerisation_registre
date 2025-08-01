import 'package:shared_preferences/shared_preferences.dart';
import '../config.dart';

class StorageService {
  static SharedPreferences? _prefs;

  // Initialisation
  static Future<void> init() async {
    _prefs ??= await SharedPreferences.getInstance();
  }

  SharedPreferences get _preferences {
    if (_prefs == null) {
      throw Exception('StorageService not initialized. Call StorageService.init() first.');
    }
    return _prefs!;
  }

  // Onboarding
  Future<bool> isOnboardingCompleted() async {
    return _preferences.getBool(AppConfig.storageKeyOnboarding) ?? false;
  }

  Future<void> setOnboardingCompleted(bool completed) async {
    await _preferences.setBool(AppConfig.storageKeyOnboarding, completed);
  }

  // Token d'authentification
  Future<String?> getAuthToken() async {
    return _preferences.getString(AppConfig.storageKeyToken);
  }

  Future<void> setAuthToken(String token) async {
    await _preferences.setString(AppConfig.storageKeyToken, token);
  }

  Future<void> removeAuthToken() async {
    await _preferences.remove(AppConfig.storageKeyToken);
  }

  // Données utilisateur
  Future<String?> getUserData() async {
    return _preferences.getString(AppConfig.storageKeyUser);
  }

  Future<void> setUserData(String userData) async {
    await _preferences.setString(AppConfig.storageKeyUser, userData);
  }

  Future<void> removeUserData() async {
    await _preferences.remove(AppConfig.storageKeyUser);
  }

  // Cache général
  Future<String?> getCacheData(String key) async {
    final fullKey = '${AppConfig.cacheKeyPrefix}$key';
    return _preferences.getString(fullKey);
  }

  Future<void> setCacheData(String key, String data) async {
    final fullKey = '${AppConfig.cacheKeyPrefix}$key';
    await _preferences.setString(fullKey, data);
  }

  Future<void> removeCacheData(String key) async {
    final fullKey = '${AppConfig.cacheKeyPrefix}$key';
    await _preferences.remove(fullKey);
  }

  // Préférences utilisateur
  Future<bool> isDarkMode() async {
    return _preferences.getBool('dark_mode') ?? false;
  }

  Future<void> setDarkMode(bool isDark) async {
    await _preferences.setBool('dark_mode', isDark);
  }

  Future<String> getLanguage() async {
    return _preferences.getString('language') ?? 'fr';
  }

  Future<void> setLanguage(String language) async {
    await _preferences.setString('language', language);
  }

  // Statistiques
  Future<int> getTotalScans() async {
    return _preferences.getInt('total_scans') ?? 0;
  }

  Future<void> incrementScans() async {
    final current = await getTotalScans();
    await _preferences.setInt('total_scans', current + 1);
  }

  Future<int> getTotalBlockchainTransactions() async {
    return _preferences.getInt('total_blockchain') ?? 0;
  }

  Future<void> incrementBlockchainTransactions() async {
    final current = await getTotalBlockchainTransactions();
    await _preferences.setInt('total_blockchain', current + 1);
  }

  // Nettoyage
  Future<void> clearCache() async {
    final keys = _preferences.getKeys();
    final cacheKeys = keys.where((key) => key.startsWith(AppConfig.cacheKeyPrefix));
    
    for (final key in cacheKeys) {
      await _preferences.remove(key);
    }
  }

  Future<void> clearAll() async {
    await _preferences.clear();
  }

  // Utilitaires
  Future<bool> hasKey(String key) async {
    return _preferences.containsKey(key);
  }

  Future<Set<String>> getAllKeys() async {
    return _preferences.getKeys();
  }
}