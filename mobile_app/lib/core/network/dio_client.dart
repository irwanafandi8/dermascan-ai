import 'package:dio/dio.dart';

import '../constants/api_constants.dart';
import '../error/exceptions.dart';
import 'api_error_parser.dart';

/// Rejects failed requests with a DioException whose `error` already is an [AppException],
/// so callers only deal with [NetworkException] / [ServerException].
class ApiErrorInterceptor extends Interceptor {
  @override
  void onError(DioException err, ErrorInterceptorHandler handler) {
    handler.reject(
      DioException(
        requestOptions: err.requestOptions,
        response: err.response,
        type: err.type,
        error: mapDioException(err),
        stackTrace: err.stackTrace,
      ),
    );
  }
}

/// Dio wrapper configured per DESIGN.md section 3 (timeouts 10s / 30s / 30s, prefix /api/v1).
///
/// Deliberately has no logging interceptor: request bodies contain medical photos (G-03).
class DioClient {
  DioClient({String? baseUrl, Dio? dio})
      : dio = dio ?? Dio(_options(baseUrl ?? ApiConstants.baseUrl)) {
    this.dio.interceptors.add(ApiErrorInterceptor());
  }

  final Dio dio;

  static BaseOptions _options(String baseUrl) => BaseOptions(
        baseUrl: '$baseUrl${ApiConstants.apiPrefix}',
        connectTimeout: ApiConstants.connectTimeout,
        sendTimeout: ApiConstants.sendTimeout,
        receiveTimeout: ApiConstants.receiveTimeout,
        responseType: ResponseType.json,
        headers: const {'Accept': 'application/json'},
      );

  Future<Map<String, dynamic>> getJson(String path) => _guard(() => dio.get<Object?>(path));

  /// POSTs multipart form data (screening analysis).
  Future<Map<String, dynamic>> postMultipart(
    String path,
    FormData formData, {
    CancelToken? cancelToken,
  }) {
    return _guard(() => dio.post<Object?>(path, data: formData, cancelToken: cancelToken));
  }

  Future<Map<String, dynamic>> _guard(Future<Response<Object?>> Function() call) async {
    try {
      final response = await call();
      final data = response.data;
      if (data is Map<String, dynamic>) return data;
      throw ServerException(
        statusCode: response.statusCode,
        errorCode: 'UNKNOWN_ERROR',
        message: 'Respons server tidak sesuai format yang diharapkan.',
      );
    } on DioException catch (e) {
      final error = e.error;
      throw error is AppException ? error : mapDioException(e);
    }
  }
}
