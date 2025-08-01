import 'package:flutter/material.dart';
import 'package:flutter_animate/flutter_animate.dart';
import 'package:google_fonts/google_fonts.dart';
import '../constants/colors.dart';
import '../constants/dimensions.dart';
import '../constants/strings.dart';
import '../widgets/custom_button.dart';
import '../widgets/loading_widget.dart';
import '../models.dart';
import '../services/api_service.dart';
import '../services/storage_service.dart';
import '../services/mlkit_service.dart';
import 'home_screen.dart';

class ResultsScreen extends StatefulWidget {
  final OCRResult? ocrResult;
  final MLKitValidationResult? mlkitValidation;

  const ResultsScreen({
    super.key, 
    this.ocrResult,
    this.mlkitValidation,
  });

  @override
  State<ResultsScreen> createState() => _ResultsScreenState();
}

class _ResultsScreenState extends State<ResultsScreen>
    with TickerProviderStateMixin {
  late AnimationController _animationController;
  final ApiService _apiService = ApiService();
  final StorageService _storageService = StorageService();
  
  bool _isSaving = false;
  bool _isValidated = false;
  RegistreMedical? _registreMedical;
  BlockchainTransaction? _blockchainTransaction;

  // Contrôleurs pour l'édition
  final Map<String, TextEditingController> _controllers = {};

  @override
  void initState() {
    super.initState();
    _animationController = AnimationController(
      duration: const Duration(milliseconds: 1500),
      vsync: this,
    );
    
    if (widget.ocrResult != null) {
      _initializeControllers();
      _isValidated = widget.ocrResult!.isValidated;
    }
    
    _animationController.forward();
  }

  @override
  void dispose() {
    _animationController.dispose();
    _controllers.values.forEach((controller) => controller.dispose());
    super.dispose();
  }

  void _initializeControllers() {
    final data = widget.ocrResult!.extractedData;
    
    // Utiliser les données extraites du backend
    _controllers['nom_patient'] = TextEditingController(text: data['nom_patient'] ?? '');
    _controllers['age'] = TextEditingController(text: data['age']?.toString() ?? '');
    _controllers['sexe'] = TextEditingController(text: data['sexe'] ?? '');
    _controllers['telephone'] = TextEditingController(text: data['telephone'] ?? '');
    _controllers['diagnostic'] = TextEditingController(text: data['diagnostic'] ?? '');
    _controllers['symptomes'] = TextEditingController(text: (data['symptomes'] as List?)?.join(', ') ?? '');
    _controllers['traitement'] = TextEditingController(text: data['traitement'] ?? '');
    _controllers['medecin'] = TextEditingController(text: data['medecin'] ?? '');
    _controllers['centre_sante'] = TextEditingController(text: data['centre_sante'] ?? '');
    _controllers['date_consultation'] = TextEditingController(
      text: data['date_consultation'] ?? DateTime.now().toIso8601String().split('T')[0]
    );
  }

  Future<void> _saveToBlockchain() async {
    setState(() {
      _isSaving = true;
    });

    try {
      // Créer l'objet RegistreMedical à partir des données éditées
      final registreData = {
        'id': DateTime.now().millisecondsSinceEpoch.toString(),
        'nom_patient': _controllers['nom_patient']!.text,
        'age': int.tryParse(_controllers['age']!.text) ?? 0,
        'sexe': _controllers['sexe']!.text,
        'telephone': _controllers['telephone']!.text,
        'diagnostic': _controllers['diagnostic']!.text,
        'symptomes': _controllers['symptomes']!.text.split(',').map((e) => e.trim()).toList(),
        'traitement': _controllers['traitement']!.text,
        'date_consultation': _controllers['date_consultation']!.text,
        'medecin': _controllers['medecin']!.text,
        'centre_sante': _controllers['centre_sante']!.text,
        'confidence_ocr': widget.ocrResult?.confidence ?? 0.0,
        'image_url': widget.ocrResult?.imageUrl,
        'mlkit_validation': widget.mlkitValidation?.characterCount,
        'extraction_source': 'mobile_app',
      };

      final response = await _apiService.saveToBlockchain(registreData);

      if (response.success && response.data != null) {
        setState(() {
          _blockchainTransaction = response.data;
          _isValidated = true;
        });

        // Sauvegarder localement pour historique
        await _storageService.incrementScans();
        await _storageService.incrementBlockchainTransactions();

        _showSuccessDialog();
      } else {
        _showErrorSnackBar(response.message);
      }
    } catch (e) {
      _showErrorSnackBar('Erreur lors de la sauvegarde: $e');
    } finally {
      if (mounted) {
        setState(() {
          _isSaving = false;
        });
      }
    }
  }

  void _showSuccessDialog() {
    showDialog(
      context: context,
      barrierDismissible: false,
      builder: (context) => AlertDialog(
        shape: RoundedRectangleBorder(
          borderRadius: BorderRadius.circular(AppDimensions.radiusLarge),
        ),
        content: Column(
          mainAxisSize: MainAxisSize.min,
          children: [
            Container(
              width: 80,
              height: 80,
              decoration: BoxDecoration(
                color: AppColors.success.withOpacity(0.1),
                shape: BoxShape.circle,
              ),
              child: const Icon(
                Icons.check,
                color: AppColors.success,
                size: 40,
              ),
            )
                .animate()
                .scale(duration: 600.ms, curve: Curves.elasticOut),
            
            const SizedBox(height: AppDimensions.marginLarge),
            
            Text(
              'Succès !',
              style: GoogleFonts.poppins(
                fontSize: 24,
                fontWeight: FontWeight.bold,
                color: AppColors.grey900,
              ),
            ),
            
            const SizedBox(height: AppDimensions.marginMedium),
            
            Text(
              'Les données ont été sauvegardées avec succès dans la blockchain.',
              style: GoogleFonts.inter(
                fontSize: 16,
                color: AppColors.grey600,
                height: 1.4,
              ),
              textAlign: TextAlign.center,
            ),
            
            if (_blockchainTransaction != null) ...[
              const SizedBox(height: AppDimensions.marginMedium),
              Container(
                padding: const EdgeInsets.all(12),
                decoration: BoxDecoration(
                  color: AppColors.grey100,
                  borderRadius: BorderRadius.circular(8),
                ),
                child: Text(
                  'Hash: ${_blockchainTransaction!.hash.substring(0, 16)}...',
                  style: GoogleFonts.inter(
            fontSize: 12,
            color: AppColors.white.withOpacity(0.8),
            fontWeight: FontWeight.w500,
          ),
                ),
              ),
            ],
            
            const SizedBox(height: AppDimensions.marginLarge),
            
            CustomButton(
              text: 'Continuer',
              onPressed: () {
                Navigator.pop(context);
                Navigator.pushAndRemoveUntil(
                  context,
                  PageRouteBuilder(
                    pageBuilder: (context, animation, secondaryAnimation) =>
                        const HomeScreen(),
                    transitionDuration: const Duration(milliseconds: 600),
                    transitionsBuilder: (context, animation, secondaryAnimation, child) {
                      return FadeTransition(
                        opacity: animation,
                        child: child,
                      );
                    },
                  ),
                  (route) => false,
                );
              },
              isExpanded: true,
            ),
          ],
        ),
      ),
    );
  }

  void _showErrorSnackBar(String message) {
    ScaffoldMessenger.of(context).showSnackBar(
      SnackBar(
        content: Text(message),
        backgroundColor: AppColors.error,
        behavior: SnackBarBehavior.floating,
        shape: RoundedRectangleBorder(
          borderRadius: BorderRadius.circular(AppDimensions.radiusMedium),
        ),
      ),
    );
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      backgroundColor: AppColors.grey50,
      appBar: AppBar(
        title: Text(
          AppStrings.donneesExtraites,
          style: GoogleFonts.poppins(fontWeight: FontWeight.w600),
        ),
        backgroundColor: AppColors.white,
        elevation: 0,
        leading: IconButton(
          icon: const Icon(Icons.arrow_back_ios),
          onPressed: () => Navigator.pop(context),
        ),
        actions: [
          if (widget.ocrResult != null)
            Padding(
              padding: const EdgeInsets.only(right: 16),
              child: _buildConfidenceBadge(),
            ),
        ],
      ),
      body: LoadingOverlay(
        isLoading: _isSaving,
        message: 'Sauvegarde en blockchain...',
        child: widget.ocrResult == null ? _buildEmptyState() : _buildResultsContent(),
      ),
    );
  }

  Widget _buildEmptyState() {
    return Center(
      child: Column(
        mainAxisAlignment: MainAxisAlignment.center,
        children: [
          Container(
            width: 100,
            height: 100,
            decoration: BoxDecoration(
              color: AppColors.grey200,
              shape: BoxShape.circle,
            ),
            child: const Icon(
              Icons.document_scanner,
              color: AppColors.grey500,
              size: 48,
            ),
          ),
          const SizedBox(height: AppDimensions.marginLarge),
          Text(
            AppStrings.aucuneDonnee,
            style: GoogleFonts.poppins(
              fontSize: 18,
              fontWeight: FontWeight.w600,
              color: AppColors.grey700,
            ),
          ),
          const SizedBox(height: AppDimensions.marginMedium),
          Text(
            'Aucun résultat OCR à afficher',
            style: GoogleFonts.inter(
              fontSize: 14,
              color: AppColors.grey500,
            ),
          ),
          const SizedBox(height: AppDimensions.marginXLarge),
          CustomButton(
            text: 'Scanner un registre',
            onPressed: () => Navigator.pop(context),
            icon: Icons.camera_alt,
          ),
        ],
      ),
    );
  }

  Widget _buildResultsContent() {
    return SingleChildScrollView(
      padding: const EdgeInsets.all(AppDimensions.paddingLarge),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          // Statut de validation
          _buildValidationStatus()
              .animate()
              .fadeIn(duration: 600.ms)
              .slideY(begin: -0.2, end: 0),
          
          const SizedBox(height: AppDimensions.marginLarge),
          
          // Image originale
          if (widget.ocrResult?.imageUrl != null)
            _buildOriginalImage()
                .animate()
                .fadeIn(duration: 600.ms, delay: 100.ms),
          
          const SizedBox(height: AppDimensions.marginLarge),
          
          // Formulaire d'édition
          _buildEditableForm()
              .animate()
              .fadeIn(duration: 800.ms, delay: 200.ms)
              .slideY(begin: 0.3, end: 0),
          
          const SizedBox(height: AppDimensions.marginLarge),
          
          // Informations blockchain si disponible
          if (_blockchainTransaction != null)
            _buildBlockchainInfo()
                .animate()
                .fadeIn(duration: 600.ms, delay: 400.ms),
          
          const SizedBox(height: AppDimensions.marginXLarge),
          
          // Boutons d'action
          _buildActionButtons()
              .animate()
              .fadeIn(duration: 600.ms, delay: 600.ms)
              .slideY(begin: 0.3, end: 0),
        ],
      ),
    );
  }

  Widget _buildConfidenceBadge() {
    final confidence = widget.ocrResult?.confidence ?? 0.0;
    final confidencePercent = (confidence * 100).round();
    
    Color badgeColor;
    if (confidence >= 0.8) {
      badgeColor = AppColors.success;
    } else if (confidence >= 0.6) {
      badgeColor = AppColors.warning;
    } else {
      badgeColor = AppColors.error;
    }

    return Container(
      padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 6),
      decoration: BoxDecoration(
        color: badgeColor.withOpacity(0.1),
        borderRadius: BorderRadius.circular(20),
        border: Border.all(color: badgeColor.withOpacity(0.3)),
      ),
      child: Text(
        '$confidencePercent%',
        style: GoogleFonts.poppins(
          fontSize: 12,
          fontWeight: FontWeight.w600,
          color: badgeColor,
        ),
      ),
    );
  }

  Widget _buildValidationStatus() {
    return Container(
      padding: const EdgeInsets.all(AppDimensions.paddingLarge),
      decoration: BoxDecoration(
        color: _isValidated ? AppColors.success.withOpacity(0.1) : AppColors.warning.withOpacity(0.1),
        borderRadius: BorderRadius.circular(AppDimensions.radiusLarge),
        border: Border.all(
          color: _isValidated ? AppColors.success.withOpacity(0.3) : AppColors.warning.withOpacity(0.3),
        ),
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Row(
            children: [
              Icon(
                _isValidated ? Icons.verified : Icons.pending,
                color: _isValidated ? AppColors.success : AppColors.warning,
                size: AppDimensions.iconSizeLarge,
              ),
              const SizedBox(width: AppDimensions.marginMedium),
              Expanded(
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Text(
                      _isValidated ? 'Données validées' : 'En attente de validation',
                      style: GoogleFonts.poppins(
                        fontSize: 16,
                        fontWeight: FontWeight.w600,
                        color: _isValidated ? AppColors.success : AppColors.warning,
                      ),
                    ),
                    Text(
                      _isValidated 
                          ? 'Les données ont été sauvegardées dans la blockchain'
                          : 'Vérifiez les données extraites avant de sauvegarder',
                      style: GoogleFonts.inter(
                        fontSize: 14,
                        color: AppColors.grey600,
                      ),
                    ),
                  ],
                ),
              ),
            ],
          ),
          
          // Info validation ML Kit
          if (widget.mlkitValidation != null) ...[
            const SizedBox(height: AppDimensions.marginMedium),
            Container(
              padding: const EdgeInsets.all(12),
              decoration: BoxDecoration(
                color: AppColors.info.withOpacity(0.1),
                borderRadius: BorderRadius.circular(8),
                border: Border.all(color: AppColors.info.withOpacity(0.3)),
              ),
              child: Row(
                children: [
                  Icon(
                    Icons.check_circle,
                    color: AppColors.info,
                    size: 20,
                  ),
                  const SizedBox(width: 8),
                  Expanded(
                    child: Text(
                      'Pré-validation: ${widget.mlkitValidation!.characterCount} caractères détectés localement',
                      style: GoogleFonts.inter(
                        fontSize: 12,
                        color: AppColors.info,
                        fontWeight: FontWeight.w500,
                      ),
                    ),
                  ),
                ],
              ),
            ),
          ],
        ],
      ),
    );
  }

  Widget _buildOriginalImage() {
    return Container(
      padding: const EdgeInsets.all(AppDimensions.paddingLarge),
      decoration: BoxDecoration(
        color: AppColors.white,
        borderRadius: BorderRadius.circular(AppDimensions.radiusLarge),
        boxShadow: [
          BoxShadow(
            color: AppColors.grey300.withOpacity(0.3),
            spreadRadius: 0,
            blurRadius: 10,
            offset: const Offset(0, 5),
          ),
        ],
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Text(
            'Image originale',
            style: GoogleFonts.poppins(
              fontSize: 18,
              fontWeight: FontWeight.w600,
              color: AppColors.grey900,
            ),
          ),
          const SizedBox(height: AppDimensions.marginMedium),
          ClipRRect(
            borderRadius: BorderRadius.circular(AppDimensions.radiusMedium),
            child: Image.network(
              widget.ocrResult!.imageUrl!,
              width: double.infinity,
              height: 200,
              fit: BoxFit.cover,
              errorBuilder: (context, error, stackTrace) {
                return Container(
                  width: double.infinity,
                  height: 200,
                  color: AppColors.grey200,
                  child: const Center(
                    child: Icon(
                      Icons.image_not_supported,
                      color: AppColors.grey500,
                      size: 48,
                    ),
                  ),
                );
              },
            ),
          ),
        ],
      ),
    );
  }

  Widget _buildEditableForm() {
    return Container(
      padding: const EdgeInsets.all(AppDimensions.paddingLarge),
      decoration: BoxDecoration(
        color: AppColors.white,
        borderRadius: BorderRadius.circular(AppDimensions.radiusLarge),
        boxShadow: [
          BoxShadow(
            color: AppColors.grey300.withOpacity(0.3),
            spreadRadius: 0,
            blurRadius: 10,
            offset: const Offset(0, 5),
          ),
        ],
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Text(
            'Données du patient',
            style: GoogleFonts.poppins(
              fontSize: 18,
              fontWeight: FontWeight.w600,
              color: AppColors.grey900,
            ),
          ),
          const SizedBox(height: AppDimensions.marginLarge),
          
          // Nom du patient
          _buildEditableField(
            label: AppStrings.nomPatient,
            controller: _controllers['nom_patient']!,
            icon: Icons.person,
          ),
          
          const SizedBox(height: AppDimensions.marginMedium),
          
          // Âge et Sexe (en ligne)
          Row(
            children: [
              Expanded(
                child: _buildEditableField(
                  label: AppStrings.age,
                  controller: _controllers['age']!,
                  icon: Icons.cake,
                  keyboardType: TextInputType.number,
                ),
              ),
              const SizedBox(width: AppDimensions.marginMedium),
              Expanded(
                child: _buildEditableField(
                  label: AppStrings.sexe,
                  controller: _controllers['sexe']!,
                  icon: Icons.wc,
                ),
              ),
            ],
          ),
          
          const SizedBox(height: AppDimensions.marginMedium),
          
          // Téléphone
          _buildEditableField(
            label: 'Téléphone',
            controller: _controllers['telephone']!,
            icon: Icons.phone,
            keyboardType: TextInputType.phone,
          ),
          
          const SizedBox(height: AppDimensions.marginMedium),
          
          // Diagnostic
          _buildEditableField(
            label: AppStrings.diagnostic,
            controller: _controllers['diagnostic']!,
            icon: Icons.medical_information,
          ),
          
          const SizedBox(height: AppDimensions.marginMedium),
          
          // Symptômes
          _buildEditableField(
            label: AppStrings.symptomes,
            controller: _controllers['symptomes']!,
            icon: Icons.healing,
            maxLines: 3,
          ),
          
          const SizedBox(height: AppDimensions.marginMedium),
          
          // Traitement
          _buildEditableField(
            label: AppStrings.traitement,
            controller: _controllers['traitement']!,
            icon: Icons.medication,
            maxLines: 2,
          ),
          
          const SizedBox(height: AppDimensions.marginMedium),
          
          // Date consultation
          _buildEditableField(
            label: 'Date consultation',
            controller: _controllers['date_consultation']!,
            icon: Icons.calendar_today,
            keyboardType: TextInputType.datetime,
          ),
          
          const SizedBox(height: AppDimensions.marginMedium),
          
          // Médecin
          _buildEditableField(
            label: AppStrings.medecin,
            controller: _controllers['medecin']!,
            icon: Icons.local_hospital,
          ),
          
          const SizedBox(height: AppDimensions.marginMedium),
          
          // Centre de santé
          _buildEditableField(
            label: AppStrings.centreSante,
            controller: _controllers['centre_sante']!,
            icon: Icons.domain,
          ),
        ],
      ),
    );
  }

  Widget _buildEditableField({
    required String label,
    required TextEditingController controller,
    required IconData icon,
    TextInputType? keyboardType,
    int maxLines = 1,
  }) {
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Text(
          label,
          style: GoogleFonts.inter(
            fontSize: 14,
            fontWeight: FontWeight.w500,
            color: AppColors.grey700,
          ),
        ),
        const SizedBox(height: 8),
        TextFormField(
          controller: controller,
          keyboardType: keyboardType,
          maxLines: maxLines,
          enabled: !_isValidated,
          decoration: InputDecoration(
            hintText: 'Saisir $label',
            prefixIcon: Icon(icon, color: AppColors.grey500),
            border: OutlineInputBorder(
              borderRadius: BorderRadius.circular(AppDimensions.radiusMedium),
              borderSide: const BorderSide(color: AppColors.grey300),
            ),
            enabledBorder: OutlineInputBorder(
              borderRadius: BorderRadius.circular(AppDimensions.radiusMedium),
              borderSide: const BorderSide(color: AppColors.grey300),
            ),
            focusedBorder: OutlineInputBorder(
              borderRadius: BorderRadius.circular(AppDimensions.radiusMedium),
              borderSide: const BorderSide(color: AppColors.primary, width: 2),
            ),
            disabledBorder: OutlineInputBorder(
              borderRadius: BorderRadius.circular(AppDimensions.radiusMedium),
              borderSide: const BorderSide(color: AppColors.grey200),
            ),
            filled: true,
            fillColor: _isValidated ? AppColors.grey100 : AppColors.white,
          ),
        ),
      ],
    );
  }

  Widget _buildBlockchainInfo() {
    return Container(
      padding: const EdgeInsets.all(AppDimensions.paddingLarge),
      decoration: BoxDecoration(
        gradient: AppColors.secondaryGradient,
        borderRadius: BorderRadius.circular(AppDimensions.radiusLarge),
        boxShadow: [
          BoxShadow(
            color: AppColors.secondary.withOpacity(0.3),
            spreadRadius: 0,
            blurRadius: 15,
            offset: const Offset(0, 8),
          ),
        ],
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Row(
            children: [
              Icon(
                Icons.security,
                color: AppColors.white,
                size: AppDimensions.iconSizeLarge,
              ),
              const SizedBox(width: AppDimensions.marginMedium),
              Text(
                'Blockchain',
                style: GoogleFonts.poppins(
                  fontSize: 18,
                  fontWeight: FontWeight.w600,
                  color: AppColors.white,
                ),
              ),
            ],
          ),
          const SizedBox(height: AppDimensions.marginLarge),
          
          _buildBlockchainField(
            'Hash Transaction',
            _blockchainTransaction!.hash,
          ),
          
          const SizedBox(height: AppDimensions.marginMedium),
          
          _buildBlockchainField(
            'Bloc #',
            _blockchainTransaction!.blockNumber.toString(),
          ),
          
          const SizedBox(height: AppDimensions.marginMedium),
          
          _buildBlockchainField(
            'Timestamp',
            _formatDateTime(_blockchainTransaction!.timestamp),
          ),
          
          const SizedBox(height: AppDimensions.marginLarge),
          
          Row(
            children: [
              Icon(
                _blockchainTransaction!.isVerified ? Icons.verified : Icons.pending,
                color: AppColors.white,
                size: 20,
              ),
              const SizedBox(width: 8),
              Text(
                _blockchainTransaction!.isVerified ? 'Vérifié' : 'En cours de vérification',
                style: GoogleFonts.inter(
                  fontSize: 14,
                  color: AppColors.white,
                  fontWeight: FontWeight.w500,
                ),
              ),
            ],
          ),
        ],
      ),
    );
  }

  Widget _buildBlockchainField(String label, String value) {
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Text(
          label,
          style: GoogleFonts.inter(
            fontSize: 12,
            color: AppColors.white.withOpacity(0.8),
            fontWeight: FontWeight.w500,
          ),
        ),
        const SizedBox(height: 4),
        Container(
          width: double.infinity,
          padding: const EdgeInsets.all(12),
          decoration: BoxDecoration(
            color: AppColors.white.withOpacity(0.1),
            borderRadius: BorderRadius.circular(8),
            border: Border.all(color: AppColors.white.withOpacity(0.2)),
          ),
          child: Text(
            value,
            style: GoogleFonts.inter(
            fontSize: 12,
            color: AppColors.white.withOpacity(0.8),
            fontWeight: FontWeight.w500,
          ),
            overflow: TextOverflow.ellipsis,
          ),
        ),
      ],
    );
  }

  Widget _buildActionButtons() {
    if (_isValidated) {
      return Column(
        children: [
          CustomButton(
            text: 'Retour à l\'accueil',
            onPressed: () {
              Navigator.pushAndRemoveUntil(
                context,
                PageRouteBuilder(
                  pageBuilder: (context, animation, secondaryAnimation) =>
                      const HomeScreen(),
                  transitionDuration: const Duration(milliseconds: 600),
                  transitionsBuilder: (context, animation, secondaryAnimation, child) {
                    return FadeTransition(
                      opacity: animation,
                      child: child,
                    );
                  },
                ),
                (route) => false,
              );
            },
            icon: Icons.home,
            isExpanded: true,
          ),
          const SizedBox(height: AppDimensions.marginMedium),
          CustomButton(
            text: 'Scanner un autre registre',
            onPressed: () {
              Navigator.pop(context);
            },
            variant: ButtonVariant.outline,
            icon: Icons.camera_alt,
            isExpanded: true,
          ),
        ],
      );
    }

    return Column(
      children: [
        CustomButton(
          text: 'Sauvegarder dans la Blockchain',
          onPressed: _saveToBlockchain,
          icon: Icons.save,
          isExpanded: true,
          isLoading: _isSaving,
        ),
        const SizedBox(height: AppDimensions.marginMedium),
        Row(
          children: [
            Expanded(
              child: CustomButton(
                text: 'Modifier',
                onPressed: () {
                  // Les champs sont déjà éditables
                  ScaffoldMessenger.of(context).showSnackBar(
                    SnackBar(
                      content: Text('Vous pouvez modifier les champs ci-dessus'),
                      backgroundColor: AppColors.info,
                      behavior: SnackBarBehavior.floating,
                    ),
                  );
                },
                variant: ButtonVariant.outline,
                icon: Icons.edit,
              ),
            ),
            const SizedBox(width: AppDimensions.marginMedium),
            Expanded(
              child: CustomButton(
                text: 'Annuler',
                onPressed: () => Navigator.pop(context),
                variant: ButtonVariant.text,
                textColor: AppColors.error,
              ),
            ),
          ],
        ),
      ],
    );
  }

  String _formatDateTime(DateTime dateTime) {
    return '${dateTime.day.toString().padLeft(2, '0')}/'
        '${dateTime.month.toString().padLeft(2, '0')}/'
        '${dateTime.year} '
        '${dateTime.hour.toString().padLeft(2, '0')}:'
        '${dateTime.minute.toString().padLeft(2, '0')}';
  }
}