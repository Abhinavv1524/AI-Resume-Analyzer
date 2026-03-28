import os
import logging
from datetime import datetime

from django.conf import settings
from django.contrib.auth import authenticate
from django.contrib.auth.models import User
from rest_framework import status, generics
from rest_framework.decorators import api_view, permission_classes, action
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.viewsets import ViewSet, ModelViewSet
from rest_framework_simplejwt.tokens import RefreshToken
from drf_spectacular.utils import extend_schema, OpenApiParameter

from analyzer.models import Resume, AnalysisResult, UserProfile, AnalysisHistory
from analyzer.services import ResumeAnalyzer
from .serializers import (
    UserRegistrationSerializer,
    UserSerializer,
    UserProfileSerializer,
    ResumeUploadSerializer,
    ResumeSerializer,
    AnalysisRequestSerializer,
    AnalysisResultSerializer,
    AnalysisResultDetailSerializer,
    ScoreBreakdownSerializer,
    SuggestionSerializer,
)

logger = logging.getLogger(__name__)


class AuthViewSet(ViewSet):
    permission_classes = [AllowAny]

    @extend_schema(request=UserRegistrationSerializer, responses={201: UserSerializer})
    @action(detail=False, methods=["post"])
    def register(self, request):
        serializer = UserRegistrationSerializer(data=request.data)
        if serializer.is_valid():
            user = serializer.save()
            refresh = RefreshToken.for_user(user)
            return Response(
                {
                    "user": UserSerializer(user).data,
                    "tokens": {
                        "refresh": str(refresh),
                        "access": str(refresh.access_token),
                    },
                },
                status=status.HTTP_201_CREATED,
            )
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    @extend_schema(
        request={"username": str, "password": str},
        responses={200: {"access": str, "refresh": str}},
    )
    @action(detail=False, methods=["post"])
    def login(self, request):
        username = request.data.get("username")
        password = request.data.get("password")

        if not username or not password:
            return Response(
                {"error": "Please provide both username and password"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        user = authenticate(username=username, password=password)
        if user:
            refresh = RefreshToken.for_user(user)
            return Response(
                {
                    "user": UserSerializer(user).data,
                    "tokens": {
                        "refresh": str(refresh),
                        "access": str(refresh.access_token),
                    },
                }
            )

        return Response(
            {"error": "Invalid credentials"}, status=status.HTTP_401_UNAUTHORIZED
        )

    @extend_schema(responses={200: UserSerializer})
    @action(detail=False, methods=["get"], permission_classes=[IsAuthenticated])
    def me(self, request):
        return Response(UserSerializer(request.user).data)


class ProfileViewSet(ViewSet):
    permission_classes = [IsAuthenticated]

    @extend_schema(responses={200: UserProfileSerializer})
    @action(detail=False, methods=["get"])
    def my_profile(self, request):
        try:
            profile = request.user.profile
        except UserProfile.DoesNotExist:
            profile = UserProfile.objects.create(user=request.user)
        serializer = UserProfileSerializer(profile)
        return Response(serializer.data)

    @extend_schema(
        request=UserProfileSerializer, responses={200: UserProfileSerializer}
    )
    @action(detail=False, methods=["patch"])
    def update_profile(self, request):
        try:
            profile = request.user.profile
        except UserProfile.DoesNotExist:
            profile = UserProfile.objects.create(user=request.user)

        serializer = UserProfileSerializer(profile, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class ResumeViewSet(ModelViewSet):
    serializer_class = ResumeSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Resume.objects.filter(user=self.request.user)

    @extend_schema(request=ResumeUploadSerializer, responses={201: ResumeSerializer})
    def create(self, request, *args, **kwargs):
        serializer = ResumeUploadSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        file = serializer.validated_data["file"]
        job_description = serializer.validated_data.get("job_description", "")

        file_type = "pdf" if file.content_type == "application/pdf" else "docx"

        resume = Resume.objects.create(
            user=request.user,
            file=file,
            file_type=file_type,
            original_filename=file.name,
        )

        return Response(ResumeSerializer(resume).data, status=status.HTTP_201_CREATED)

    @extend_schema(
        parameters=[OpenApiParameter(name="resume_id", type=str)],
        responses={200: ResumeSerializer},
    )
    @action(detail=True, methods=["get"])
    def details(self, request, pk=None):
        resume = self.get_object()
        serializer = ResumeSerializer(resume)
        return Response(serializer.data)


class AnalyzeViewSet(ViewSet):
    permission_classes = [IsAuthenticated]

    @extend_schema(
        request=AnalysisRequestSerializer,
        responses={200: AnalysisResultDetailSerializer},
    )
    @action(detail=False, methods=["post"])
    def analyze(self, request):
        serializer = AnalysisRequestSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        resume_id = serializer.validated_data["resume_id"]
        job_description = serializer.validated_data["job_description"]

        try:
            resume = Resume.objects.get(id=resume_id, user=request.user)
        except Resume.DoesNotExist:
            return Response(
                {"error": "Resume not found"}, status=status.HTTP_404_NOT_FOUND
            )

        analysis = AnalysisResult.objects.create(
            resume=resume, job_description=job_description, status="processing"
        )

        try:
            file_path = os.path.join(settings.MEDIA_ROOT, resume.file.name)

            analyzer = ResumeAnalyzer()
            result = analyzer.analyze(file_path, resume.file_type, job_description)

            if result["status"] == "success":
                score_data = result["score"]

                analysis.ats_score = score_data["overall_score"]
                analysis.skill_match_score = score_data["skill_match"]["score"]
                analysis.keyword_match_score = score_data["keyword_match"]["score"]
                analysis.experience_score = score_data["experience"]["score"]

                content_score = score_data.get("content_quality", {})
                analysis.structure_score = content_score.get("score", 70)

                analysis.matched_skills = score_data["skill_match"]["matched"]
                analysis.missing_skills = score_data["skill_match"]["missing"]
                analysis.matched_keywords = score_data["keyword_match"]["matched"]
                analysis.missing_keywords = score_data["keyword_match"]["missing"]
                analysis.suggestions = result["suggestions"]

                analysis.extracted_skills = resume.extracted_skills = result[
                    "resume_analysis"
                ]["all_skills"]
                analysis.extracted_experience = result["resume_analysis"]["experience"]
                analysis.extracted_education = result["resume_analysis"]["education"]

                resume.extracted_text = result["resume_analysis"]["text"]
                resume.is_processed = True
                resume.save()

                analysis.mark_completed()

                profile, _ = UserProfile.objects.get_or_create(user=request.user)
                profile.total_analyses += 1
                profile.save()

                AnalysisHistory.objects.create(
                    user=request.user,
                    resume_filename=resume.original_filename,
                    job_title=job_description[:50],
                    ats_score=score_data["overall_score"],
                )

                return Response(AnalysisResultDetailSerializer(analysis).data)
            else:
                analysis.mark_failed(result.get("error", "Analysis failed"))
                return Response(
                    {"error": result.get("error", "Analysis failed")},
                    status=status.HTTP_500_INTERNAL_SERVER_ERROR,
                )

        except Exception as e:
            logger.error(f"Analysis error: {e}", exc_info=True)
            analysis.mark_failed(str(e))
            return Response(
                {"error": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

    @extend_schema(
        parameters=[OpenApiParameter(name="analysis_id", type=str)],
        responses={200: AnalysisResultDetailSerializer},
    )
    @action(detail=True, methods=["get"])
    def result(self, request, pk=None):
        try:
            analysis = AnalysisResult.objects.get(id=pk, resume__user=request.user)
            return Response(AnalysisResultDetailSerializer(analysis).data)
        except AnalysisResult.DoesNotExist:
            return Response(
                {"error": "Analysis not found"}, status=status.HTTP_404_NOT_FOUND
            )

    @extend_schema(responses={200: AnalysisResultSerializer(many=True)})
    @action(detail=False, methods=["get"])
    def history(self, request):
        analyses = (
            AnalysisResult.objects.filter(resume__user=request.user)
            .select_related("resume")
            .order_by("-created_at")[:50]
        )

        return Response(AnalysisResultSerializer(analyses, many=True).data)

    @extend_schema(
        parameters=[OpenApiParameter(name="analysis_id", type=str)],
        responses={200: {"application/pdf": str}},
    )
    @action(detail=True, methods=["post"])
    def export_report(self, request, pk=None):
        try:
            analysis = AnalysisResult.objects.get(id=pk, resume__user=request.user)

            if analysis.status != "completed":
                return Response(
                    {"error": "Analysis not completed"},
                    status=status.HTTP_400_BAD_REQUEST,
                )

            from analyzer.utils.report_generator import ReportGenerator

            generator = ReportGenerator()
            report_path = generator.generate(analysis)

            analysis.report_path = report_path
            analysis.save()

            return Response(
                {"message": "Report generated", "report_url": analysis.report_path.url}
            )
        except AnalysisResult.DoesNotExist:
            return Response(
                {"error": "Analysis not found"}, status=status.HTTP_404_NOT_FOUND
            )

    @extend_schema(
        parameters=[OpenApiParameter(name="analysis_id", type=str)], responses={200: {}}
    )
    @action(detail=True, methods=["get"])
    def cv_additions(self, request, pk=None):
        try:
            analysis = AnalysisResult.objects.get(id=pk, resume__user=request.user)

            if analysis.status != "completed":
                return Response(
                    {"error": "Analysis not completed"},
                    status=status.HTTP_400_BAD_REQUEST,
                )

            from analyzer.services import ResumeAnalyzer, JobDescriptionParser
            from analyzer.services.suggestion_engine import SuggestionEngine

            analyzer = ResumeAnalyzer()
            job_data = analyzer.job_parser.parse(analysis.job_description)
            job_data["raw_text"] = analysis.job_description

            resume_data = {
                "text": analysis.resume.extracted_text or "",
                "skills": {"all_skills": analysis.extracted_skills or []},
                "all_skills": analysis.extracted_skills or [],
                "experience": analysis.extracted_experience or [],
                "education": analysis.extracted_education or [],
            }

            score_data = {
                "skill_match": {
                    "score": analysis.skill_match_score,
                    "matched": analysis.matched_skills or [],
                    "missing": analysis.missing_skills or [],
                    "skill_gaps": [],
                },
                "keyword_match": {
                    "score": analysis.keyword_match_score,
                    "at_risk_keywords": [],
                },
                "experience": {
                    "score": analysis.experience_score,
                    "resume_years": 0,
                    "job_level": "mid",
                },
                "education": {
                    "score": 70,
                    "certifications": [],
                },
                "content_quality": {
                    "score": analysis.structure_score,
                    "word_count": len(analysis.resume.extracted_text or ""),
                },
                "strengths": [],
                "gaps": [],
            }

            suggestion_engine = SuggestionEngine()
            cv_additions = suggestion_engine.generate_cv_additions(
                resume_data, job_data, score_data
            )

            return Response(cv_additions)
        except AnalysisResult.DoesNotExist:
            return Response(
                {"error": "Analysis not found"}, status=status.HTTP_404_NOT_FOUND
            )


class HealthCheckView(APIView):
    permission_classes = [AllowAny]

    @extend_schema(responses={200: {"status": str, "timestamp": str}})
    def get(self, request):
        return Response(
            {
                "status": "healthy",
                "timestamp": datetime.now().isoformat(),
                "service": "AI Resume Analyzer API",
                "version": "1.0.0",
            }
        )
