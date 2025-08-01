import 'dart:io';
import 'dart:convert';
import 'package:dio/dio.dart';
import '../config.dart';
import '../models.dart';
import 'storage_service.dart';

class ApiService {
  late Dio _dio;
  final StorageService _storageService = StorageService();

  ApiService() {
    _dio = Dio(BaseOptions(
      baseUrl: AppConfig.apiBaseUrl,
      connectTimeout: Duration(seconds: AppConfig.connectTimeout),
      receiveTimeout: Duration(seconds: AppConfig.receiveTimeout),
      sendTimeout: Duration(seconds: AppConfig.sendTimeout),
      headers: {
        'Content-Type': 'application/json',
        'Accept': 'application/json',
      },
    ));

    _setupInterceptors();
  }

  void _setupInterceptors() {
    // Intercepteur pour ajouter le token
    _dio.interceptors.add(InterceptorsWrapper(
      onRequest: (options, handler) async {
        final token = await _storageService.getAuthToken();
        if (token != null) {
          options.headers['Authorization'] = 'Bearer $token';
        }
        handler.next(options);
      },
      onError: (error, handler) {
        if (error.response?.statusCode == 401) {
          // Token expiré, rediriger vers login
          _handleUnauthorized();
        }
        handler.next(error);
      },
    ));

    // Intercepteur de logs (en développement)
    if (AppConfig.enableLogging) {
      _dio.interceptors.add(LogInterceptor(
        requestBody: true,
        responseBody: true,
        error: true,
      ));
    }
  }

  void _handleUnauthorized() async {
    await _storageService.removeAuthToken();
    await _storageService.removeUserData();
    // Naviguer vers login (implémenter selon votre navigation)
  }

  // Authentification
  Future<ApiResponse<User>> login(String email, String password) async {
    try {
      final response = await _dio.post(
        '${AppConfig.authEndpoint}/login',
        data: {
          'email': email,
          'password': password,
        },
      );

      if (response.statusCode == 200) {
        final user = User.fromJson(response.data['user']);
        await _storageService.setAuthToken(response.data['token']);
        await _storageService.setUserData(jsonEncode(user.toJson()));
        
        return ApiResponse(
          success: true,
          message: 'Connexion réussie',
          data: user,
        );
      }
      
      return ApiResponse(
        success: false,
        message: 'Erreur de connexion',
      );
    } on DioException catch (e) {
      return _handleDioError(e);
    }
  }

