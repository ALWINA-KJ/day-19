from django.db import models
from django.contrib.auth.models import User

# Existing Candidate Profile Model
class CandidateProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='candidate_profile')
    role = models.CharField(max_length=100, blank=True, default='')
    skills = models.TextField(blank=True, default='')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username} - {self.role}"


# Day 16: Job Model Enums & Entity
class JobType(models.TextChoices):
    FULL_TIME = 'FULL_TIME', 'Full Time'
    PART_TIME = 'PART_TIME', 'Part Time'
    CONTRACT = 'CONTRACT', 'Contract'
    REMOTE = 'REMOTE', 'Remote'


class JobStatus(models.TextChoices):
    ACTIVE = 'ACTIVE', 'Active'
    INACTIVE = 'INACTIVE', 'Inactive'
    DRAFT = 'DRAFT', 'Draft'


class Job(models.Model):
    employer = models.ForeignKey(
        User, 
        on_delete=models.CASCADE, 
        related_name='posted_jobs'
    )
    title = models.CharField(max_length=255)
    description = models.TextField()
    skills_required = models.CharField(max_length=255, help_text="Comma-separated skills")
    experience_required = models.PositiveIntegerField(default=0)
    salary_min = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
    salary_max = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
    location = models.CharField(max_length=100, default='Remote')
    job_type = models.CharField(max_length=20, choices=JobType.choices, default=JobType.FULL_TIME)
    status = models.CharField(max_length=20, choices=JobStatus.choices, default=JobStatus.ACTIVE)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.title} ({self.status})"