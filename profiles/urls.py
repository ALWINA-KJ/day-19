from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import CandidateProfileViewSet, EmployerJobViewSet, RegisterView, PublicJobViewSet

router = DefaultRouter()
router.register(r'candidates', CandidateProfileViewSet, basename='candidate')
router.register(r'employer/jobs', EmployerJobViewSet, basename='employer-job')
router.register(r'public/jobs', PublicJobViewSet, basename='public-job')

urlpatterns = [
    path('register/', RegisterView.as_view(), name='register'),
    path('', include(router.urls)),
]