  Future<ApiResponse<User>> register(Map<String, dynamic> userData) async {
    try {
      final response = await _dio.post(
        '${AppConfig.authEndpoint}/register',
        data: userData,
      );

      if (response.statusCode == 201) {
        final user = User.fromJson(response.data['user']);
        await _storageService.setAuthToken(response.data['token']);
        await _storageService.setUserData(jsonEncode(user.toJson()));
        
        return ApiResponse(
          success: true,
          message: 'Inscription réussie',
          data: user,
        );
      }
      
      return ApiResponse(
        success: false,
        message: 'Erreur d\'inscription',
      );
    } on DioException catch (e) {
      return _handleDioError(e);
    }
  }
  // Dans api_service.dart, modifier uploadAndProcessOCR
// Dans api_service.dart, modifier uploadAndProcessOCR pour juste recevoir le message
Future<ApiResponse<String>> uploadAndProcessOCR(File imageFile) async {
  try {
    print('🔄 Début upload OCR...');
    print('📁 Fichier: ${imageFile.path}');
    
    // Vérifier la taille du fichier
    final fileSize = await imageFile.length();
    print('📏 Taille fichier: ${fileSize} bytes');
    
    if (fileSize > AppConfig.maxImageSize) {
      return ApiResponse(
        success: false,
        message: 'Fichier trop volumineux (max ${AppConfig.maxImageSize / (1024 * 1024)}MB)',
      );
    }

    final formData = FormData.fromMap({
      'image': await MultipartFile.fromFile(
        imageFile.path,
        filename: 'registre_${DateTime.now().millisecondsSinceEpoch}.jpg',
      ),
    });

    print('🚀 Envoi vers: ${AppConfig.apiBaseUrl}${AppConfig.ocrEndpoint}');
    
    final response = await _dio.post(
      AppConfig.ocrEndpoint,
      data: formData,
      options: Options(
        headers: {'Content-Type': 'multipart/form-data'},
        receiveTimeout: Duration(seconds: 30),
        sendTimeout: Duration(seconds: 30),
      ),
    );

    print('📨 Réponse reçue: ${response.statusCode}');
    print('📋 Message: ${response.data}');

    if (response.statusCode == 200 && response.data['success'] == true) {
      return ApiResponse(
        success: true,
        message: response.data['message'],
        data: response.data['filename'], // Juste le nom du fichier
      );
    }
    
    return ApiResponse(
      success: false,
      message: response.data['message'] ?? 'Erreur de traitement',
    );
  } on DioException catch (e) {
    print('❌ Erreur Dio: ${e.type}');
    print('❌ Message: ${e.message}');
    print('❌ Response: ${e.response?.data}');
    return _handleDioError(e);
  } catch (e) {
    print('❌ Erreur générale: $e');
    return ApiResponse(
      success: false,
      message: 'Erreur lors de l\'upload: $e',
    );
  }
}
  // Upload et OCR
  Future<ApiResponse<OCRResult>> uploadAndProcessOCR1(File imageFile) async {
    try {
      // Vérifier la taille du fichier
      final fileSize = await imageFile.length();
      if (fileSize > AppConfig.maxImageSize) {
        return ApiResponse(
          success: false,
          message: 'Fichier trop volumineux (max ${AppConfig.maxImageSize / (1024 * 1024)}MB)',
        );
      }

      final formData = FormData.fromMap({
        'image': await MultipartFile.fromFile(
          imageFile.path,
          filename: 'registre_${DateTime.now().millisecondsSinceEpoch}.jpg',
        ),
      });

      final response = await _dio.post(
        AppConfig.ocrEndpoint,
        data: formData,
        options: Options(
          headers: {'Content-Type': 'multipart/form-data'},
        ),
      );

      if (response.statusCode == 200) {
        final ocrResult = OCRResult.fromJson(response.data);
        await _storageService.incrementScans();
        
        return ApiResponse(
          success: true,
          message: 'OCR traité avec succès',
          data: ocrResult,
        );
      }
      
      return ApiResponse(
        success: false,
        message: 'Erreur de traitement OCR',
      );
    } on DioException catch (e) {
      return _handleDioError(e);
    }
  }

  // Blockchain
  Future<ApiResponse<BlockchainTransaction>> saveToBlockchain(
    Map<String, dynamic> data,
  ) async {
    try {
      final response = await _dio.post(
        AppConfig.blockchainEndpoint,
        data: data,
      );

      if (response.statusCode == 200) {
        final transaction = BlockchainTransaction.fromJson(response.data);
        await _storageService.incrementBlockchainTransactions();
        
        return ApiResponse(
          success: true,
          message: 'Données sauvegardées dans la blockchain',
          data: transaction,
        );
      }
      
      return ApiResponse(
        success: false,
        message: 'Erreur de sauvegarde blockchain',
      );
    } on DioException catch (e) {
      return _handleDioError(e);
    }
  }

  Future<ApiResponse<bool>> verifyBlockchainIntegrity(String hash) async {
    try {
      final response = await _dio.get(
        '${AppConfig.blockchainEndpoint}/verify/$hash',
      );

      return ApiResponse(
        success: true,
        message: 'Vérification effectuée',
        data: response.data['verified'] ?? false,
      );
    } on DioException catch (e) {
      return _handleDioError(e);
    }
  }

