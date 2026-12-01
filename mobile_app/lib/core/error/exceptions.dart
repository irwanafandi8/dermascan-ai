import 'package:equatable/equatable.dart';

/// One field-level validation message from the standard API error envelope.
class ApiErrorDetail extends Equatable {
  const ApiErrorDetail({required this.field, required this.issue});

  final String field;
  final String issue;

  @override
  List<Object?> get props => [field, issue];
}

/// Base type for everything thrown by data sources (DESIGN.md section 2).
/// Repositories map these to `Failure`s.
sealed class AppException implements Exception {
  const AppException(this.message);

  final String message;

  @override
  String toString() => '$runtimeType: $message';
}

/// Timeout, no connectivity, or any transport-level failure.
class NetworkException extends AppException {
  const NetworkException([
    super.message = 'Tidak dapat terhubung ke server. Periksa koneksi internet Anda.',
  ]);
}

/// The server answered with an error (standard envelope from API.md section 3).
class ServerException extends AppException {
  const ServerException({
    required this.statusCode,
    required this.errorCode,
    required String message,
    this.details = const [],
  }) : super(message);

  final int? statusCode;
  final String errorCode;
  final List<ApiErrorDetail> details;

  @override
  String toString() => 'ServerException($statusCode, $errorCode): $message';
}

/// Local persistence failure (SQLite or file storage).
class CacheException extends AppException {
  const CacheException([super.message = 'Terjadi kesalahan pada penyimpanan lokal.']);
}
