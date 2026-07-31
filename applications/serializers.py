from rest_framework import serializers
from .models import JobApplication, ApplicationStatusLog

class ApplyJobSerializer(serializers.ModelSerializer):
    class Meta:
        model = JobApplication
        fields = ['id', 'job', 'resume_snapshot', 'status', 'applied_at']
        read_only_fields = ['id', 'status', 'applied_at']

    def validate_job(self, value):
        if not value.is_active:
            raise serializers.ValidationError("This job posting is inactive or closed.")
        return value

    def validate(self, attrs):
        request = self.context.get('request')
        candidate = request.user
        job = attrs.get('job')

        if JobApplication.objects.filter(candidate=candidate, job=job).exists():
            raise serializers.ValidationError("You have already applied for this job.")

        return attrs


class CandidateApplicationListSerializer(serializers.ModelSerializer):
    job_title = serializers.CharField(source='job.title', read_only=True)

    class Meta:
        model = JobApplication
        fields = ['id', 'job', 'job_title', 'status', 'applied_at', 'resume_snapshot']


class StatusUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = JobApplication
        fields = ['status']


class ApplicationStatusLogSerializer(serializers.ModelSerializer):
    changed_by_username = serializers.CharField(source='changed_by.username', read_only=True)

    class Meta:
        model = ApplicationStatusLog
        fields = ['id', 'from_status', 'to_status', 'changed_by_username', 'timestamp']