  // Datasets
  Future<ApiResponse<List<Dataset>>> getDatasets() async {
    try {
      final response = await _dio.get(AppConfig.datasetsEndpoint);

      if (response.statusCode == 200) {
        final List<dynamic> datasetsJson = response.data['datasets'];
        final datasets = datasetsJson
            .map((json) => Dataset.fromJson(json))
           .toList();
       
       return ApiResponse(
         success: true,
         message: 'Datasets récupérés',
         data: datasets,
       );
     }
     
     return ApiResponse(
       success: false,
       message: 'Erreur lors de la récupération des datasets',
     );
   } on DioException catch (e) {
     return _handleDioError(e);
   }
 }

 Future<ApiResponse<Dataset>> createDataset(
   String nom,
   String description,
   String type,
 ) async {
   try {
     final response = await _dio.post(
       AppConfig.datasetsEndpoint,
       data: {
         'nom': nom,
         'description': description,
         'type': type,
       },
     );

     if (response.statusCode == 201) {
       final dataset = Dataset.fromJson(response.data);
       
       return ApiResponse(
         success: true,
         message: 'Dataset créé avec succès',
         data: dataset,
       );
     }
     
     return ApiResponse(
       success: false,
       message: 'Erreur lors de la création du dataset',
     );
   } on DioException catch (e) {
     return _handleDioError(e);
   }
 }

 Future<ApiResponse<String>> downloadDataset(String datasetId) async {
   try {
     final response = await _dio.get(
       '${AppConfig.datasetsEndpoint}/$datasetId/download',
       options: Options(responseType: ResponseType.bytes),
     );

     if (response.statusCode == 200) {
       // Convertir en base64 pour le stockage temporaire
       final base64Data = base64Encode(response.data);
       
       return ApiResponse(
         success: true,
         message: 'Dataset téléchargé',
         data: base64Data,
       );
     }
     
     return ApiResponse(
       success: false,
       message: 'Erreur lors du téléchargement',
     );
   } on DioException catch (e) {
     return _handleDioError(e);
   }
 }

 // Statistiques
 Future<ApiResponse<Map<String, dynamic>>> getStatistics() async {
   try {
     final response = await _dio.get('/statistics');

     if (response.statusCode == 200) {
       return ApiResponse(
         success: true,
         message: 'Statistiques récupérées',
         data: response.data,
       );
     }
     
     return ApiResponse(
       success: false,
       message: 'Erreur lors de la récupération des statistiques',
     );
   } on DioException catch (e) {
     return _handleDioError(e);
   }
 }

 // Gestion des erreurs Dio
 ApiResponse<T> _handleDioError<T>(DioException error) {
   String message;
   
   switch (error.type) {
     case DioExceptionType.connectionTimeout:
       message = 'Délai de connexion dépassé';
       break;
     case DioExceptionType.sendTimeout:
       message = 'Délai d\'envoi dépassé';
       break;
     case DioExceptionType.receiveTimeout:
       message = 'Délai de réception dépassé';
       break;
     case DioExceptionType.badResponse:
       message = error.response?.data['message'] ?? 'Erreur serveur';
       break;
     case DioExceptionType.cancel:
       message = 'Requête annulée';
       break;
     default:
       message = 'Erreur de réseau';
   }

   return ApiResponse(
     success: false,
     message: message,
     errors: error.response?.data,
   );
 }
 // Retry mechanism
 Future<ApiResponse<T>> _retryRequest<T>(
   Future<ApiResponse<T>> Function() request,
 ) async {
   int attempts = 0;
   
   while (attempts < AppConfig.maxRetries) {
     try {
       final result = await request();
       if (result.success) return result;
       
       attempts++;
       if (attempts < AppConfig.maxRetries) {
         await Future.delayed(Duration(seconds: attempts * 2));
       }
     } catch (e) {
       attempts++;
       if (attempts >= AppConfig.maxRetries) rethrow;
       await Future.delayed(Duration(seconds: attempts * 2));
     }
   }
   
   return ApiResponse(
     success: false,
     message: 'Échec après ${AppConfig.maxRetries} tentatives',
   );
 }

 // Méthodes utilitaires
 Future<bool> checkConnection() async {
   try {
     final response = await _dio.get('/health');
     return response.statusCode == 200;
   } catch (e) {
     return false;
   }
 }

 void dispose() {
   _dio.close();
 }
}