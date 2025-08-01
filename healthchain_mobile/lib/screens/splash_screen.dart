import 'package:flutter/material.dart';
import 'package:flutter_animate/flutter_animate.dart';
import 'package:google_fonts/google_fonts.dart';
import '../constants/colors.dart';
import '../constants/dimensions.dart';
import '../constants/strings.dart';
import '../config.dart';
import '../services/storage_service.dart';
import '../widgets/animated_logo.dart';
import 'welcome_screen.dart';
import 'home_screen.dart';
import 'dart:math' as math;


class SplashScreen extends StatefulWidget {
  const SplashScreen({super.key});

  @override
  State<SplashScreen> createState() => _SplashScreenState();
}

class _SplashScreenState extends State<SplashScreen>
    with TickerProviderStateMixin {
  late AnimationController _logoController;
  late AnimationController _particlesController;
  
  @override
  void initState() {
    super.initState();
    
    _logoController = AnimationController(
      duration: const Duration(milliseconds: 2000),
      vsync: this,
    );
    
    _particlesController = AnimationController(
      duration: const Duration(milliseconds: 3000),
      vsync: this,
    );
    
    _startAnimations();
    _navigateAfterDelay();
  }

  void _startAnimations() {
    _logoController.forward();
    _particlesController.repeat();
  }

  void _navigateAfterDelay() async {
    await Future.delayed(AppConfig.splashDuration);
    
    if (mounted) {
      final storageService = StorageService();
      final isOnboardingCompleted = await storageService.isOnboardingCompleted();
      
      Navigator.pushReplacement(
        context,
        PageRouteBuilder(
          pageBuilder: (context, animation, secondaryAnimation) =>
              isOnboardingCompleted ? const WelcomeScreen() : const WelcomeScreen(),
          transitionDuration: const Duration(milliseconds: 800),
          transitionsBuilder: (context, animation, secondaryAnimation, child) {
            return FadeTransition(
              opacity: animation,
              child: SlideTransition(
                position: animation.drive(
                  Tween(begin: const Offset(0.0, 0.3), end: Offset.zero),
                ),
                child: child,
              ),
            );
          },
        ),
      );
    }
  }

  @override
  void dispose() {
    _logoController.dispose();
    _particlesController.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      body: Container(
        width: double.infinity,
        height: double.infinity,
        decoration: const BoxDecoration(
          gradient: AppColors.backgroundGradient,
        ),
        child: Stack(
          children: [
            // Particules d'arrière-plan
            _buildParticlesBackground(),
            
            // Contenu principal
            Center(
              child: Column(
                mainAxisAlignment: MainAxisAlignment.center,
                children: [
                  // Logo animé
                  AnimatedLogo(
                    controller: _logoController,
                    size: 120,
                  )
                      .animate()
                      .scale(duration: 1000.ms, curve: Curves.elasticOut)
                      .then()
                      .shimmer(duration: 1500.ms, color: AppColors.primaryLight),
                  
                  const SizedBox(height: AppDimensions.marginXLarge),
                  
                  // Nom de l'app
                  Text(
                    AppStrings.appName,
                    style: GoogleFonts.poppins(
                      fontSize: AppDimensions.fontSizeDisplay,
                      fontWeight: FontWeight.bold,
                      color: AppColors.primary,
                      letterSpacing: 1.2,
                    ),
                  )
                      .animate()
                      .fadeIn(duration: 800.ms, delay: 500.ms)
                      .slideY(begin: 0.3, end: 0),
                  
                  const SizedBox(height: AppDimensions.marginMedium),
                  
                  // Tagline
                  Text(
                    AppStrings.appTagline,
                    style: GoogleFonts.inter(
                      fontSize: AppDimensions.fontSizeLarge,
                      fontWeight: FontWeight.w500,
                      color: AppColors.grey600,
                      letterSpacing: 0.5,
                    ),
                  )
                      .animate()
                      .fadeIn(duration: 800.ms, delay: 700.ms)
                      .slideY(begin: 0.3, end: 0),
                  
                  const SizedBox(height: AppDimensions.marginXXLarge),
                  
                  // Indicateur de chargement
                  _buildLoadingIndicator()
                      .animate()
                      .fadeIn(duration: 600.ms, delay: 1200.ms),
                ],
              ),
            ),
            
            // Version en bas
            Positioned(
              bottom: AppDimensions.paddingLarge,
              left: 0,
              right: 0,
              child: Text(
                'Version ${AppStrings.version}',
                textAlign: TextAlign.center,
                style: GoogleFonts.inter(
                  fontSize: AppDimensions.fontSizeSmall,
                  color: AppColors.grey500,
                ),
              )
                  .animate()
                  .fadeIn(duration: 600.ms, delay: 1500.ms),
            ),
          ],
        ),
      ),
    );
  }

  Widget _buildParticlesBackground() {
    return AnimatedBuilder(
      animation: _particlesController,
      builder: (context, child) {
        return CustomPaint(
          painter: ParticlesPainter(_particlesController.value),
          size: Size.infinite,
        );
      },
    );
  }

  Widget _buildLoadingIndicator() {
    return Column(
      children: [
        // Barre de progression avec gradient
        Container(
          width: 200,
          height: 4,
          decoration: BoxDecoration(
            borderRadius: BorderRadius.circular(2),
            color: AppColors.grey200,
          ),
          child: AnimatedBuilder(
            animation: _logoController,
            builder: (context, child) {
              return LinearProgressIndicator(
                value: _logoController.value,
                backgroundColor: Colors.transparent,
                valueColor: const AlwaysStoppedAnimation<Color>(AppColors.primary),
              );
            },
          ),
        ),
        
        const SizedBox(height: AppDimensions.marginMedium),
        
        // Texte de chargement
        Text(
          'Initialisation...',
          style: GoogleFonts.inter(
            fontSize: AppDimensions.fontSizeMedium,
            color: AppColors.grey600,
            fontWeight: FontWeight.w500,
          ),
        ),
      ],
    );
  }
}

// Painter pour les particules animées
class ParticlesPainter extends CustomPainter {
  final double animationValue;
  
  ParticlesPainter(this.animationValue);

  @override
   void paint(Canvas canvas, Size size) {
    final paint = Paint()
      ..color = AppColors.primary.withOpacity(0.1)
      ..style = PaintingStyle.fill;

    // Dessiner des particules flottantes
    for (int i = 0; i < 20; i++) {
      final x = (size.width * 0.1) + (i * size.width * 0.04) + 
                (50 * math.sin(animationValue + i * 0.1));
      final y = (size.height * 0.2) + (i * size.height * 0.04) + 
                (30 * math.cos(animationValue * 2 + i * 0.2));
      
      final radius = 2 + (3 * math.sin(animationValue + i * 0.1).abs());
      
      canvas.drawCircle(
        Offset(x % size.width, y % size.height),
        radius,
        paint,
      );
    }
  }

  @override
  bool shouldRepaint(ParticlesPainter oldDelegate) {
    return oldDelegate.animationValue != animationValue;
  }
}