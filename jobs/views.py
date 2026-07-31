from rest_framework import generics, permissions
from .models import Job
from .serializers import JobSerializer

class JobListCreateView(generics.ListCreateAPIView):
    """
    GET  /api/v1/jobs/      -> List all active jobs
    POST /api/v1/jobs/      -> Create a new job listing
    """
    serializer_class = JobSerializer

    def get_queryset(self):
        # Return active job listings for public/candidates
        return Job.objects.filter(is_active=True).order_by('-created_at')

    def get_permissions(self):
        # Allow anyone to view jobs, but require authentication to post a job
        if self.request.method == 'GET':
            return [permissions.AllowAny()]
        return [permissions.IsAuthenticated()]


class JobDetailView(generics.RetrieveUpdateDestroyAPIView):
    """
    GET    /api/v1/jobs/<id>/  -> View job details
    PUT    /api/v1/jobs/<id>/  -> Update job
    DELETE /api/v1/jobs/<id>/  -> Delete job
    """
    queryset = Job.objects.all()
    serializer_class = JobSerializer

    def get_permissions(self):
        if self.request.method == 'GET':
            return [permissions.AllowAny()]
        return [permissions.IsAuthenticated()]