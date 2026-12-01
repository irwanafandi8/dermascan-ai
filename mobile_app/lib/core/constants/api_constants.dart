/// API configuration (DESIGN.md section 3).
///
/// Override at build/run time:
/// `flutter run --dart-define=API_BASE_URL=http://<IP_LAPTOP>:8000`
class ApiConstants {
  const ApiConstants._();

  /// Android emulator reaches the host machine through 10.0.2.2.
  static const String baseUrl = String.fromEnvironment(
    'API_BASE_URL',
    defaultValue: 'http://10.0.2.2:8000',
  );

  static const String apiPrefix = '/api/v1';

  static const String healthPath = '/health';
  static const String diseasesPath = '/diseases';
  static const String analyzePath = '/screenings/analyze';

  static const Duration connectTimeout = Duration(seconds: 10);
  static const Duration sendTimeout = Duration(seconds: 30);
  static const Duration receiveTimeout = Duration(seconds: 30);
}
