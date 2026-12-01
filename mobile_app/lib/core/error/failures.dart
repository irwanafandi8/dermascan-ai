import 'package:equatable/equatable.dart';

import 'exceptions.dart';

/// Domain-level error returned by repositories inside a `Result`.
sealed class Failure extends Equatable {
  const Failure(this.message);

  /// Indonesian, user-presentable message.
  final String message;

  @override
  List<Object?> get props => [message];
}

class NetworkFailure extends Failure {
  const NetworkFailure([
    super.message = 'Tidak dapat terhubung ke server. Periksa koneksi internet Anda.',
  ]);
}

class ServerFailure extends Failure {
  const ServerFailure({
    required this.statusCode,
    required this.errorCode,
    required String message,
    this.details = const [],
  }) : super(message);

  final int? statusCode;
  final String errorCode;
  final List<ApiErrorDetail> details;

  @override
  List<Object?> get props => [message, statusCode, errorCode, details];
}

class CacheFailure extends Failure {
  const CacheFailure([super.message = 'Terjadi kesalahan pada penyimpanan lokal.']);
}

class ValidationFailure extends Failure {
  const ValidationFailure(super.message);
}

/// Maps a data-layer exception to the matching [Failure].
Failure failureFromException(Object error) {
  return switch (error) {
    NetworkException(:final message) => NetworkFailure(message),
    ServerException(:final statusCode, :final errorCode, :final message, :final details) =>
      ServerFailure(
        statusCode: statusCode,
        errorCode: errorCode,
        message: message,
        details: details,
      ),
    CacheException(:final message) => CacheFailure(message),
    _ => const CacheFailure(),
  };
}
