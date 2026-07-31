from rest_framework import serializers
from django.contrib.auth.models import User
from .models import CandidateProfile, Job


class RegisterSerializer(serializers.ModelSerializer):
    role = serializers.CharField(write_only=True, required=False, allow_blank=True, default='')
    skills = serializers.CharField(write_only=True, required=False, allow_blank=True, default='')

    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'password', 'role', 'skills']
        extra_kwargs = {'password': {'write_only': True}}

    def create(self, validated_data):
        role = validated_data.pop('role', '')
        skills = validated_data.pop('skills', '')
        user = User.objects.create_user(
            username=validated_data['username'],
            email=validated_data.get('email', ''),
            password=validated_data['password']
        )
        CandidateProfile.objects.create(user=user, role=role, skills=skills)
        return user


class CandidateProfileSerializer(serializers.ModelSerializer):
    username = serializers.ReadOnlyField(source='user.username')
    email = serializers.ReadOnlyField(source='user.email')

    class Meta:
        model = CandidateProfile
        fields = ['id', 'username', 'email', 'role', 'skills', 'created_at']


class JobSerializer(serializers.ModelSerializer):
    employer_username = serializers.ReadOnlyField(source='employer.username')

    class Meta:
        model = Job
        fields = [
            'id', 'employer', 'employer_username', 'title', 'description',
            'skills_required', 'experience_required', 'salary_min',
            'salary_max', 'location', 'job_type', 'status',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'employer', 'created_at', 'updated_at']