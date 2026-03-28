import os
import uuid
from datetime import datetime

from django.conf import settings
from django.db import models
from django.contrib.auth.models import User


class Resume(models.Model):
    FILE_TYPE_CHOICES = [
        ("pdf", "PDF"),
        ("docx", "DOCX"),
        ("doc", "DOC"),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="resumes")
    file = models.FileField(upload_to="resumes/%Y/%m/%d/")
    file_type = models.CharField(
        max_length=10, choices=FILE_TYPE_CHOICES, default="pdf"
    )
    original_filename = models.CharField(max_length=255)
    file_size = models.IntegerField(help_text="File size in bytes")
    extracted_text = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    is_processed = models.BooleanField(default=False)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "Resume"
        verbose_name_plural = "Resumes"

    def __str__(self):
        return f"{self.original_filename} - {self.user.username}"

    def save(self, *args, **kwargs):
        if self.file and not self.original_filename:
            self.original_filename = self.file.name
        if self.file and self.file.size:
            self.file_size = self.file.size
        super().save(*args, **kwargs)


class AnalysisResult(models.Model):
    STATUS_CHOICES = [
        ("pending", "Pending"),
        ("processing", "Processing"),
        ("completed", "Completed"),
        ("failed", "Failed"),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    resume = models.ForeignKey(
        Resume, on_delete=models.CASCADE, related_name="analyses"
    )
    job_description = models.TextField()

    ats_score = models.FloatField(default=0.0, help_text="Overall ATS Score (0-100)")
    skill_match_score = models.FloatField(default=0.0)
    keyword_match_score = models.FloatField(default=0.0)
    experience_score = models.FloatField(default=0.0)
    structure_score = models.FloatField(default=0.0)

    matched_skills = models.JSONField(default=list)
    missing_skills = models.JSONField(default=list)
    matched_keywords = models.JSONField(default=list)
    missing_keywords = models.JSONField(default=list)
    suggestions = models.JSONField(default=list)

    extracted_skills = models.JSONField(default=list)
    extracted_experience = models.JSONField(default=list)
    extracted_education = models.JSONField(default=list)

    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="pending")
    error_message = models.TextField(blank=True, null=True)

    report_path = models.FileField(upload_to="reports/%Y/%m/%d/", blank=True, null=True)

    created_at = models.DateTimeField(auto_now_add=True)
    completed_at = models.DateTimeField(blank=True, null=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "Analysis Result"
        verbose_name_plural = "Analysis Results"

    def __str__(self):
        return f"Analysis {self.id} - {self.resume.original_filename}"

    def mark_completed(self):
        self.status = "completed"
        self.completed_at = datetime.now()
        self.save()

    def mark_failed(self, error_message):
        self.status = "failed"
        self.error_message = error_message
        self.save()


class UserProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="profile")
    company = models.CharField(max_length=255, blank=True, null=True)
    job_title = models.CharField(max_length=255, blank=True, null=True)
    phone = models.CharField(max_length=20, blank=True, null=True)
    total_analyses = models.IntegerField(default=0)
    subscription_type = models.CharField(
        max_length=20,
        choices=[
            ("free", "Free"),
            ("pro", "Pro"),
            ("enterprise", "Enterprise"),
        ],
        default="free",
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Profile - {self.user.username}"


class SkillCategory(models.Model):
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True)
    skills = models.JSONField(default=list)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Skill Category"
        verbose_name_plural = "Skill Categories"
        ordering = ["name"]

    def __str__(self):
        return self.name


class AnalysisHistory(models.Model):
    user = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name="analysis_history"
    )
    resume_filename = models.CharField(max_length=255)
    job_title = models.CharField(max_length=255, blank=True)
    ats_score = models.FloatField()
    analyzed_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-analyzed_at"]
        verbose_name = "Analysis History"
        verbose_name_plural = "Analysis Histories"

    def __str__(self):
        return f"{self.user.username} - {self.resume_filename} - {self.ats_score}"
