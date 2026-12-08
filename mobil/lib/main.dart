import 'package:flutter/material.dart';
import 'login_screen.dart';

void main() {
  runApp(const MyApp());
}

class MyApp extends StatelessWidget {
  const MyApp({super.key});

  @override
  Widget build(BuildContext context) {
    return MaterialApp(
      title: 'İlaç Tarayıcı',
      theme: ThemeData(primarySwatch: Colors.blue),
      home: LoginScreen(), // Uygulama artık Login ekranından başlayacak
      debugShowCheckedModeBanner: false,
    );
  }
}
