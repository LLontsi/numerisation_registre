import 'package:flutter/material.dart';
import 'package:flutter_animate/flutter_animate.dart';
import '../constants/colors.dart';
import 'dart:math' as math;

class AnimatedLogo extends StatelessWidget {
  final AnimationController controller;
  final double size;
  final Color? color;

  const AnimatedLogo({
    super.key,
    required this.controller,
    this.size = 80,
    this.color,
  });

  @override
  Widget build(BuildContext context) {
    return AnimatedBuilder(
      animation: controller,
      builder: (context, child) {
        return CustomPaint(
          size: Size(size, size),
          painter: HealthChainLogoPainter(
            animationValue: controller.value,
            primaryColor: color ?? AppColors.primary,
          ),
        );
      },
    );
  }
}

class HealthChainLogoPainter extends CustomPainter {
  final double animationValue;
  final Color primaryColor;

  HealthChainLogoPainter({
    required this.animationValue,
    required this.primaryColor,
  });

  @override
  void paint(Canvas canvas, Size size) {
    final center = Offset(size.width / 2, size.height / 2);
    final radius = size.width / 2;

    // Pinceau pour le cercle principal
    final mainCirclePaint = Paint()
      ..color = primaryColor
      ..style = PaintingStyle.stroke
      ..strokeWidth = 3.0;

    // Pinceau pour les éléments internes
    final innerPaint = Paint()
      ..color = primaryColor
      ..style = PaintingStyle.fill;

    // Pinceau pour les particules blockchain
    final blockchainPaint = Paint()
      ..color = AppColors.secondary
      ..style = PaintingStyle.fill;

    // Animation du cercle principal (de 0 à 360 degrés)
    final sweepAngle = animationValue * 2 * 3.14159;
    canvas.drawArc(
      Rect.fromCircle(center: center, radius: radius - 5),
      -3.14159 / 2, // Commence en haut
      sweepAngle,
      false,
      mainCirclePaint,
    );

    // Croix médicale au centre (animée)
    if (animationValue > 0.3) {
      final crossSize = (radius * 0.4) * ((animationValue - 0.3) / 0.7);
      final crossThickness = crossSize * 0.3;

      // Barre verticale
      canvas.drawRRect(
        RRect.fromRectAndRadius(
          Rect.fromCenter(
            center: center,
            width: crossThickness,
            height: crossSize,
          ),
          const Radius.circular(4),
        ),
        innerPaint,
      );

      // Barre horizontale
      canvas.drawRRect(
        RRect.fromRectAndRadius(
          Rect.fromCenter(
            center: center,
            width: crossSize,
            height: crossThickness,
          ),
          const Radius.circular(4),
        ),
        innerPaint,
      );
    }

    // Particules blockchain qui tournent (animées)
    if (animationValue > 0.5) {
      final particleOpacity = ((animationValue - 0.5) / 0.5);
      blockchainPaint.color = AppColors.secondary.withOpacity(particleOpacity);

      for (int i = 0; i < 6; i++) {
        final angle = (i * 3.14159 / 3) + (animationValue * 2 * 3.14159);
        final particleRadius = radius * 0.7;
        final particleX = center.dx + particleRadius * math.cos(angle);
        final particleY = center.dy + particleRadius * math.sin(angle);

        // Petit carré blockchain
        canvas.drawRRect(
          RRect.fromRectAndRadius(
            Rect.fromCenter(
              center: Offset(particleX, particleY),
              width: 4,
              height: 4,
            ),
            const Radius.circular(1),
          ),
          blockchainPaint,
        );
      }
    }

    // Points de données OCR (animés en dernier)
    if (animationValue > 0.7) {
      final dataOpacity = ((animationValue - 0.7) / 0.3);
      final dataPaint = Paint()
        ..color = AppColors.accent.withOpacity(dataOpacity)
        ..style = PaintingStyle.fill;

      // Points de données autour de la croix
      final dataPoints = [
        Offset(center.dx - radius * 0.3, center.dy - radius * 0.2),
        Offset(center.dx + radius * 0.3, center.dy - radius * 0.2),
        Offset(center.dx - radius * 0.3, center.dy + radius * 0.2),
        Offset(center.dx + radius * 0.3, center.dy + radius * 0.2),
      ];

      for (final point in dataPoints) {
        canvas.drawCircle(point, 2, dataPaint);
      }
    }
  }

  @override
  bool shouldRepaint(HealthChainLogoPainter oldDelegate) {
    return oldDelegate.animationValue != animationValue;
  }
}