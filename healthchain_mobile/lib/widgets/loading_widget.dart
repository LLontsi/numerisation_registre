import 'package:flutter/material.dart';
import 'package:flutter_animate/flutter_animate.dart';
import 'package:google_fonts/google_fonts.dart';
import '../constants/colors.dart';
import '../constants/dimensions.dart';

enum LoadingType { circular, pulse, dots, wave }

class LoadingWidget extends StatelessWidget {
  final String? message;
  final LoadingType type;
  final Color? color;
  final double size;

  const LoadingWidget({
    super.key,
    this.message,
    this.type = LoadingType.circular,
    this.color,
    this.size = 40,
  });

  @override
  Widget build(BuildContext context) {
    return Column(
      mainAxisSize: MainAxisSize.min,
      children: [
        _buildLoadingIndicator(),
        if (message != null) ...[
          const SizedBox(height: AppDimensions.marginMedium),
          Text(
            message!,
            style: GoogleFonts.inter(
              fontSize: AppDimensions.fontSizeMedium,
              color: AppColors.grey600,
              fontWeight: FontWeight.w500,
            ),
            textAlign: TextAlign.center,
          ),
        ],
      ],
    );
  }

  Widget _buildLoadingIndicator() {
    switch (type) {
      case LoadingType.circular:
        return _buildCircularLoading();
      case LoadingType.pulse:
        return _buildPulseLoading();
      case LoadingType.dots:
        return _buildDotsLoading();
      case LoadingType.wave:
        return _buildWaveLoading();
    }
  }

  Widget _buildCircularLoading() {
    return SizedBox(
      width: size,
      height: size,
      child: CircularProgressIndicator(
        strokeWidth: 3,
        valueColor: AlwaysStoppedAnimation<Color>(
          color ?? AppColors.primary,
        ),
      ),
    );
  }

  Widget _buildPulseLoading() {
    return Container(
      width: size,
      height: size,
      decoration: BoxDecoration(
        color: color ?? AppColors.primary,
        shape: BoxShape.circle,
      ),
    )
        .animate(onPlay: (controller) => controller.repeat())
        .scale(
          begin: const Offset(0.8, 0.8),
          end: const Offset(1.2, 1.2),
          duration: 1000.ms,
        )
        .then()
        .scale(
          begin: const Offset(1.2, 1.2),
          end: const Offset(0.8, 0.8),
          duration: 1000.ms,
        );
  }

  Widget _buildDotsLoading() {
    return Row(
      mainAxisSize: MainAxisSize.min,
      children: List.generate(3, (index) {
        return Container(
          width: size / 4,
          height: size / 4,
          margin: EdgeInsets.symmetric(horizontal: size / 16),
          decoration: BoxDecoration(
            color: color ?? AppColors.primary,
            shape: BoxShape.circle,
          ),
        )
            .animate(onPlay: (controller) => controller.repeat())
            .scale(
              begin: const Offset(0.5, 0.5),
              end: const Offset(1.0, 1.0),
              duration: 600.ms,
              delay: Duration(milliseconds: index * 200),
            )
            .then()
            .scale(
              begin: const Offset(1.0, 1.0),
              end: const Offset(0.5, 0.5),
              duration: 600.ms,
            );
      }),
    );
  }

  Widget _buildWaveLoading() {
    return Row(
      mainAxisSize: MainAxisSize.min,
      children: List.generate(5, (index) {
        return Container(
          width: size / 8,
          height: size,
          margin: EdgeInsets.symmetric(horizontal: size / 32),
          decoration: BoxDecoration(
            color: color ?? AppColors.primary,
            borderRadius: BorderRadius.circular(size / 16),
          ),
        )
            .animate(onPlay: (controller) => controller.repeat())
            .scaleY(
              begin: 0.3,
              end: 1.0,
              duration: 800.ms,
              delay: Duration(milliseconds: index * 100),
            )
            .then()
            .scaleY(
              begin: 1.0,
              end: 0.3,
              duration: 800.ms,
            );
      }),
    );
  }
}

// Widget overlay de chargement
class LoadingOverlay extends StatelessWidget {
  final Widget child;
  final bool isLoading;
  final String? message;
  final LoadingType type;

  const LoadingOverlay({
    super.key,
    required this.child,
    required this.isLoading,
    this.message,
    this.type = LoadingType.circular,
  });

  @override
  Widget build(BuildContext context) {
    return Stack(
      children: [
        child,
        if (isLoading)
          Container(
            color: AppColors.black.withOpacity(0.3),
            child: Center(
              child: Container(
                padding: const EdgeInsets.all(AppDimensions.paddingLarge),
                decoration: BoxDecoration(
                  color: AppColors.white,
                  borderRadius: BorderRadius.circular(AppDimensions.radiusLarge),
                  boxShadow: [
                    BoxShadow(
                      color: AppColors.black.withOpacity(0.1),
                      spreadRadius: 0,
                      blurRadius: 10,
                      offset: const Offset(0, 5),
                    ),
                  ],
                ),
                child: LoadingWidget(
                  message: message,
                  type: type,
                ),
              ),
            ),
          )
              .animate()
              .fadeIn(duration: 200.ms),
      ],
    );
  }
}