import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:healthchain_mobile/main.dart';
import 'package:healthchain_mobile/constants/strings.dart';
import 'package:healthchain_mobile/widgets/custom_button.dart';
void main() {
  testWidgets('HealthChain app smoke test', (WidgetTester tester) async {
    // Build our app and trigger a frame.
    await tester.pumpWidget(const HealthChainApp());

    // Verify that splash screen displays app name
    expect(find.text(AppStrings.appName), findsOneWidget);
    expect(find.text(AppStrings.appTagline), findsOneWidget);
  });

  testWidgets('Custom button works', (WidgetTester tester) async {
    bool pressed = false;

    await tester.pumpWidget(MaterialApp(
      home: Scaffold(
        body: CustomButton(
          text: 'Test',
          onPressed: () => pressed = true,
        ),
      ),
    ));

    await tester.tap(find.text('Test'));
    expect(pressed, isTrue);
  });
}