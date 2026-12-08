import 'dart:convert';
import 'dart:io';
import 'package:flutter/material.dart';
import 'package:image_picker/image_picker.dart';
import 'package:http/http.dart' as http;

const apiBase = String.fromEnvironment('API_BASE_URL');

void main() => runApp(const PlantDiseaseApp());

class PlantDiseaseApp extends StatelessWidget {
  const PlantDiseaseApp({super.key});
  @override
  Widget build(BuildContext context) => MaterialApp(
    debugShowCheckedModeBanner: false,
    title: 'Plant Disease AI',
    theme: ThemeData(colorSchemeSeed: const Color(0xFF287A43), useMaterial3: true),
    home: const DiagnosisPage(),
  );
}

class DiagnosisPage extends StatefulWidget {
  const DiagnosisPage({super.key});
  @override
  State<DiagnosisPage> createState() => _DiagnosisPageState();
}

class _DiagnosisPageState extends State<DiagnosisPage> {
  final picker = ImagePicker();
  XFile? image;
  bool busy = false;
  String language = 'العربية';
  String? error;
  Map<String, dynamic>? result;
  bool get ar => language == 'العربية';

  Future<void> choose(ImageSource source) async {
    final picked = await picker.pickImage(source: source, imageQuality: 88, maxWidth: 1800);
    if (picked == null) return;
    setState(() { image = picked; result = null; error = null; });
  }

  Future<void> diagnose() async {
    if (image == null) return;
    if (apiBase.isEmpty) {
      setState(() => error = ar
        ? 'خدمة التشخيص غير مربوطة بعد. يلزم نشر واجهة API ثم ضبط API_BASE_URL.'
        : 'Diagnosis API is not configured. Deploy the API and set API_BASE_URL.');
      return;
    }
    setState(() { busy = true; error = null; result = null; });
    try {
      final request = http.MultipartRequest('POST', Uri.parse('$apiBase/api/v1/diagnose'));
      request.files.add(await http.MultipartFile.fromPath('image', image!.path));
      final streamed = await request.send().timeout(const Duration(seconds: 90));
      final response = await http.Response.fromStream(streamed);
      if (response.statusCode != 200) {
        throw Exception('HTTP ${response.statusCode}: ${response.body}');
      }
      setState(() => result = jsonDecode(response.body) as Map<String, dynamic>);
    } catch (e) {
      setState(() => error = ar ? 'تعذر إكمال الفحص. تحقق من الاتصال بالخدمة.' : 'Diagnosis failed. Check the API connection.');
    } finally {
      if (mounted) setState(() => busy = false);
    }
  }

  @override
  Widget build(BuildContext context) {
    final title = ar ? 'الطبيب النباتي الذكي' : 'Plant Disease AI';
    return Directionality(
      textDirection: ar ? TextDirection.rtl : TextDirection.ltr,
      child: Scaffold(
        appBar: AppBar(title: Text(title), actions: [
          Padding(padding: const EdgeInsets.symmetric(horizontal: 12),
            child: DropdownButton<String>(value: language, underline: const SizedBox(),
              items: const [DropdownMenuItem(value: 'العربية', child: Text('العربية')),
                DropdownMenuItem(value: 'English', child: Text('English'))],
              onChanged: (v) => setState(() => language = v ?? 'العربية'))),
        ]),
        body: ListView(padding: const EdgeInsets.all(20), children: [
          Text(ar ? 'افحص النبات بالكاميرا أو اختر صورة من جهازك' : 'Scan a plant with your camera or choose an image',
            style: Theme.of(context).textTheme.titleMedium),
          const SizedBox(height: 16),
          if (image != null) ClipRRect(borderRadius: BorderRadius.circular(16),
            child: Image.file(File(image!.path), height: 250, fit: BoxFit.cover)),
          const SizedBox(height: 16),
          Row(children: [
            Expanded(child: FilledButton.icon(onPressed: busy ? null : () => choose(ImageSource.camera),
              icon: const Icon(Icons.camera_alt), label: Text(ar ? 'التقاط صورة' : 'Take photo'))),
            const SizedBox(width: 10),
            Expanded(child: OutlinedButton.icon(onPressed: busy ? null : () => choose(ImageSource.gallery),
              icon: const Icon(Icons.photo_library), label: Text(ar ? 'المعرض' : 'Gallery'))),
          ]),
          const SizedBox(height: 12),
          FilledButton(onPressed: image == null || busy ? null : diagnose,
            child: busy ? const CircularProgressIndicator() : Text(ar ? 'ابدأ التشخيص' : 'Diagnose')),
          if (error != null) ...[const SizedBox(height: 12), Text(error!, style: const TextStyle(color: Colors.red))],
          if (result != null) ...[
            const SizedBox(height: 20),
            Text(ar ? 'نتيجة الفحص الأولي' : 'Preliminary result', style: Theme.of(context).textTheme.titleLarge),
            const SizedBox(height: 8),
            for (final p in (result!['predictions'] as List? ?? const []))
              Card(child: ListTile(title: Text('${p['label'] ?? ''}'),
                trailing: Text('${(((p['score'] ?? 0) as num) * 100).toStringAsFixed(1)}%'))),
            Text(ar ? 'هذه نتيجة آلية أولية وليست تشخيصًا مؤكدًا. لا تستخدمها وحدها لاتخاذ قرار علاجي أو رش.' :
              'Automated screening only, not a confirmed diagnosis. Do not use it alone to decide treatment or pesticide application.'),
          ],
          const SizedBox(height: 20),
          Text(ar ? 'بدون إعلانات. قد تتوفر مزايا اشتراك اختيارية مستقبلًا.' :
            'Ad-free. Optional subscription features may be introduced in the future.',
            style: Theme.of(context).textTheme.bodySmall),
        ]),
      ),
    );
  }
}
