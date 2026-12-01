import 'dart:io';

import 'package:bloc_test/bloc_test.dart';
import 'package:flutter/material.dart';
import 'package:flutter_bloc/flutter_bloc.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:mobile_app/core/error/failures.dart';
import 'package:mobile_app/core/error/result.dart';
import 'package:mobile_app/core/theme/app_theme.dart';
import 'package:mobile_app/features/profile/domain/entities/user_profile.dart';
import 'package:mobile_app/features/profile/presentation/cubit/profile_cubit.dart';
import 'package:mobile_app/features/profile/presentation/cubit/profile_state.dart';
import 'package:mobile_app/features/screening/domain/entities/clinical_symptoms_input.dart';
import 'package:mobile_app/features/screening/domain/entities/screening_result.dart';
import 'package:mobile_app/features/screening/domain/repositories/screening_repository.dart';
import 'package:mobile_app/features/screening/domain/usecases/screening_usecases.dart';
import 'package:mobile_app/features/screening/presentation/bloc/screening_bloc.dart';
import 'package:mobile_app/features/screening/presentation/bloc/screening_event.dart';
import 'package:mobile_app/features/screening/presentation/bloc/screening_state.dart';
import 'package:mobile_app/features/screening/presentation/pages/screening_loading_page.dart';
import 'package:mobile_app/features/screening/presentation/pages/screening_result_page.dart';
import 'package:mobile_app/features/screening/presentation/pages/symptom_form_page.dart';
import 'package:mocktail/mocktail.dart';

class _MockScreeningBloc extends MockBloc<ScreeningEvent, ScreeningState>
    implements ScreeningBloc {}

class _MockProfileCubit extends MockCubit<ProfileState> implements ProfileCubit {}

class _MockScreeningRepository extends Mock implements ScreeningRepository {}

ScreeningResult _buildSampleResult() {
  return ScreeningResult(
    screeningId: 7,
    userId: 1,
    lesionGroupId: 'grp-demo-1',
    savedImagePath: '/nonexistent/scr_demo.jpg',
    inferenceTimeMs: 412,
    fusionWeights: const FusionWeights(cnn: 0.50, lgbm: 0.50),
    primaryPrediction: const PrimaryPrediction(
      diseaseCode: 'BCC',
      diseaseName: 'Basal Cell Carcinoma',
      severityLevel: 'TINGGI',
      cnnConfidence: 82.40,
      lgbmConfidence: 71.20,
      finalConfidence: 76.80,
      description: 'Jenis kanker kulit yang paling umum pada area terpapar sinar matahari.',
      initialRecommendation: 'Segera konsultasikan ke dokter spesialis kulit (Sp.DVE).',
    ),
    topPredictions: const [
      TopPrediction(
        rankOrder: 1,
        diseaseCode: 'BCC',
        diseaseName: 'Basal Cell Carcinoma',
        severityLevel: 'TINGGI',
        cnnProb: 82.40,
        lgbmProb: 71.20,
        fusionProb: 76.80,
      ),
      TopPrediction(
        rankOrder: 2,
        diseaseCode: 'SCC',
        diseaseName: 'Squamous Cell Carcinoma',
        severityLevel: 'TINGGI',
        cnnProb: 11.10,
        lgbmProb: 18.50,
        fusionProb: 14.80,
      ),
      TopPrediction(
        rankOrder: 3,
        diseaseCode: 'ACK',
        diseaseName: 'Actinic Keratosis',
        severityLevel: 'SEDANG',
        cnnProb: 4.20,
        lgbmProb: 6.80,
        fusionProb: 5.50,
      ),
    ],
    symptoms: const ClinicalSymptomsInput(
      age: 45,
      gender: 'L',
      bodyLocation: 'FACE',
      isItching: true,
      isPainful: false,
      isGrowing: true,
      isBleeding: false,
      isChanged: true,
      isElevated: true,
      durationDays: 30,
    ),
    medicalDisclaimer:
        'Hasil ini merupakan skrining awal berbasis kecerdasan buatan dan bukan merupakan diagnosis medis resmi dokter.',
    createdAt: DateTime(2026, 12, 1, 10, 30),
  );
}

