from django.db import models
from django.conf import settings
from django.core.exceptions import ValidationError

class JobApplication(models.Model):
    class ApplicationStatus(models.TextChoices):
        APPLIED = 'APPLIED', 'Applied'
        SHORTLISTED = 'SHORTLISTED', 'Shortlisted'
        INTERVIEW_SCHEDULED = 'INTERVIEW_SCHEDULED', 'Interview Scheduled'
        REJECTED = 'REJECTED', 'Rejected'
        SELECTED = 'SELECTED', 'Selected'

    # State machine transition rules
    ALLOWED_TRANSITIONS = {
        ApplicationStatus.APPLIED: [ApplicationStatus.SHORTLISTED, ApplicationStatus.REJECTED],
        ApplicationStatus.SHORTLISTED: [ApplicationStatus.INTERVIEW_SCHEDULED, ApplicationStatus.REJECTED],
        ApplicationStatus.INTERVIEW_SCHEDULED: [ApplicationStatus.SELECTED, ApplicationStatus.REJECTED],
        ApplicationStatus.REJECTED: [],  # Locked state
        ApplicationStatus.SELECTED: [],  # Final state
    }

    candidate = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='applications'
    )
    job = models.ForeignKey(
        'jobs.Job', 
        on_delete=models.CASCADE, 
        related_name='applications'
    )
    resume_snapshot = models.FileField(upload_to='resumes/snapshots/', blank=True, null=True)
    status = models.CharField(
        max_length=25, 
        choices=ApplicationStatus.choices, 
        default=ApplicationStatus.APPLIED
    )
    applied_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ('candidate', 'job')
        ordering = ['-applied_at']

    def transition_to(self, new_status, updated_by):
        """Workflow engine state transition & audit logging."""
        if new_status not in self.ALLOWED_TRANSITIONS.get(self.status, []):
            raise ValidationError(
                f"Invalid status transition from '{self.status}' to '{new_status}'."
            )
        
        old_status = self.status
        self.status = new_status
        self.save()

        # Record audit log entry
        ApplicationStatusLog.objects.create(
            application=self,
            from_status=old_status,
            to_status=new_status,
            changed_by=updated_by
        )

    def __str__(self):
        return f"{self.candidate.username} -> {self.job.title} [{self.status}]"


class ApplicationStatusLog(models.Model):
    application = models.ForeignKey(
        JobApplication, 
        on_delete=models.CASCADE, 
        related_name='audit_logs'
    )
    from_status = models.CharField(max_length=25)
    to_status = models.CharField(max_length=25)
    changed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, 
        on_delete=models.SET_NULL, 
        null=True
    )
    timestamp = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-timestamp']