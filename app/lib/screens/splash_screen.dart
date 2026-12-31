import 'dart:async';

import 'package:flutter/material.dart';

import '../widgets/hub_ui.dart';

class SplashScreen extends StatefulWidget {
  const SplashScreen({super.key});
  @override
  State<SplashScreen> createState() => _SplashScreenState();
}

class _SplashScreenState extends State<SplashScreen> {
  late final Timer _timer;
  @override
  void initState() {
    super.initState();
    // WebView menentukan rute sesuai sesi setelah opening.
    _timer = Timer(const Duration(milliseconds: 1200), () {
      if (mounted) Navigator.of(context).pushReplacementNamed('/shell');
    });
  }

  @override
  void dispose() {
    _timer.cancel();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    final reduceMotion = MediaQuery.disableAnimationsOf(context);
    return Scaffold(
      backgroundColor: const Color(0xfff5fbfa),
      body: SafeArea(
        child: Center(
          child: FittedBox(
            fit: BoxFit.scaleDown,
            child: TweenAnimationBuilder<double>(
              tween: Tween(begin: reduceMotion ? 1.0 : 0.0, end: 1.0),
              duration: Duration(milliseconds: reduceMotion ? 0 : 1050),
              child: const HubLogo(size: 152),
              builder: (context, progress, logo) {
                final reveal = Curves.easeOut.transform(
                  (progress * 2).clamp(0.0, 1.0),
                );
                return Column(
                  mainAxisSize: MainAxisSize.min,
                  children: [
                    Opacity(
                      opacity: reveal,
                      child: Transform.scale(
                        scale: .94 + .06 * reveal,
                        child: logo,
                      ),
                    ),
                    const SizedBox(height: 10),
                    SizedBox(
                      height: 30,
                      child: Row(
                        mainAxisSize: MainAxisSize.min,
                        children: [
                          for (var i = 0; i < _heights.length; i++)
                            _bar(i, progress * 1050),
                        ],
                      ),
                    ),
                  ],
                );
              },
            ),
          ),
        ),
      ),
    );
  }

  // Samakan durasi dan irama dengan .voice-line pada landing.
  static const _heights = <double>[
    4,
    8,
    15,
    9,
    22,
    30,
    16,
    10,
    20,
    13,
    7,
    4,
    3,
  ];

  Widget _bar(int index, double elapsed) {
    final t = ((elapsed - 180 - 36 * index) / 420).clamp(0.0, 1.0);
    return Padding(
      padding: const EdgeInsets.symmetric(horizontal: 2),
      child: Opacity(
        opacity: (t / .65).clamp(0.0, 1.0),
        child: Container(
          width: 4,
          height: _heights[index] * Curves.easeOutBack.transform(t),
          decoration: const BoxDecoration(
            color: Color(0xff008983),
            borderRadius: BorderRadius.all(Radius.circular(4)),
          ),
        ),
      ),
    );
  }
}
