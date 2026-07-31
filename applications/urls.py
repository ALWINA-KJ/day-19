from django.urls import path
from .views import (
    ApplyJobView, 
    CandidateApplicationHistoryView, 
    ApplicationDetailView,
    EmployerUpdateApplicationStatusView,
    ApplicationAuditLogView
)

urlpatterns = [
    # Candidate Endpoints
    path('apply/', ApplyJobView.as_view(), name='apply-job'),
    path('my-applications/', CandidateApplicationHistoryView.as_view(), name='my-applications'),
    path('<int:pk>/', ApplicationDetailView.as_view(), name='application-detail'),
    
    # Employer ATS Endpoints
    path('<int:pk>/update-status/', EmployerUpdateApplicationStatusView.as_view(), name='update-application-status'),
    path('<int:pk>/audit-logs/', ApplicationAuditLogView.as_view(), name='application-audit-logs'),
]