void main() {
  setUpAll(() {
    registerFallbackValue(const RetryScreeningEvent());
    registerFallbackValue(const ScreeningResultNotesUpdatedEvent(null));
  });

  group('F-12 ScreeningResultPage & Error Recovery widget tests', () {
    testWidgets(
      'displays SeverityBadge, final confidence, CNN vs LGBM bars, Top-3, and non-dismissible disclaimer',
      (tester) async {
        final mockBloc = _MockScreeningBloc();
        final result = _buildSampleResult();
        const draft = ScreeningDraft(
          userId: 1,
          age: 45,
          gender: 'L',
          imagePath: '/nonexistent/scr_demo.jpg',
          bodyLocation: 'FACE',
        );
        final state = ScreeningSuccessState(result: result, draft: draft);

        when(() => mockBloc.state).thenReturn(state);
        whenListen(mockBloc, Stream<ScreeningState>.value(state), initialState: state);

        await tester.pumpWidget(
          MaterialApp(
            theme: AppTheme.light(),
            home: BlocProvider<ScreeningBloc>.value(
              value: mockBloc,
              child: const ScreeningResultPage(),
            ),
          ),
        );
        await tester.pumpAndSettle();

        // SeverityBadge (text + icon)
        expect(find.text('Risiko Tinggi'), findsWidgets);
        // Primary prediction & final confidence
        expect(find.text('Basal Cell Carcinoma (BCC)'), findsWidgets);
        expect(find.byKey(const Key('final_confidence_text')), findsOneWidget);
        expect(find.textContaining('76.80%'), findsWidgets);

        // CNN vs LightGBM bars
        expect(find.byKey(const Key('cnn_confidence_bar')), findsOneWidget);
        expect(find.byKey(const Key('lgbm_confidence_bar')), findsOneWidget);

        // Top-3 predictions
        expect(find.byKey(const Key('top_predictions_card')), findsOneWidget);
        expect(find.textContaining('Squamous Cell Carcinoma (SCC)'), findsOneWidget);
        expect(find.textContaining('Actinic Keratosis (ACK)'), findsOneWidget);

        // Non-dismissible Medical Disclaimer Banner MUST always be visible
        expect(find.byKey(const Key('medical_disclaimer_banner')), findsOneWidget);
        expect(find.textContaining('bukan merupakan diagnosis medis resmi dokter'), findsOneWidget);

        // Save personal notes dispatches ScreeningResultNotesUpdatedEvent
        final notesField = find.byKey(const Key('user_notes_field'));
        await tester.ensureVisible(notesField);
        await tester.enterText(notesField, 'Perlu cek minggu depan');
        final saveBtn = find.byKey(const Key('save_notes_button'));
        await tester.ensureVisible(saveBtn);
        await tester.tap(saveBtn);
        await tester.pump();

        verify(
          () => mockBloc.add(const ScreeningResultNotesUpdatedEvent('Perlu cek minggu depan')),
        ).called(1);
      },
    );

    testWidgets(
      'ScreeningLoadingPage shows error recovery dialog and dispatches RetryScreeningEvent keeping draft',
      (tester) async {
        final mockBloc = _MockScreeningBloc();
        const preservedDraft = ScreeningDraft(
          userId: 1,
          age: 45,
          gender: 'L',
          imagePath: '/tmp/preserved.jpg',
          lesionGroupId: 'grp-preserved',
          bodyLocation: 'ARM',
        );
        const loadingState = ScreeningLoadingState(preservedDraft);
        const failureState = ScreeningFailureState(
          draft: preservedDraft,
          failure: NetworkFailure('Koneksi ke server terputus.'),
        );

        when(() => mockBloc.state).thenReturn(loadingState);
        whenListen(
          mockBloc,
          Stream<ScreeningState>.fromIterable([failureState]),
          initialState: loadingState,
        );

        await tester.pumpWidget(
          MaterialApp(
            theme: AppTheme.light(),
            home: BlocProvider<ScreeningBloc>.value(
              value: mockBloc,
              child: const ScreeningLoadingPage(),
            ),
          ),
        );
        await tester.pumpAndSettle();

        // Error dialog is shown with friendly message & Coba Lagi button
        expect(find.byKey(const Key('screening_error_dialog')), findsOneWidget);
        expect(find.text('Koneksi ke server terputus.'), findsWidgets);

        await tester.tap(find.byKey(const Key('retry_screening_button')));
        await tester.pumpAndSettle();

        verify(() => mockBloc.add(const RetryScreeningEvent())).called(1);
      },
    );

    testWidgets(
      'SymptomFormPage renders 14 Indonesian body location chips, 6 toggles, and auto-filled profile info',
      (tester) async {
        final mockBloc = _MockScreeningBloc();
        final mockProfileCubit = _MockProfileCubit();
        final mockRepo = _MockScreeningRepository();

        when(() => mockRepo.getLesionGroups(any())).thenAnswer(
          (_) async => const Result.success([]),
        );

        final profileLoaded = ProfileLoaded(
          profiles: [
            UserProfile(
              userId: 1,
              fullName: 'Nurmala Rahmawati',
              gender: 'P',
              birthDate: DateTime(2002, 1, 1),
            ),
          ],
          activeProfile: UserProfile(
            userId: 1,
            fullName: 'Nurmala Rahmawati',
            gender: 'P',
            birthDate: DateTime(2002, 1, 1),
          ),
        );
        when(() => mockProfileCubit.state).thenReturn(profileLoaded);
        whenListen(mockProfileCubit, Stream<ProfileState>.value(profileLoaded), initialState: profileLoaded);

        const draftState = ScreeningDraftState(
          ScreeningDraft(imagePath: '/tmp/sample.jpg'),
        );
        when(() => mockBloc.state).thenReturn(draftState);
        whenListen(mockBloc, Stream<ScreeningState>.value(draftState), initialState: draftState);

        await tester.pumpWidget(
          MultiBlocProvider(
            providers: [
              BlocProvider<ProfileCubit>.value(value: mockProfileCubit),
              BlocProvider<ScreeningBloc>.value(value: mockBloc),
            ],
            child: MaterialApp(
              theme: AppTheme.light(),
              home: SymptomFormPage(
                getLesionGroups: GetLesionGroupsUseCase(mockRepo),
              ),
            ),
          ),
        );
        await tester.pumpAndSettle();

        // Auto-filled profile banner
        expect(find.textContaining('Nurmala Rahmawati'), findsOneWidget);
        expect(find.textContaining('Perempuan'), findsOneWidget);

        // Verify Indonesian body location chips exist
        for (final label in BodyLocationInfo.labels.values) {
          expect(find.text(label), findsOneWidget);
        }

        // Verify 6 symptom toggle widgets exist
        for (final key in SymptomKeys.all) {
          expect(find.byKey(Key('symptom_toggle_$key')), findsOneWidget);
        }
      },
    );
  });

  group('Presentation ethics & Clean Architecture audit (G-04, G-06)', () {
    test('all presentation/ files have 0 dio/sqflite imports and 0 prohibited certainty phrases', () async {
      final featuresDir = Directory('lib/features');
      final files = featuresDir
          .listSync(recursive: true)
          .whereType<File>()
          .where((f) => f.path.endsWith('.dart'));

      for (final file in files) {
        final path = file.path.replaceAll(r'\', '/');
        if (!path.contains('/presentation/')) continue;
        final content = await file.readAsString();
        final lower = content.toLowerCase();

        expect(content.contains('package:dio'), isFalse, reason: path);
        expect(content.contains('package:sqflite'), isFalse, reason: path);
        expect(lower.contains('terdiagnosis'), isFalse, reason: path);
        expect(lower.contains('positif kanker'), isFalse, reason: path);
      }
    });
  });
}
