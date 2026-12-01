import 'package:dio/dio.dart';

import '../error/exceptions.dart';

/// Converts a [DioException] into the matching [AppException] (DESIGN.md section 3):
/// timeouts / no connection -> [NetworkException]; HTTP error -> [ServerException]
/// parsed from the standard API.md error envelope.
AppException mapDioException(DioException e) {
  switch (e.type) {
    case DioExceptionType.connectionTimeout:
    case DioExceptionType.sendTimeout:
    case DioExceptionType.receiveTimeout:
    case DioExceptionType.transformTimeout:
    case DioExceptionType.connectionError:
      return const NetworkException();
    case DioExceptionType.badResponse:
      return parseErrorBody(e.response?.statusCode, e.response?.data);
    case DioExceptionType.badCertificate:
    case DioExceptionType.cancel:
    case DioExceptionType.unknown:
      return e.error is AppException ? e.error! as AppException : const NetworkException();
  }
}

/// Parses `{status:"error", error_code, message, details?}`. Falls back to a generic
/// Indonesian message when the body is not the standard envelope (e.g. proxy HTML).
ServerException parseErrorBody(int? statusCode, Object? body) {
  if (body is Map && body['status'] == 'error') {
    final rawDetails = body['details'];
    final details = <ApiErrorDetail>[
      if (rawDetails is List)
        for (final item in rawDetails)
          if (item is Map)
            ApiErrorDetail(
              field: '${item['field'] ?? ''}',
              issue: '${item['issue'] ?? ''}',
            ),
    ];
    return ServerException(
      statusCode: statusCode,
      errorCode: '${body['error_code'] ?? 'UNKNOWN_ERROR'}',
      message: '${body['message'] ?? _fallbackMessage}',
      details: details,
    );
  }
  return ServerException(
    statusCode: statusCode,
    errorCode: 'UNKNOWN_ERROR',
    message: _fallbackMessage,
  );
}

const String _fallbackMessage = 'Terjadi kesalahan pada server. Silakan coba lagi.';
