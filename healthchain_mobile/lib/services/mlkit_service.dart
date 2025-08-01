import 'dart:io';
import 'package:google_mlkit_text_recognition/google_mlkit_text_recognition.dart';

class MLKitService {
  static final MLKitService _instance = MLKitService._internal();
  factory MLKitService() => _instance;
  MLKitService._internal();

  late final TextRecognizer _textRecognizer;
  bool _isInitialized = false;

  /// Initialiser ML Kit Text Recognition
  Future<void> initialize() async {
    if (_isInitialized) return;
    
    try {
      _textRecognizer = TextRecognizer(
        script: TextRecognitionScript.latin,
      );
      _isInitialized = true;
      print('✅ ML Kit Text Recognition initialisé');
    } catch (e) {
      print('❌ Erreur initialisation ML Kit: $e');
      rethrow;
    }
  }

  /// Extraire le texte et vérifier seulement les 5 caractères minimum
  Future<MLKitValidationResult> validateImageText(File imageFile) async {
    if (!_isInitialized) {
      await initialize();
    }

    try {
      final inputImage = InputImage.fromFile(imageFile);
      final recognizedText = await _textRecognizer.processImage(inputImage);
      
      // Compter seulement les caractères (sans espaces)
      final cleanText = recognizedText.text.replaceAll(RegExp(r'\s+'), '');
      final characterCount = cleanText.length;
      
      print('🔍 ML Kit - Texte détecté: "${recognizedText.text}"');
      print('🔍 ML Kit - Caractères (sans espaces): $characterCount');
      
      final isValid = characterCount >= 5;
      
      return MLKitValidationResult(
        isValid: isValid,
        characterCount: characterCount,
        fullText: recognizedText.text,
        confidence: _calculateConfidence(recognizedText),
        message: isValid 
            ? 'registre détectés. Image valide ✅'
            : 'registre non  détectés ..',
      );
      
    } catch (e) {
      print('❌ Erreur extraction ML Kit: $e');
      return MLKitValidationResult.error('Erreur lors de l\'extraction: $e');
    }
  }

  /// Calculer confiance globale
  double _calculateConfidence(RecognizedText recognizedText) {
    if (recognizedText.blocks.isEmpty) return 0.0;
    
    double totalConfidence = 0.0;
    int elementCount = 0;
    
    for (final block in recognizedText.blocks) {
      for (final line in block.lines) {
        for (final element in line.elements) {
          totalConfidence += (element.confidence ?? 0.5);
          elementCount++;
        }
      }
    }
    
    return elementCount > 0 ? totalConfidence / elementCount : 0.5;
  }

  /// Nettoyer les ressources
  Future<void> dispose() async {
    if (_isInitialized) {
      await _textRecognizer.close();
      _isInitialized = false;
    }
  }
}

// Classe de résultat simplifiée
class MLKitValidationResult {
  final bool isValid;
  final int characterCount;
  final String fullText;
  final double confidence;
  final String message;
  final String? error;

  MLKitValidationResult({
    required this.isValid,
    required this.characterCount,
    required this.fullText,
    required this.confidence,
    required this.message,
    this.error,
  });

  factory MLKitValidationResult.error(String errorMessage) {
    return MLKitValidationResult(
      isValid: false,
      characterCount: 0,
      fullText: '',
      confidence: 0.0,
      message: errorMessage,
      error: errorMessage,
    );
  }

  bool get hasError => error != null;
}