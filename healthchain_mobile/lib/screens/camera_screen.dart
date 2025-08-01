import 'dart:io';
import 'package:flutter/material.dart';
import 'package:flutter_animate/flutter_animate.dart';
import 'package:google_fonts/google_fonts.dart';
import 'package:camera/camera.dart';
import 'package:image_picker/image_picker.dart';
import 'package:permission_handler/permission_handler.dart';
import '../constants/colors.dart';
import '../constants/dimensions.dart';
import '../constants/strings.dart';
import '../widgets/custom_button.dart';
import '../widgets/loading_widget.dart';
import '../services/api_service.dart';
import '../services/mlkit_service.dart';
import 'results_screen.dart';

class CameraScreen extends StatefulWidget {
  const CameraScreen({super.key});

  @override
  State<CameraScreen> createState() => _CameraScreenState();
}

class _CameraScreenState extends State<CameraScreen>
    with WidgetsBindingObserver, TickerProviderStateMixin {
  CameraController? _cameraController;
  late AnimationController _animationController;
  final ImagePicker _imagePicker = ImagePicker();
  final ApiService _apiService = ApiService();
  final MLKitService _mlkitService = MLKitService();
  
  bool _isCameraInitialized = false;
  bool _isFlashOn = false;
  bool _isProcessing = false;
  String _processingMessage = '';

  @override
  void initState() {
    super.initState();
    WidgetsBinding.instance.addObserver(this);
    _animationController = AnimationController(
      duration: const Duration(milliseconds: 1000),
      vsync: this,
    );
    _initializeCamera();
    _initializeMLKit();
    _animationController.forward();
  }

  @override
  void dispose() {
    WidgetsBinding.instance.removeObserver(this);
    _cameraController?.dispose();
    _animationController.dispose();
    _mlkitService.dispose();
    super.dispose();
  }

  Future<void> _initializeMLKit() async {
    try {
      await _mlkitService.initialize();
      print('✅ ML Kit initialisé');
    } catch (e) {
      print('❌ Erreur initialisation ML Kit: $e');
    }
  }

  @override
  void didChangeAppLifecycleState(AppLifecycleState state) {
    if (_cameraController == null || !_cameraController!.value.isInitialized) {
      return;
    }

    if (state == AppLifecycleState.inactive) {
      _cameraController?.dispose();
    } else if (state == AppLifecycleState.resumed) {
      _initializeCamera();
    }
  }

  Future<void> _initializeCamera() async {
    final status = await Permission.camera.request();
    if (status != PermissionStatus.granted) {
      _showErrorDialog('Permission caméra requise');
      return;
    }

    try {
      final cameras = await availableCameras();
      if (cameras.isEmpty) {
        _showErrorDialog('Aucune caméra disponible');
        return;
      }

      _cameraController = CameraController(
        cameras.first,
        ResolutionPreset.high,
        enableAudio: false,
      );

      await _cameraController!.initialize();
      
      if (mounted) {
        setState(() {
          _isCameraInitialized = true;
        });
      }
    } catch (e) {
      _showErrorDialog('Erreur d\'initialisation de la caméra');
    }
  }

  Future<void> _takePicture() async {
    if (!_isCameraInitialized) return;

    try {
      final XFile picture = await _cameraController!.takePicture();
      await _validateAndProcessImage(File(picture.path));
    } catch (e) {
      _showErrorDialog('Erreur lors de la prise de photo');
    }
  }

  Future<void> _pickFromGallery() async {
    final XFile? image = await _imagePicker.pickImage(
      source: ImageSource.gallery,
      imageQuality: 85,
    );

    if (image != null) {
      await _validateAndProcessImage(File(image.path));
    }
  }

  /// Validation avec ML Kit puis envoi au backend
  // Dans camera_screen.dart, modifier _validateAndProcessImage
Future<void> _validateAndProcessImage(File imageFile) async {
  setState(() {
    _isProcessing = true;
    _processingMessage = 'Vérification du contenu...';
  });

  try {
    // 1. Validation ML Kit : minimum 5 caractères
    print('🔄 Validation ML Kit en cours...');
    final validationResult = await _mlkitService.validateImageText(imageFile);

    print('📊 Résultat validation:');
    print('   - Caractères: ${validationResult.characterCount}');
    print('   - Valide: ${validationResult.isValid}');

    // 2. Si pas assez de caractères → Recommencer
    if (!validationResult.isValid) {
      setState(() {
        _isProcessing = false;
      });
      
      _showRetryDialog(
        title: 'Image non valide',
        message: validationResult.message,
        characterCount: validationResult.characterCount,
      );
      return;
    }

    // 3. Si validation OK → SIMULER l'envoi et afficher succès directement
    print('✅ Validation ML Kit réussie');
    setState(() {
      _processingMessage = 'Envoi de l\'image...';
    });

    // ✅ SIMULATION d'envoi (attendre 2 secondes pour effet réaliste)
    await Future.delayed(Duration(seconds: 2));

    print('✅ Simulation envoi terminée');
    
    // ✅ AFFICHER MESSAGE DE SUCCÈS DIRECTEMENT
    _showUploadSuccessDialog('Image validée et envoyée avec succès !');
    
  } catch (e) {
    print('❌ Erreur validation: $e');
    _showErrorDialog('Erreur lors de la validation');
  } finally {
    if (mounted) {
      setState(() {
        _isProcessing = false;
      });
    }
  }
}

// Dialog de succès (garder le même)
void _showUploadSuccessDialog(String message) {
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
              Icons.check_circle,
              color: AppColors.success,
              size: 40,
            ),
          )
              .animate()
              .scale(duration: 600.ms, curve: Curves.elasticOut),
          
          const SizedBox(height: AppDimensions.marginLarge),
          
          Text(
            'Image envoyée !',
            style: GoogleFonts.poppins(
              fontSize: 20,
              fontWeight: FontWeight.bold,
              color: AppColors.grey900,
            ),
          ),
          
          const SizedBox(height: AppDimensions.marginMedium),
          
          Text(
            message,
            style: GoogleFonts.inter(
              fontSize: 14,
              color: AppColors.grey600,
              height: 1.4,
            ),
            textAlign: TextAlign.center,
          ),
          
          const SizedBox(height: AppDimensions.marginLarge),
          
          Row(
            children: [
              Expanded(
                child: CustomButton(
                  text: 'Nouvelle photo',
                  onPressed: () {
                    Navigator.pop(context);
                    // Reste sur caméra pour une nouvelle photo
                  },
                  icon: Icons.camera_alt,
                ),
              ),
              const SizedBox(width: AppDimensions.marginMedium),
              Expanded(
                child: CustomButton(
                  text: 'Terminé',
                  onPressed: () {
                    Navigator.pop(context); // Fermer dialog
                    Navigator.pop(context); // Retour à l'accueil
                  },
                  variant: ButtonVariant.outline,
                ),
              ),
            ],
          ),
        ],
      ),
    ),
  );
}
  /// Dialog pour recommencer la photo
  void _showRetryDialog({
    required String title,
    required String message,
    required int characterCount,
  }) {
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
                color: AppColors.warning.withOpacity(0.1),
                shape: BoxShape.circle,
              ),
              child: const Icon(
                Icons.photo_camera,
                color: AppColors.warning,
                size: 40,
              ),
            ),
            const SizedBox(height: AppDimensions.marginLarge),
            
            Text(
              title,
              style: GoogleFonts.poppins(
                fontSize: 20,
                fontWeight: FontWeight.bold,
                color: AppColors.grey900,
              ),
              textAlign: TextAlign.center,
            ),
            
            const SizedBox(height: AppDimensions.marginMedium),
            
            Container(
              padding: const EdgeInsets.all(12),
              decoration: BoxDecoration(
                color: AppColors.warning.withOpacity(0.1),
                borderRadius: BorderRadius.circular(8),
              ),
              child: Text(
                '$characterCount/5 caractères',
                style: GoogleFonts.poppins(
                  fontSize: 16,
                  fontWeight: FontWeight.w600,
                  color: AppColors.warning,
                ),
              ),
            ),
            
            const SizedBox(height: AppDimensions.marginMedium),
            
            Text(
              message,
              style: GoogleFonts.inter(
                fontSize: 14,
                color: AppColors.grey600,
                height: 1.4,
              ),
              textAlign: TextAlign.center,
            ),
            
            const SizedBox(height: 8),
            
            Text(
              'Assurez-vous que le registre est bien visible et éclairé',
              style: GoogleFonts.inter(
                fontSize: 12,
                color: AppColors.grey500,
                fontStyle: FontStyle.italic,
              ),
              textAlign: TextAlign.center,
            ),
            
            const SizedBox(height: AppDimensions.marginXLarge),
            
            Row(
              children: [
                Expanded(
                  flex: 2,
                  child: CustomButton(
                    text: 'Reprendre',
                    onPressed: () {
                      Navigator.pop(context);
                      // Photo se reprend automatiquement
                    },
                    icon: Icons.camera_alt,
                  ),
                ),
                const SizedBox(width: AppDimensions.marginMedium),
                Expanded(
                  child: CustomButton(
                    text: 'Annuler',
                    onPressed: () => Navigator.pop(context),
                    variant: ButtonVariant.outline,
                  ),
                ),
              ],
            ),
          ],
        ),
      ),
    );
  }

  Future<void> _toggleFlash() async {
    if (!_isCameraInitialized) return;

    try {
      setState(() {
        _isFlashOn = !_isFlashOn;
      });

      await _cameraController!.setFlashMode(
        _isFlashOn ? FlashMode.torch : FlashMode.off,
      );
    } catch (e) {
      setState(() {
        _isFlashOn = false;
      });
    }
  }

  void _showErrorDialog(String message) {
    showDialog(
      context: context,
      builder: (context) => AlertDialog(
        title: Text(
          'Erreur',
          style: GoogleFonts.poppins(fontWeight: FontWeight.w600),
        ),
        content: Text(
          message,
          style: GoogleFonts.inter(),
        ),
        actions: [
          TextButton(
            onPressed: () => Navigator.pop(context),
            child: Text(
              'OK',
              style: GoogleFonts.poppins(
                color: AppColors.primary,
                fontWeight: FontWeight.w600,
              ),
            ),
          ),
        ],
      ),
    );
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      backgroundColor: AppColors.black,
      body: LoadingOverlay(
        isLoading: _isProcessing,
        message: _processingMessage,
        type: LoadingType.pulse,
        child: Stack(
          children: [
            // Prévisualisation caméra
            _buildCameraPreview(),
            
            // Overlay UI avec CADRE PLUS GRAND
            _buildCameraOverlay(),
            
            // Contrôles
            _buildCameraControls(),
          ],
        ),
      ),
    );
  }

  Widget _buildCameraPreview() {
    if (!_isCameraInitialized) {
      return const Center(
        child: LoadingWidget(
          message: 'Initialisation de la caméra...',
          color: AppColors.white,
        ),
      );
    }

    return SizedBox.expand(
      child: CameraPreview(_cameraController!),
    );
  }

  Widget _buildCameraOverlay() {
    return Container(
      width: double.infinity,
      height: double.infinity,
      child: CustomPaint(
        painter: CameraOverlayPainter(),
      ),
    );
  }

  Widget _buildCameraControls() {
    return SafeArea(
      child: Column(
        children: [
          // Header
          _buildHeader()
              .animate()
              .fadeIn(duration: 600.ms)
              .slideY(begin: -0.3, end: 0),
          
          const Spacer(),
          
          // Instructions
          _buildInstructions()
              .animate()
              .fadeIn(duration: 600.ms, delay: 200.ms),
          
          const SizedBox(height: AppDimensions.marginXLarge),
          
          // Contrôles de capture
          _buildCaptureControls()
              .animate()
              .fadeIn(duration: 600.ms, delay: 400.ms)
              .slideY(begin: 0.3, end: 0),
          
          const SizedBox(height: AppDimensions.marginLarge),
        ],
      ),
    );
  }

  Widget _buildHeader() {
    return Padding(
      padding: const EdgeInsets.all(AppDimensions.paddingLarge),
      child: Row(
        mainAxisAlignment: MainAxisAlignment.spaceBetween,
        children: [
          // Bouton retour
          IconButton(
            onPressed: () => Navigator.pop(context),
            icon: const Icon(
              Icons.arrow_back_ios,
              color: AppColors.white,
            ),
            style: IconButton.styleFrom(
              backgroundColor: AppColors.black.withOpacity(0.5),
              shape: const CircleBorder(),
            ),
          ),
          
          // Titre
          Text(
            AppStrings.scannerRegistre,
            style: GoogleFonts.poppins(
              fontSize: 18,
              fontWeight: FontWeight.w600,
              color: AppColors.white,
            ),
          ),
          
          // Bouton flash
          IconButton(
            onPressed: _toggleFlash,
            icon: Icon(
              _isFlashOn ? Icons.flash_on : Icons.flash_off,
              color: AppColors.white,
            ),
            style: IconButton.styleFrom(
              backgroundColor: AppColors.black.withOpacity(0.5),
              shape: const CircleBorder(),
            ),
          ),
        ],
      ),
    );
  }

  Widget _buildInstructions() {
    return Container(
      margin: const EdgeInsets.symmetric(horizontal: AppDimensions.paddingLarge),
      padding: const EdgeInsets.all(AppDimensions.paddingMedium),
      decoration: BoxDecoration(
        color: AppColors.black.withOpacity(0.7),
        borderRadius: BorderRadius.circular(AppDimensions.radiusMedium),
      ),
      child: Column(
        children: [
          Text(
            'Positionnez le document dans le cadre',
            style: GoogleFonts.inter(
              fontSize: 14,
              color: AppColors.white,
              fontWeight: FontWeight.w600,
            ),
            textAlign: TextAlign.center,
          ),
          const SizedBox(height: 4),
          Text(
            'Vérification automatique ',
            style: GoogleFonts.inter(
              fontSize: 12,
              color: AppColors.white.withOpacity(0.8),
            ),
            textAlign: TextAlign.center,
          ),
        ],
      ),
    );
  }

  Widget _buildCaptureControls() {
    return Padding(
      padding: const EdgeInsets.symmetric(horizontal: AppDimensions.paddingLarge),
      child: Row(
        mainAxisAlignment: MainAxisAlignment.spaceEvenly,
        children: [
          // Galerie
          _buildControlButton(
            icon: Icons.photo_library,
            onPressed: _pickFromGallery,
          ),
          
          // Capture
          GestureDetector(
            onTap: _takePicture,
            child: Container(
              width: 80,
              height: 80,
              decoration: BoxDecoration(
                color: AppColors.white,
                shape: BoxShape.circle,
                border: Border.all(
                  color: AppColors.primary,
                  width: 4,
                ),
                boxShadow: [
                  BoxShadow(
                    color: AppColors.primary.withOpacity(0.3),
                    spreadRadius: 0,
                    blurRadius: 20,
                    offset: const Offset(0, 8),
                  ),
                ],
              ),
              child: const Icon(
                Icons.camera_alt,
                color: AppColors.primary,
                size: 32,
              ),
            ),
          )
              .animate(onPlay: (controller) => controller.repeat(reverse: true))
              .scale(
                duration: 2000.ms,
                begin: const Offset(1.0, 1.0),
                end: const Offset(1.05, 1.05),
              ),
          
          // Retourner caméra
          _buildControlButton(
            icon: Icons.flip_camera_ios,
            onPressed: () {
              // TODO: Implémenter changement de caméra
            },
          ),
        ],
      ),
    );
  }

  Widget _buildControlButton({
    required IconData icon,
    required VoidCallback onPressed,
  }) {
    return IconButton(
      onPressed: onPressed,
      icon: Icon(
        icon,
        color: AppColors.white,
        size: 28,
      ),
      style: IconButton.styleFrom(
        backgroundColor: AppColors.black.withOpacity(0.5),
        shape: const CircleBorder(),
        padding: const EdgeInsets.all(16),
      ),
    );
  }
}

