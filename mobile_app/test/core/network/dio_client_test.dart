import 'dart:convert';
import 'dart:io';
import 'dart:typed_data';

import 'package:dio/dio.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:mobile_app/core/error/exceptions.dart';
import 'package:mobile_app/core/error/failures.dart';
import 'package:mobile_app/core/error/result.dart';
import 'package:mobile_app/core/network/api_error_parser.dart';
import 'package:mobile_app/core/network/dio_client.dart';

class _FakeAdapter implements HttpClientAdapter {
  _FakeAdapter(this._handler);

  final Future<ResponseBody> Function(RequestOptions options) _handler;

  @override
  Future<ResponseBody> fetch(
    RequestOptions options,
    Stream<Uint8List>? requestStream,
    Future<void>? cancelFuture,
  ) =>
      _handler(options);

  @override
  void close({bool force = false}) {}
}

ResponseBody _json(int status, Object body) => ResponseBody.fromString(
      jsonEncode(body),
      status,
      headers: {
        Headers.contentTypeHeader: [Headers.jsonContentType],
      },
    );

DioClient _clientWith(Future<ResponseBody> Function(RequestOptions) handler) {
  final dio = Dio(BaseOptions(baseUrl: 'http://test/api/v1'))
    ..httpClientAdapter = _FakeAdapter(handler);
  return DioClient(dio: dio);
}

void main() {
  group('standard error envelope (API.md section 3)', () {
    late Map<String, dynamic> fixtures;

    setUpAll(() async {
      fixtures = jsonDecode(
        await File('../docs/project-kit/fixtures/error_responses.json').readAsString(),
      ) as Map<String, dynamic>;
    });

    test('parses every fixture in error_responses.json', () {
      expect(fixtures.keys.toSet(), {'400', '413', '422', '500', '503'});
      for (final entry in fixtures.entries) {
        final body = entry.value as Map<String, dynamic>;
        final ex = parseErrorBody(int.parse(entry.key), body);
        expect(ex.statusCode, int.parse(entry.key));
        expect(ex.errorCode, body['error_code']);
        expect(ex.message, body['message']);
      }
    });

    test('422 keeps field-level details', () {
      final ex = parseErrorBody(422, fixtures['422']);
      expect(ex.details, const [ApiErrorDetail(field: 'age', issue: 'harus 0-120')]);
    });

    test('non-standard body falls back to an Indonesian generic message', () {
      final ex = parseErrorBody(502, '<html>Bad gateway</html>');
      expect(ex.errorCode, 'UNKNOWN_ERROR');
      expect(ex.message, contains('server'));
    });
  });

  group('DioClient error mapping', () {
    test('HTTP 413 becomes ServerException with the API error code', () async {
      final client = _clientWith((_) async => _json(413, {
            'status': 'error',
            'error_code': 'IMAGE_TOO_LARGE',
            'message': 'Ukuran foto melebihi 5 MB.',
          }));
      await expectLater(
        client.getJson('/health'),
        throwsA(
          isA<ServerException>()
              .having((e) => e.statusCode, 'statusCode', 413)
              .having((e) => e.errorCode, 'errorCode', 'IMAGE_TOO_LARGE'),
        ),
      );
    });

    test('connection problems become NetworkException', () async {
      final client = _clientWith((options) async => throw DioException.connectionError(
            requestOptions: options,
            reason: 'offline',
          ));
      await expectLater(client.getJson('/health'), throwsA(isA<NetworkException>()));
    });

    test('timeouts become NetworkException', () async {
      final client = _clientWith((options) async => throw DioException.connectionTimeout(
            requestOptions: options,
            timeout: const Duration(seconds: 10),
          ));
      await expectLater(client.getJson('/health'), throwsA(isA<NetworkException>()));
    });

    test('successful JSON object is returned as a map', () async {
      final client = _clientWith((_) async => _json(200, {'status': 'ok'}));
      expect(await client.getJson('/health'), {'status': 'ok'});
    });

    test('default configuration follows DESIGN.md section 3', () {
      final options = DioClient(baseUrl: 'http://10.0.2.2:8000').dio.options;
      expect(options.baseUrl, 'http://10.0.2.2:8000/api/v1');
      expect(options.connectTimeout, const Duration(seconds: 10));
      expect(options.sendTimeout, const Duration(seconds: 30));
      expect(options.receiveTimeout, const Duration(seconds: 30));
    });
  });

  group('Failure and Result', () {
    test('exceptions map to the matching failures', () {
      expect(failureFromException(const NetworkException()), isA<NetworkFailure>());
      expect(failureFromException(const CacheException()), isA<CacheFailure>());
      final server = failureFromException(
        const ServerException(statusCode: 503, errorCode: 'MODEL_NOT_READY', message: 'm'),
      );
      expect(server, isA<ServerFailure>());
      expect((server as ServerFailure).errorCode, 'MODEL_NOT_READY');
    });

    test('Result.fold dispatches on success and failure', () {
      const ok = Result<int>.success(7);
      const bad = Result<int>.failure(ValidationFailure('foto wajib diisi'));
      expect(ok.fold((f) => -1, (v) => v), 7);
      expect(bad.fold((f) => f.message, (v) => 'x'), 'foto wajib diisi');
      expect(ok.valueOrNull, 7);
      expect(bad.failureOrNull, isA<ValidationFailure>());
    });
  });
}
