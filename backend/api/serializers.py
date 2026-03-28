from rest_framework import serializers
from django.contrib.auth.models import User
from django.contrib.auth.password_validation import validate_password
from analyzer.models import Resume, AnalysisResult, UserProfile


class UserRegistrationSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, validators=[validate_password])
    password_confirm = serializers.CharField(write_only=True)
    first_name = serializers.CharField(required=True)
    last_name = serializers.CharField(required=True)
    email = serializers.EmailField(required=True)

    class Meta:
        model = User
        fields = [
            "username",
            "email",
            "password",
            "password_confirm",
            "first_name",
            "last_name",
        ]

    def validate(self, attrs):
        if attrs["password"] != attrs["password_confirm"]:
            raise serializers.ValidationError({"password": "Passwords don't match."})

        if User.objects.filter(email=attrs["email"]).exists():
            raise serializers.ValidationError({"email": "Email already registered."})

        return attrs

    def create(self, validated_data):
        validated_data.pop("password_confirm")
        user = User.objects.create_user(
            username=validated_data["username"],
            email=validated_data["email"],
            password=validated_data["password"],
            first_name=validated_data["first_name"],
            last_name=validated_data["last_name"],
        )
        UserProfile.objects.create(user=user)
        return user


class UserProfileSerializer(serializers.ModelSerializer):
    username = serializers.CharField(source="user.username", read_only=True)
    email = serializers.EmailField(source="user.email", read_only=True)
    first_name = serializers.CharField(source="user.first_name", read_only=True)
    last_name = serializers.CharField(source="user.last_name", read_only=True)

    class Meta:
        model = UserProfile
        fields = [
            "username",
            "email",
            "first_name",
            "last_name",
            "company",
            "job_title",
            "phone",
            "total_analyses",
            "subscription_type",
            "created_at",
        ]


class UserSerializer(serializers.ModelSerializer):
    profile = UserProfileSerializer(read_only=True)

    class Meta:
        model = User
        fields = [
            "id",
            "username",
            "email",
            "first_name",
            "last_name",
            "profile",
            "date_joined",
        ]


class ResumeUploadSerializer(serializers.Serializer):
    file = serializers.FileField()
    job_description = serializers.CharField(required=False, allow_blank=True)

    def validate_file(self, value):
        allowed_types = [
            "application/pdf",
            "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        ]
        if value.content_type not in [
            "application/pdf",
            "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        ]:
            raise serializers.ValidationError("Only PDF and DOCX files are supported.")

        if value.size > 10 * 1024 * 1024:
            raise serializers.ValidationError("File size must be less than 10MB.")

        return value


class ResumeSerializer(serializers.ModelSerializer):
    class Meta:
        model = Resume
        fields = [
            "id",
            "file",
            "file_type",
            "original_filename",
            "file_size",
            "is_processed",
            "created_at",
            "updated_at",
        ]
        read_only_fields = [
            "id",
            "original_filename",
            "file_size",
            "is_processed",
            "created_at",
            "updated_at",
        ]


class AnalysisRequestSerializer(serializers.Serializer):
    resume_id = serializers.UUIDField()
    job_description = serializers.CharField()

    def validate_job_description(self, value):
        if len(value.strip()) < 50:
            raise serializers.ValidationError(
                "Job description must be at least 50 characters."
            )
        return value


class AnalysisResultSerializer(serializers.ModelSerializer):
    resume_filename = serializers.CharField(
        source="resume.original_filename", read_only=True
    )

    class Meta:
        model = AnalysisResult
        fields = [
            "id",
            "resume",
            "resume_filename",
            "job_description",
            "ats_score",
            "skill_match_score",
            "keyword_match_score",
            "experience_score",
            "structure_score",
            "matched_skills",
            "missing_skills",
            "matched_keywords",
            "missing_keywords",
            "suggestions",
            "extracted_skills",
            "extracted_experience",
            "extracted_education",
            "status",
            "created_at",
            "completed_at",
        ]
        read_only_fields = ["id", "ats_score", "status", "created_at", "completed_at"]


class AnalysisResultDetailSerializer(serializers.ModelSerializer):
    resume = ResumeSerializer(read_only=True)

    class Meta:
        model = AnalysisResult
        fields = "__all__"


class ScoreBreakdownSerializer(serializers.Serializer):
    overall_score = serializers.FloatField()
    grade = serializers.CharField()
    recommendation = serializers.CharField()
    skill_match = serializers.DictField()
    keyword_match = serializers.DictField()
    experience = serializers.DictField()
    structure = serializers.DictField()
    breakdown = serializers.DictField()


class SuggestionSerializer(serializers.Serializer):
    type = serializers.CharField()
    title = serializers.CharField()
    description = serializers.CharField()
    priority = serializers.IntegerField()
    category = serializers.CharField()


class AnalysisHistorySerializer(serializers.Serializer):
    id = serializers.UUIDField()
    resume_filename = serializers.CharField()
    job_title = serializers.CharField()
    ats_score = serializers.FloatField()
    analyzed_at = serializers.DateTimeField()
