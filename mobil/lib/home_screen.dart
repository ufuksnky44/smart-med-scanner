import 'dart:convert';
import 'dart:io';
import 'package:flutter/material.dart';
import 'package:image_picker/image_picker.dart';
import 'package:google_mlkit_text_recognition/google_mlkit_text_recognition.dart';
import 'package:http/http.dart' as http;
import 'globals.dart'; // Güvenlik biletini (token) aldığımız yer
import 'history_screen.dart'; // Geçmiş ekranını bağlıyoruz
import 'admin_screen.dart';

class HomeScreen extends StatefulWidget {
  const HomeScreen({super.key});

  @override
  State<HomeScreen> createState() => _HomeScreenState();
}

class _HomeScreenState extends State<HomeScreen> {
  File? _image;
  String _recognizedText = "";
  String _aiSummary = "";
  bool _isLoading = false;

  final ImagePicker _picker = ImagePicker();

  // 1. Kamerayı veya Galeriyi Açma
  Future<void> _pickImage() async {
    final XFile? pickedFile = await _picker.pickImage(
      source: ImageSource.gallery,
    );

    if (pickedFile != null) {
      setState(() {
        _image = File(pickedFile.path);
        _recognizedText = "";
        _aiSummary = "";
      });
      _processImageWithOCR();
    }
  }

  // 2. ML Kit (OCR) ile Fotoğraftaki Yazıları Okuma
  Future<void> _processImageWithOCR() async {
    if (_image == null) return;
    setState(() => _isLoading = true);

    try {
      final inputImage = InputImage.fromFile(_image!);
      final textRecognizer = TextRecognizer(
        script: TextRecognitionScript.latin,
      );
      final RecognizedText recognizedText = await textRecognizer.processImage(
        inputImage,
      );

      await textRecognizer.close();

      setState(() {
        _recognizedText = recognizedText.text;
      });

      if (_recognizedText.isNotEmpty) {
        await _sendToAI(_recognizedText);
      } else {
        setState(() {
          _isLoading = false;
          _aiSummary = "Fotoğrafta okunabilir bir metin bulunamadı.";
        });
      }
    } catch (e) {
      setState(() {
        _isLoading = false;
        _aiSummary = "Metin okuma hatası: $e";
      });
    }
  }

  // 3. Okunan Yazıyı Token ile Python Sunucusuna Gönderme
  Future<void> _sendToAI(String ocrText) async {
    // Bileti doğrudan kendi kurduğumuz Globals üzerinden çekiyoruz
    String token = Globals.token;

    if (token.isEmpty) {
      setState(() {
        _isLoading = false;
        _aiSummary = "Oturum süresi dolmuş. Lütfen çıkıp tekrar giriş yapın.";
      });
      return;
    }

    try {
      final response = await http.post(
        Uri.parse("http://10.0.2.2:8000/history/"),
        headers: {
          "Content-Type": "application/json",
          "Authorization": "Bearer $token",
        },
        body: jsonEncode({"scanned_medicine_name": ocrText, "ai_summary": ""}),
      );

      if (response.statusCode == 200) {
        final data = jsonDecode(response.body);
        setState(() {
          _aiSummary = data['ai_summary'];
        });
      } else {
        setState(() {
          _aiSummary = "Sunucu Hatası: ${response.statusCode}";
        });
      }
    } catch (e) {
      setState(() {
        _aiSummary = "Yapay zekaya ulaşılamadı: $e";
      });
    } finally {
      setState(() => _isLoading = false);
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: const Text('İlaç Tarayıcı'),
        backgroundColor: Colors.blue,
        // YENİ: Geçmiş ekranına giden ikon butonu
        actions: [
          IconButton(
            icon: const Icon(Icons.admin_panel_settings),
            tooltip: 'Yönetici Paneli',
            onPressed: () {
              Navigator.push(
                context,
                MaterialPageRoute(builder: (context) => const AdminScreen()),
              );
            },
          ),
          IconButton(
            icon: const Icon(Icons.history),
            tooltip: 'Geçmiş Taramalar',
            onPressed: () {
              Navigator.push(
                context,
                MaterialPageRoute(builder: (context) => const HistoryScreen()),
              );
            },
          ),
        ],
      ),
      body: SingleChildScrollView(
        padding: const EdgeInsets.all(16.0),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.stretch,
          children: [
            if (_image != null)
              Image.file(_image!, height: 250, fit: BoxFit.contain)
            else
              Container(
                height: 250,
                decoration: BoxDecoration(
                  color: Colors.grey.shade200,
                  borderRadius: BorderRadius.circular(12),
                ),
                child: const Center(
                  child: Icon(Icons.image, size: 80, color: Colors.grey),
                ),
              ),
            const SizedBox(height: 20),
            ElevatedButton.icon(
              onPressed: _isLoading ? null : _pickImage,
              icon: const Icon(Icons.document_scanner),
              label: const Text("İlacı Tara", style: TextStyle(fontSize: 18)),
              style: ElevatedButton.styleFrom(
                padding: const EdgeInsets.all(16),
              ),
            ),
            const SizedBox(height: 24),
            if (_isLoading)
              const Center(child: CircularProgressIndicator())
            else ...[
              const Text(
                "Okunan Metin (OCR):",
                style: TextStyle(fontWeight: FontWeight.bold),
              ),
              const SizedBox(height: 8),
              Container(
                padding: const EdgeInsets.all(12),
                decoration: BoxDecoration(
                  color: Colors.blue.shade50,
                  borderRadius: BorderRadius.circular(8),
                ),
                child: Text(
                  _recognizedText.isEmpty
                      ? "Tarama bekleniyor..."
                      : _recognizedText,
                ),
              ),
              const SizedBox(height: 20),
              const Text(
                "Yapay Zeka Analizi:",
                style: TextStyle(
                  fontWeight: FontWeight.bold,
                  color: Colors.green,
                ),
              ),
              const SizedBox(height: 8),
              Container(
                padding: const EdgeInsets.all(12),
                decoration: BoxDecoration(
                  color: Colors.green.shade50,
                  borderRadius: BorderRadius.circular(8),
                ),
                child: Text(
                  _aiSummary.isEmpty ? "Yapay zeka bekleniyor..." : _aiSummary,
                  style: const TextStyle(fontSize: 16),
                ),
              ),
            ],
          ],
        ),
      ),
    );
  }
}
