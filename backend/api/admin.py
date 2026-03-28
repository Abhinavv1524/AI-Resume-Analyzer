from django.contrib import admin
from analyzer.models import (
    Resume,
    AnalysisResult,
    UserProfile,
    SkillCategory,
    AnalysisHistory,
)


@admin.register(Resume)
class ResumeAdmin(admin.ModelAdmin):
    list_display = [
        "original_filename",
        "user",
        "file_type",
        "is_processed",
        "created_at",
    ]
    list_filter = ["file_type", "is_processed", "created_at"]
    search_fields = ["original_filename", "user__username"]
    readonly_fields = ["id", "created_at", "updated_at"]


@admin.register(AnalysisResult)
class AnalysisResultAdmin(admin.ModelAdmin):
    list_display = ["resume", "ats_score", "status", "created_at", "completed_at"]
    list_filter = ["status", "created_at"]
    search_fields = ["resume__original_filename", "resume__user__username"]
    readonly_fields = ["id", "created_at", "completed_at"]


@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = [
        "user",
        "company",
        "job_title",
        "total_analyses",
        "subscription_type",
    ]
    list_filter = ["subscription_type"]
    search_fields = ["user__username", "company"]


@admin.register(SkillCategory)
class SkillCategoryAdmin(admin.ModelAdmin):
    list_display = ["name", "created_at"]
    search_fields = ["name"]


@admin.register(AnalysisHistory)
class AnalysisHistoryAdmin(admin.ModelAdmin):
    list_display = ["user", "resume_filename", "ats_score", "analyzed_at"]
    list_filter = ["analyzed_at"]
    search_fields = ["user__username", "resume_filename"]
