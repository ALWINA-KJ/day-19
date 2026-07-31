from rest_framework import generics, permissions
from .models import JobApplication, ApplicationStatusLog
from .permissions import IsEmployerUser
from .serializers import (
    ApplyJobSerializer,
    CandidateApplicationListSerializer,
    StatusUpdateSerializer,
    ApplicationStatusLogSerializer,
)

# 1. Apply for a job
class ApplyJobView(generics.CreateAPIView):
    queryset = JobApplication.objects.all()
    serializer_class = ApplyJobSerializer
    permission_classes = [permissions.IsAuthenticated]

    def perform_create(self, serializer):
        serializer.save(candidate=self.request.user)


# 2. Candidate Application History / List
class CandidateApplicationHistoryView(generics.ListAPIView):
    serializer_class = CandidateApplicationListSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return JobApplication.objects.filter(candidate=self.request.user)


# Alias in case CandidateApplicationListView is also imported somewhere
CandidateApplicationListView = CandidateApplicationHistoryView


# 3. Application Detail View
class ApplicationDetailView(generics.RetrieveAPIView):
    queryset = JobApplication.objects.all()
    serializer_class = CandidateApplicationListSerializer
    permission_classes = [permissions.IsAuthenticated]


# 4. Update Application Status (Employer)
class EmployerUpdateApplicationStatusView(generics.UpdateAPIView):
    """
    Endpoint for employers to update the status of a job application.
    """
    serializer_class = StatusUpdateSerializer
    permission_classes = [permissions.IsAuthenticated, IsEmployerUser]

    def get_queryset(self):
        user = self.request.user

        # Admin/Staff can manage all applications
        if user.is_superuser or user.is_staff:
            return JobApplication.objects.all()

        # Employers can only manage applications for jobs they posted
        # Adjust 'posted_by' if your Job model uses 'employer' or 'created_by'
        return JobApplication.objects.filter(job__posted_by=user)

    def perform_update(self, serializer):
        old_status = self.get_object().status
        updated_instance = serializer.save()
        new_status = updated_instance.status

        # Create an audit log entry when the status changes
        if old_status != new_status:
            ApplicationStatusLog.objects.create(
                application=updated_instance,
                from_status=old_status,
                to_status=new_status,
                changed_by=self.request.user,
            )


# Alias in case UpdateApplicationStatusView is used elsewhere
UpdateApplicationStatusView = EmployerUpdateApplicationStatusView


# 5. Application Audit Logs
class ApplicationAuditLogView(generics.ListAPIView):
    serializer_class = ApplicationStatusLogSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        application_id = self.kwargs.get('pk')
        return ApplicationStatusLog.objects.filter(application_id=application_id)