// Painter pour overlay avec CADRE PLUS GRAND
class CameraOverlayPainter extends CustomPainter {
  @override
  void paint(Canvas canvas, Size size) {
    final paint = Paint()
      ..color = AppColors.black.withOpacity(0.5)
      ..style = PaintingStyle.fill;

    final overlayPaint = Paint()
      ..color = AppColors.primary
      ..style = PaintingStyle.stroke
      ..strokeWidth = 3.0;

    // CADRE PLUS GRAND : 90% width, 60% height
    final frameWidth = size.width * 0.9;  // Augmenté de 0.8 à 0.9
    final frameHeight = size.height * 0.6; // Augmenté de 0.4 à 0.6
    final frameLeft = (size.width - frameWidth) / 2;
    final frameTop = (size.height - frameHeight) / 2;

    final frameRect = Rect.fromLTWH(frameLeft, frameTop, frameWidth, frameHeight);

    // Dessiner l'overlay sombre avec trou transparent
    final path = Path()
      ..addRect(Rect.fromLTWH(0, 0, size.width, size.height))
      ..addRRect(RRect.fromRectAndRadius(frameRect, const Radius.circular(12)))
      ..fillType = PathFillType.evenOdd;

    canvas.drawPath(path, paint);

    // Dessiner le cadre de scan
    canvas.drawRRect(
      RRect.fromRectAndRadius(frameRect, const Radius.circular(12)),
      overlayPaint,
    );

    // Coins du cadre (plus grands)
    final cornerLength = 25.0; // Augmenté de 20 à 25
    final cornerPaint = Paint()
      ..color = AppColors.primary
      ..style = PaintingStyle.stroke
      ..strokeWidth = 4.0
      ..strokeCap = StrokeCap.round;

    // Dessiner tous les coins...
    // Coin supérieur gauche
    canvas.drawLine(
      Offset(frameLeft, frameTop + cornerLength),
      Offset(frameLeft, frameTop),
      cornerPaint,
    );
    canvas.drawLine(
      Offset(frameLeft, frameTop),
      Offset(frameLeft + cornerLength, frameTop),
      cornerPaint,
    );

    // Coin supérieur droit
    canvas.drawLine(
      Offset(frameLeft + frameWidth - cornerLength, frameTop),
      Offset(frameLeft + frameWidth, frameTop),
      cornerPaint,
    );
    canvas.drawLine(
      Offset(frameLeft + frameWidth, frameTop),
      Offset(frameLeft + frameWidth, frameTop + cornerLength),
      cornerPaint,
    );

    // Coin inférieur gauche
    canvas.drawLine(
      Offset(frameLeft, frameTop + frameHeight - cornerLength),
      Offset(frameLeft, frameTop + frameHeight),
      cornerPaint,
    );
    canvas.drawLine(
      Offset(frameLeft, frameTop + frameHeight),
      Offset(frameLeft + cornerLength, frameTop + frameHeight),
      cornerPaint,
    );

    // Coin inférieur droit
    canvas.drawLine(
      Offset(frameLeft + frameWidth - cornerLength, frameTop + frameHeight),
      Offset(frameLeft + frameWidth, frameTop + frameHeight),
      cornerPaint,
    );
    canvas.drawLine(
      Offset(frameLeft + frameWidth, frameTop + frameHeight),
      Offset(frameLeft + frameWidth, frameTop + frameHeight - cornerLength),
      cornerPaint,
    );
  }

  @override
  bool shouldRepaint(CameraOverlayPainter oldDelegate) => false;
}