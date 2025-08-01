// Modèle utilisateur
class User {
  final String id;
  final String nom;
  final String email;
  final String? telephone;
  final String? centreSante;
  final DateTime dateCreation;
  final bool isActive;

  User({
    required this.id,
    required this.nom,
    required this.email,
    this.telephone,
    this.centreSante,
    required this.dateCreation,
    this.isActive = true,
  });

  factory User.fromJson(Map<String, dynamic> json) {
    return User(
      id: json['id'],
      nom: json['nom'],
      email: json['email'],
      telephone: json['telephone'],
      centreSante: json['centre_sante'],
      dateCreation: DateTime.parse(json['date_creation']),
      isActive: json['is_active'] ?? true,
    );
  }

  Map<String, dynamic> toJson() {
    return {
      'id': id,
      'nom': nom,
      'email': email,
      'telephone': telephone,
      'centre_sante': centreSante,
      'date_creation': dateCreation.toIso8601String(),
      'is_active': isActive,
    };
  }
}

// Modèle registre médical
class RegistreMedical {
  final String id;
  final String nomPatient;
  final int? age;
  final String? sexe;
  final String diagnostic;
  final List<String> symptomes;
  final String traitement;
  final DateTime dateConsultation;
  final String medecin;
  final String centreSante;
  final double confidenceOCR;
  final String? imageUrl;
  final String? blockchainHash;

  RegistreMedical({
    required this.id,
    required this.nomPatient,
    this.age,
    this.sexe,
    required this.diagnostic,
    required this.symptomes,
    required this.traitement,
    required this.dateConsultation,
    required this.medecin,
    required this.centreSante,
    required this.confidenceOCR,
    this.imageUrl,
    this.blockchainHash,
  });

  factory RegistreMedical.fromJson(Map<String, dynamic> json) {
    return RegistreMedical(
      id: json['id'],
      nomPatient: json['nom_patient'],
      age: json['age'],
      sexe: json['sexe'],
      diagnostic: json['diagnostic'],
      symptomes: List<String>.from(json['symptomes'] ?? []),
      traitement: json['traitement'],
      dateConsultation: DateTime.parse(json['date_consultation']),
      medecin: json['medecin'],
      centreSante: json['centre_sante'],
      confidenceOCR: json['confidence_ocr'].toDouble(),
      imageUrl: json['image_url'],
      blockchainHash: json['blockchain_hash'],
    );
  }

  Map<String, dynamic> toJson() {
    return {
      'id': id,
      'nom_patient': nomPatient,
      'age': age,
      'sexe': sexe,
      'diagnostic': diagnostic,
      'symptomes': symptomes,
      'traitement': traitement,
      'date_consultation': dateConsultation.toIso8601String(),
      'medecin': medecin,
      'centre_sante': centreSante,
      'confidence_ocr': confidenceOCR,
      'image_url': imageUrl,
      'blockchain_hash': blockchainHash,
    };
  }
}

// Modèle résultat OCR
class OCRResult {
  final String id;
  final String imageUrl;
  final Map<String, dynamic> extractedData;
  final double confidence;
  final List<String> warnings;
  final DateTime timestamp;
  final bool isValidated;

  OCRResult({
    required this.id,
    required this.imageUrl,
    required this.extractedData,
    required this.confidence,
    required this.warnings,
    required this.timestamp,
    this.isValidated = false,
  });

  factory OCRResult.fromJson(Map<String, dynamic> json) {
    return OCRResult(
      id: json['id'],
      imageUrl: json['image_url'],
      extractedData: json['extracted_data'],
      confidence: json['confidence'].toDouble(),
      warnings: List<String>.from(json['warnings'] ?? []),
      timestamp: DateTime.parse(json['timestamp']),
      isValidated: json['is_validated'] ?? false,
    );
  }

  Map<String, dynamic> toJson() {
    return {
      'id': id,
      'image_url': imageUrl,
      'extracted_data': extractedData,
      'confidence': confidence,
      'warnings': warnings,
      'timestamp': timestamp.toIso8601String(),
      'is_validated': isValidated,
    };
  }
}

// Modèle transaction blockchain
class BlockchainTransaction {
  final String id;
  final String hash;
  final String previousHash;
  final Map<String, dynamic> data;
  final DateTime timestamp;
  final int blockNumber;
  final bool isVerified;

  BlockchainTransaction({
    required this.id,
    required this.hash,
    required this.previousHash,
    required this.data,
    required this.timestamp,
    required this.blockNumber,
    this.isVerified = false,
  });

  factory BlockchainTransaction.fromJson(Map<String, dynamic> json) {
    return BlockchainTransaction(
      id: json['id'],
      hash: json['hash'],
      previousHash: json['previous_hash'],
      data: json['data'],
      timestamp: DateTime.parse(json['timestamp']),
      blockNumber: json['block_number'],
      isVerified: json['is_verified'] ?? false,
    );
  }

  Map<String, dynamic> toJson() {
    return {
      'id': id,
      'hash': hash,
      'previous_hash': previousHash,
      'data': data,
      'timestamp': timestamp.toIso8601String(),
      'block_number': blockNumber,
      'is_verified': isVerified,
    };
  }
}

// Modèle dataset
class Dataset {
  final String id;
  final String nom;
  final String description;
  final String type; // 'tabulaire' ou 'images'
  final int taille;
  final DateTime dateCreation;
  final List<String> colonnes;
  final Map<String, dynamic> statistiques;
  final String? downloadUrl;

  Dataset({
    required this.id,
    required this.nom,
    required this.description,
    required this.type,
    required this.taille,
    required this.dateCreation,
    required this.colonnes,
    required this.statistiques,
    this.downloadUrl,
  });

  factory Dataset.fromJson(Map<String, dynamic> json) {
    return Dataset(
      id: json['id'],
      nom: json['nom'],
      description: json['description'],
      type: json['type'],
      taille: json['taille'],
      dateCreation: DateTime.parse(json['date_creation']),
      colonnes: List<String>.from(json['colonnes'] ?? []),
      statistiques: json['statistiques'] ?? {},
      downloadUrl: json['download_url'],
    );
  }

  Map<String, dynamic> toJson() {
    return {
      'id': id,
      'nom': nom,
      'description': description,
      'type': type,
      'taille': taille,
      'date_creation': dateCreation.toIso8601String(),
      'colonnes': colonnes,
      'statistiques': statistiques,
      'download_url': downloadUrl,
    };
  }
}

// Modèle réponse API
class ApiResponse<T> {
  final bool success;
  final String message;
  final T? data;
  final Map<String, dynamic>? errors;

  ApiResponse({
    required this.success,
    required this.message,
    this.data,
    this.errors,
  });

  factory ApiResponse.fromJson(Map<String, dynamic> json, T Function(dynamic)? fromJsonT) {
    return ApiResponse(
      success: json['success'] ?? false,
      message: json['message'] ?? '',
      data: json['data'] != null && fromJsonT != null ? fromJsonT(json['data']) : json['data'],
      errors: json['errors'],
    );
  }
}