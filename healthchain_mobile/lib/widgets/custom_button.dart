import 'package:flutter/material.dart';
import 'package:flutter_animate/flutter_animate.dart';
import 'package:google_fonts/google_fonts.dart';
import '../constants/colors.dart';
import '../constants/dimensions.dart';

enum ButtonVariant { filled, outline, text }
enum ButtonSize { small, medium, large }

class CustomButton extends StatefulWidget {
  final String text;
  final VoidCallback? onPressed;
  final ButtonVariant variant;
  final ButtonSize size;
  final Color? backgroundColor;
  final Color? textColor;
  final Color? borderColor;
  final IconData? icon;
  final bool isLoading;
  final bool isExpanded;
  final Widget? child;

  const CustomButton({
    super.key,
    required this.text,
    this.onPressed,
    this.variant = ButtonVariant.filled,
    this.size = ButtonSize.medium,
    this.backgroundColor,
    this.textColor,
    this.borderColor,
    this.icon,
    this.isLoading = false,
    this.isExpanded = false,
    this.child,
  });

  @override
  State<CustomButton> createState() => _CustomButtonState();
}

class _CustomButtonState extends State<CustomButton>
    with SingleTickerProviderStateMixin {
  late AnimationController _animationController;
  bool _isPressed = false;

  @override
  void initState() {
    super.initState();
    _animationController = AnimationController(
      duration: const Duration(milliseconds: 150),
      vsync: this,
    );
  }

  @override
  void dispose() {
    _animationController.dispose();
    super.dispose();
  }

  void _onTapDown(TapDownDetails details) {
    setState(() {
      _isPressed = true;
    });
    _animationController.forward();
  }

  void _onTapUp(TapUpDetails details) {
    setState(() {
      _isPressed = false;
    });
    _animationController.reverse();
  }

  void _onTapCancel() {
    setState(() {
      _isPressed = false;
    });
    _animationController.reverse();
  }

  @override
  Widget build(BuildContext context) {
    final isEnabled = widget.onPressed != null && !widget.isLoading;
    
    return AnimatedBuilder(
      animation: _animationController,
      builder: (context, child) {
        return Transform.scale(
          scale: 1.0 - (_animationController.value * 0.05),
          child: GestureDetector(
            onTapDown: isEnabled ? _onTapDown : null,
            onTapUp: isEnabled ? _onTapUp : null,
            onTapCancel: isEnabled ? _onTapCancel : null,
            onTap: isEnabled ? widget.onPressed : null,
            child: AnimatedContainer(
              duration: const Duration(milliseconds: 200),
              width: widget.isExpanded ? double.infinity : null,
              height: _getButtonHeight(),
              padding: _getButtonPadding(),
              decoration: _getButtonDecoration(isEnabled),
              child: widget.child ?? _buildButtonContent(),
            ),
          ),
        );
      },
    );
  }

  Widget _buildButtonContent() {
    if (widget.isLoading) {
      return _buildLoadingContent();
    }

    return Row(
      mainAxisSize: widget.isExpanded ? MainAxisSize.max : MainAxisSize.min,
      mainAxisAlignment: MainAxisAlignment.center,
      children: [
        if (widget.icon != null) ...[
          Icon(
            widget.icon,
            size: _getIconSize(),
            color: _getTextColor(),
          ),
          const SizedBox(width: AppDimensions.marginSmall),
        ],
        Flexible(
          child: Text(
            widget.text,
            style: _getTextStyle(),
            textAlign: TextAlign.center,
            overflow: TextOverflow.ellipsis,
          ),
        ),
      ],
    );
  }

  Widget _buildLoadingContent() {
    return Row(
      mainAxisSize: widget.isExpanded ? MainAxisSize.max : MainAxisSize.min,
      mainAxisAlignment: MainAxisAlignment.center,
      children: [
        SizedBox(
          width: _getIconSize(),
          height: _getIconSize(),
          child: CircularProgressIndicator(
            strokeWidth: 2,
            valueColor: AlwaysStoppedAnimation<Color>(_getTextColor()),
          ),
        ),
        const SizedBox(width: AppDimensions.marginSmall),
        Text(
          'Chargement...',
          style: _getTextStyle(),
        ),
      ],
    );
  }

  double _getButtonHeight() {
    switch (widget.size) {
      case ButtonSize.small:
        return 40;
      case ButtonSize.medium:
        return AppDimensions.buttonHeight;
      case ButtonSize.large:
        return 64;
    }
  }

  EdgeInsets _getButtonPadding() {
    switch (widget.size) {
      case ButtonSize.small:
        return const EdgeInsets.symmetric(
          horizontal: AppDimensions.paddingMedium,
          vertical: AppDimensions.paddingSmall,
        );
      case ButtonSize.medium:
        return const EdgeInsets.symmetric(
          horizontal: AppDimensions.paddingLarge,
          vertical: AppDimensions.paddingMedium,
        );
      case ButtonSize.large:
        return const EdgeInsets.symmetric(
          horizontal: AppDimensions.paddingXLarge,
          vertical: AppDimensions.paddingLarge,
        );
    }
  }

  double _getIconSize() {
    switch (widget.size) {
      case ButtonSize.small:
        return AppDimensions.iconSizeSmall;
      case ButtonSize.medium:
        return AppDimensions.iconSizeMedium;
      case ButtonSize.large:
        return AppDimensions.iconSizeLarge;
    }
  }

  TextStyle _getTextStyle() {
    final fontSize = switch (widget.size) {
      ButtonSize.small => AppDimensions.fontSizeSmall,
      ButtonSize.medium => AppDimensions.fontSizeLarge,
      ButtonSize.large => AppDimensions.fontSizeXLarge,
    };

    return GoogleFonts.poppins(
      fontSize: fontSize,
      fontWeight: FontWeight.w600,
      color: _getTextColor(),
    );
  }

  Color _getTextColor() {
    if (widget.textColor != null) return widget.textColor!;
    
    switch (widget.variant) {
      case ButtonVariant.filled:
        return AppColors.white;
      case ButtonVariant.outline:
        return widget.borderColor ?? AppColors.primary;
      case ButtonVariant.text:
        return AppColors.primary;
    }
  }

  BoxDecoration _getButtonDecoration(bool isEnabled) {
    final opacity = isEnabled ? 1.0 : 0.5;
    
    switch (widget.variant) {
      case ButtonVariant.filled:
        return BoxDecoration(
          gradient: LinearGradient(
            colors: [
              (widget.backgroundColor ?? AppColors.primary).withOpacity(opacity),
              (widget.backgroundColor ?? AppColors.primaryLight).withOpacity(opacity),
            ],
            begin: Alignment.topLeft,
            end: Alignment.bottomRight,
          ),
          borderRadius: BorderRadius.circular(AppDimensions.radiusMedium),
          boxShadow: isEnabled && !_isPressed ? [
            BoxShadow(
              color: (widget.backgroundColor ?? AppColors.primary).withOpacity(0.3),
              spreadRadius: 0,
              blurRadius: 8,
              offset: const Offset(0, 4),
            ),
          ] : null,
        );
        
      case ButtonVariant.outline:
        return BoxDecoration(
          color: AppColors.white.withOpacity(opacity),
          border: Border.all(
            color: (widget.borderColor ?? AppColors.primary).withOpacity(opacity),
            width: 2,
          ),
          borderRadius: BorderRadius.circular(AppDimensions.radiusMedium),
          boxShadow: isEnabled && !_isPressed ? [
            BoxShadow(
              color: AppColors.grey300.withOpacity(0.3),
              spreadRadius: 0,
              blurRadius: 4,
              offset: const Offset(0, 2),
            ),
          ] : null,
        );
        
      case ButtonVariant.text:
        return BoxDecoration(
          color: _isPressed ? AppColors.grey100 : Colors.transparent,
          borderRadius: BorderRadius.circular(AppDimensions.radiusMedium),
        );
    }
  }
}