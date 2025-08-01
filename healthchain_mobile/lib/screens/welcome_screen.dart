import 'package:flutter/material.dart';
import 'package:flutter_animate/flutter_animate.dart';
import 'package:google_fonts/google_fonts.dart';
import '../constants/colors.dart';
import '../constants/dimensions.dart';
import '../constants/strings.dart';
import '../widgets/custom_button.dart';
import '../services/storage_service.dart';
import 'auth/login_screen.dart';
import 'home_screen.dart';

class WelcomeScreen extends StatefulWidget {
  const WelcomeScreen({super.key});

  @override
  State<WelcomeScreen> createState() => _WelcomeScreenState();
}

class _WelcomeScreenState extends State<WelcomeScreen>
    with TickerProviderStateMixin {
  late AnimationController _animationController;
  late PageController _pageController;
  int _currentPage = 0;

  final List<WelcomePageData> _pages = [
    WelcomePageData(
      icon: Icons.document_scanner,
      title: AppStrings.ocrIntelligent,
      subtitle: 'TrOCR Fine-tuné',
      description: AppStrings.ocrDescription,
      color: AppColors.primary,
    ),
    WelcomePageData(
      icon: Icons.security,
      title: AppStrings.blockchainSecurise,
      subtitle: 'Intégrité garantie',
      description: AppStrings.blockchainDescription,
      color: AppColors.secondary,
    ),
    WelcomePageData(
      icon: Icons.analytics,
      title: AppStrings.iaDatasets,
      subtitle: 'ML prêt à l\'emploi',
      description: AppStrings.iaDescription,
      color: AppColors.accent,
    ),
  ];

  @override
  void initState() {
    super.initState();
    _animationController = AnimationController(
      duration: const Duration(milliseconds: 1000),
      vsync: this,
    );
    _pageController = PageController();
    _animationController.forward();
  }

  @override
  void dispose() {
    _animationController.dispose();
    _pageController.dispose();
    super.dispose();
  }

  void _nextPage() {
    if (_currentPage < _pages.length - 1) {
      _pageController.nextPage(
        duration: const Duration(milliseconds: 300),
        curve: Curves.easeInOut,
      );
    } else {
      _navigateToAuth();
    }
  }

  void _skipToAuth() {
    _navigateToAuth();
  }

  void _navigateToAuth() async {
    final storageService = StorageService();
    await storageService.setOnboardingCompleted(true);

    if (mounted) {
      Navigator.pushReplacement(
        context,
        PageRouteBuilder(
          pageBuilder: (context, animation, secondaryAnimation) =>
              const HomeScreen(),
          transitionDuration: const Duration(milliseconds: 600),
          transitionsBuilder: (context, animation, secondaryAnimation, child) {
            return SlideTransition(
              position: animation.drive(
                Tween(begin: const Offset(1.0, 0.0), end: Offset.zero),
              ),
              child: child,
            );
          },
        ),
      );
    }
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
        child: SafeArea(
          child: Column(
            children: [
              _buildHeader(),
              Expanded(
                child: PageView.builder(
                  controller: _pageController,
                  onPageChanged: (index) {
                    setState(() {
                      _currentPage = index;
                    });
                  },
                  itemCount: _pages.length,
                  itemBuilder: (context, index) {
                    return _buildPage(_pages[index], index);
                  },
                ),
              ),
              _buildPageIndicators(),
              const SizedBox(height: AppDimensions.marginLarge),
              _buildActionButtons(),
              const SizedBox(height: AppDimensions.marginLarge),
            ],
          ),
        ),
      ),
    );
  }

  Widget _buildHeader() {
    return Padding(
      padding: const EdgeInsets.all(AppDimensions.paddingLarge),
      child: Row(
        mainAxisAlignment: MainAxisAlignment.spaceBetween,
        children: [
          Text(
            AppStrings.appName,
            style: GoogleFonts.poppins(
              fontSize: 20,
              fontWeight: FontWeight.w600,
              color: AppColors.primary,
            ),
          ),
          TextButton(
            onPressed: _skipToAuth,
            style: TextButton.styleFrom(
              foregroundColor: AppColors.grey600,
              padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 8),
            ),
            child: Text(
              AppStrings.passer,
              style: GoogleFonts.inter(
                fontSize: 14,
                fontWeight: FontWeight.w500,
              ),
            ),
          ),
        ],
      ),
    ).animate().fadeIn(duration: 600.ms).slideY(begin: -0.2, end: 0);
  }

  Widget _buildPage(WelcomePageData pageData, int index) {
    return Padding(
      padding: const EdgeInsets.symmetric(horizontal: AppDimensions.paddingLarge),
      child: Column(
        mainAxisAlignment: MainAxisAlignment.center,
        children: [
          _buildAnimatedIcon(pageData.icon, pageData.color),
          const SizedBox(height: AppDimensions.marginXLarge),
          Text(
            pageData.title,
            style: GoogleFonts.poppins(
              fontSize: 28,
              fontWeight: FontWeight.bold,
              color: AppColors.grey900,
              height: 1.2,
            ),
            textAlign: TextAlign.center,
          )
              .animate()
              .fadeIn(duration: 800.ms, delay: Duration(milliseconds: 200 * index))
              .slideY(begin: 0.3, end: 0),
          const SizedBox(height: AppDimensions.marginMedium),
          Text(
            pageData.subtitle,
            style: GoogleFonts.inter(
              fontSize: 16,
              fontWeight: FontWeight.w500,
              color: pageData.color,
            ),
            textAlign: TextAlign.center,
          )
              .animate()
              .fadeIn(duration: 800.ms, delay: Duration(milliseconds: 400 + (200 * index)))
              .slideY(begin: 0.3, end: 0),
          const SizedBox(height: AppDimensions.marginLarge),
          Text(
            pageData.description,
            style: GoogleFonts.inter(
              fontSize: 16,
              color: AppColors.grey700,
              height: 1.5,
            ),
            textAlign: TextAlign.center,
          )
              .animate()
              .fadeIn(duration: 800.ms, delay: Duration(milliseconds: 600 + (200 * index)))
              .slideY(begin: 0.3, end: 0),
        ],
      ),
    );
  }

  Widget _buildAnimatedIcon(IconData icon, Color color) {
    return Container(
      width: 120,
      height: 120,
      decoration: BoxDecoration(
        gradient: RadialGradient(
          colors: [
            color.withOpacity(0.1),
            color.withOpacity(0.05),
          ],
        ),
        shape: BoxShape.circle,
        border: Border.all(
          color: color.withOpacity(0.2),
          width: 2,
        ),
        boxShadow: [
          BoxShadow(
            color: color.withOpacity(0.15),
            spreadRadius: 0,
            blurRadius: 20,
            offset: const Offset(0, 8),
          ),
        ],
      ),
      child: Icon(
        icon,
        size: 50,
        color: color,
      ),
    )
        .animate(onPlay: (controller) => controller.repeat(reverse: true))
        .scale(duration: 2000.ms, begin: const Offset(1.0, 1.0), end: const Offset(1.05, 1.05))
        .then()
        .scale(duration: 2000.ms, begin: const Offset(1.05, 1.05), end: const Offset(1.0, 1.0));
  }

  Widget _buildPageIndicators() {
    return Row(
      mainAxisAlignment: MainAxisAlignment.center,
      children: List.generate(_pages.length, (index) {
        return AnimatedContainer(
          duration: const Duration(milliseconds: 300),
          margin: const EdgeInsets.symmetric(horizontal: 4),
          width: _currentPage == index ? 24 : 8,
          height: 8,
          decoration: BoxDecoration(
            color: _currentPage == index
                ? _pages[_currentPage].color
                : AppColors.grey300,
            borderRadius: BorderRadius.circular(4),
          ),
        );
      }),
    );
  }

  Widget _buildActionButtons() {
    return Padding(
      padding: const EdgeInsets.symmetric(horizontal: AppDimensions.paddingLarge),
      child: Column(
        children: [
          CustomButton(
            text: _currentPage == _pages.length - 1 ? AppStrings.getStarted : AppStrings.suivant,
            onPressed: _nextPage,
            backgroundColor: _pages[_currentPage].color,
            icon: _currentPage == _pages.length - 1 
                ? Icons.arrow_forward 
                : Icons.navigate_next,
            isExpanded: true,
          )
              .animate()
              .fadeIn(duration: 600.ms, delay: 800.ms)
              .slideY(begin: 0.3, end: 0),
          
          if (_currentPage == _pages.length - 1) ...[
            const SizedBox(height: AppDimensions.marginMedium),
            Container(
              padding: const EdgeInsets.all(AppDimensions.paddingMedium),
              decoration: BoxDecoration(
                color: AppColors.success.withOpacity(0.1),
                borderRadius: BorderRadius.circular(AppDimensions.radiusLarge),
                border: Border.all(
                  color: AppColors.success.withOpacity(0.3),
                  width: 1,
                ),
              ),
              child: Row(
                children: [
                  Icon(
                    Icons.shield_outlined,
                    color: AppColors.success,
                    size: AppDimensions.iconSizeMedium,
                  ),
                  const SizedBox(width: AppDimensions.marginMedium),
                  Expanded(
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        Text(
                          AppStrings.donneesSecurisees,
                          style: GoogleFonts.inter(
                            fontSize: AppDimensions.fontSizeSmall,
                            fontWeight: FontWeight.w600,
                            color: AppColors.success,
                          ),
                        ),
                        Text(
                          AppStrings.conformeReglementation,
                          style: GoogleFonts.inter(
                            fontSize: AppDimensions.fontSizeSmall,
                            color: AppColors.grey600,
                          ),
                        ),
                      ],
                    ),
                  ),
                ],
              ),
            )
                .animate()
                .fadeIn(duration: 600.ms, delay: 1200.ms)
                .slideY(begin: 0.3, end: 0),
          ],
        ],
      ),
    );
  }
}

class WelcomePageData {
  final IconData icon;
  final String title;
  final String subtitle;
  final String description;
  final Color color;

  WelcomePageData({
    required this.icon,
    required this.title,
    required this.subtitle,
    required this.description,
    required this.color,
  });
}