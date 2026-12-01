import 'dart:io';

import 'package:dio/dio.dart';
import 'package:path/path.dart' as p;

import '../../../../core/constants/api_constants.dart';
import '../../../../core/error/exceptions.dart';
import '../../../../core/network/dio_client.dart';
import '../../domain/entities/clinical_symptoms_input.dart';
import '../models/analyze_response_model.dart';

abstract class ScreeningRemoteDataSource {
  Future<AnalyzeResponseModel> analyzeScreening({
    required String imagePath,
    required ClinicalSymptomsInput symptoms,
  });
}

class ScreeningRemoteDataSourceImpl implements ScreeningRemoteDataSource {
  const ScreeningRemoteDataSourceImpl(this.dioClient);

  final DioClient dioClient;

  @override
  Future<AnalyzeResponseModel> analyzeScreening({
    required String imagePath,
    required ClinicalSymptomsInput symptoms,
  }) async {
    final file = File(imagePath);
    if (!await file.exists()) {
      throw CacheException('File foto tidak ditemukan: $imagePath');
    }

    final fields = <String, dynamic>{
      'image': await MultipartFile.fromFile(
        imagePath,
        filename: p.basename(imagePath),
      ),
      'age': symptoms.age,
      'gender': symptoms.gender,
      'body_location': symptoms.bodyLocation,
      SymptomKeys.isItching: symptoms.isItching ? 1 : 0,
      SymptomKeys.isPainful: symptoms.isPainful ? 1 : 0,
      SymptomKeys.isGrowing: symptoms.isGrowing ? 1 : 0,
      SymptomKeys.isBleeding: symptoms.isBleeding ? 1 : 0,
      SymptomKeys.isChanged: symptoms.isChanged ? 1 : 0,
      SymptomKeys.isElevated: symptoms.isElevated ? 1 : 0,
      if (symptoms.durationDays != null) 'duration_days': symptoms.durationDays,
    };

    final json = await dioClient.postMultipart(
      ApiConstants.analyzePath,
      FormData.fromMap(fields),
    );
    return AnalyzeResponseModel.fromJson(json);
  }
}
