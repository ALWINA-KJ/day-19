from django.contrib.auth.models import User
from django.db import transaction
from .models import CandidateProfile
from .models import Job, JobStatus  # Update imports


class AuthService:
    """Service handling authentication and user onboarding logic."""

    @staticmethod
    @transaction.atomic
    def register_candidate(username, email, password, role="Developer", skills=""):
        if User.objects.filter(username=username).exists():
            raise ValueError("Username already taken.")
        
        user = User.objects.create_user(username=username, email=email, password=password)
        profile = CandidateProfile.objects.create(
            user=user,
            role=role,
            skills=skills,
            status='ACTIVE'
        )
        return user, profile


class CandidateService:
    """Service handling candidate data queries and optimizations."""

    @staticmethod
    def get_all_candidates_optimized():
        # Prevent N+1 queries across the application
        return CandidateProfile.objects.select_related('user').all()

    @staticmethod
    def update_candidate_status(profile_id, new_status):
        profile = CandidateProfile.objects.get(id=profile_id)
        profile.status = new_status
        profile.save(update_fields=['status'])
        return profile



class JobService:
    @staticmethod
    def toggle_status(job: Job, new_status: str) -> Job:
        if new_status not in JobStatus.values:
            raise ValueError(f"Invalid status choice: {new_status}")
        job.status = new_status
        job.save(update_fields=['status', 'updated_at'])
        return job