from rest_framework import viewsets, status, generics, filters
from rest_framework.response import Response
from rest_framework.decorators import action
from rest_framework.permissions import AllowAny
from django_filters.rest_framework import DjangoFilterBackend
from drf_spectacular.utils import extend_schema

from .models import CandidateProfile, Job, JobStatus
from .serializers import CandidateProfileSerializer, JobSerializer, RegisterSerializer
from .permissions import IsEmployerAndOwner
from .services import JobService
from .filters import JobFilter
from .pagination import JobStandardPagination


class RegisterView(generics.CreateAPIView):
    """View for registering a new user."""
    permission_classes = [AllowAny]
    serializer_class = RegisterSerializer


class CandidateProfileViewSet(viewsets.ReadOnlyModelViewSet):
    """ViewSet for listing and retrieving candidate profiles."""
    queryset = CandidateProfile.objects.select_related('user').all()
    serializer_class = CandidateProfileSerializer


class EmployerJobViewSet(viewsets.ModelViewSet):
    """ViewSet for employers to create, update, and manage their job postings."""
    serializer_class = JobSerializer
    permission_classes = [IsEmployerAndOwner]

    def get_queryset(self):
        return Job.objects.filter(employer=self.request.user).order_by('-created_at')

    def perform_create(self, serializer):
        serializer.save(employer=self.request.user)

    @extend_schema(description="Activate a job posting")
    @action(detail=True, methods=['patch'], url_path='activate')
    def activate(self, request, pk=None):
        job = self.get_object()
        updated_job = JobService.toggle_status(job, JobStatus.ACTIVE)
        return Response(JobSerializer(updated_job).data, status=status.HTTP_200_OK)

    @extend_schema(description="Deactivate a job posting")
    @action(detail=True, methods=['patch'], url_path='deactivate')
    def deactivate(self, request, pk=None):
        job = self.get_object()
        updated_job = JobService.toggle_status(job, JobStatus.INACTIVE)
        return Response(JobSerializer(updated_job).data, status=status.HTTP_200_OK)


class PublicJobViewSet(viewsets.ReadOnlyModelViewSet):
    """Public API for candidates to search, filter, order, and paginate active jobs."""
    permission_classes = [AllowAny]
    serializer_class = JobSerializer
    pagination_class = JobStandardPagination
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_class = JobFilter
    
    # Keyword search fields
    search_fields = ['title', 'description', 'skills_required', 'location']
    
    # Sorting fields
    ordering_fields = ['created_at', 'salary_min', 'salary_max', 'experience_required']
    ordering = ['-created_at']

    def get_queryset(self):
        return Job.objects.filter(status=JobStatus.ACTIVE).select_related('employer')