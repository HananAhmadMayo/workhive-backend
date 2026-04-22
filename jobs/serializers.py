from rest_framework import serializers
from .models import Job, Category, Application, SavedJob
from accounts.models import User

class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ['id', 'name', 'slug', 'icon', 'job_count']

class EmployerSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'username', 'company_name', 'website', 'location', 'avatar']

class JobListSerializer(serializers.ModelSerializer):
    employer = EmployerSerializer(read_only=True)
    category = CategorySerializer(read_only=True)
    salary_display = serializers.ReadOnlyField()

    class Meta:
        model = Job
        fields = ['id', 'title', 'employer', 'category', 'job_type', 'is_remote',
                  'location', 'salary_display', 'is_featured', 'created_at', 'applications_count']

class JobDetailSerializer(JobListSerializer):
    class Meta(JobListSerializer.Meta):
        fields = JobListSerializer.Meta.fields + [
            'description', 'requirements', 'responsibilities',
            'benefits', 'experience_level', 'deadline', 'views_count'
        ]

class ApplicationSerializer(serializers.ModelSerializer):
    applicant = serializers.HiddenField(default=serializers.CurrentUserDefault())

    class Meta:
        model = Application
        fields = ['id', 'job', 'applicant', 'cover_letter', 'resume', 'status', 'created_at']
        read_only_fields = ['status', 'created_at']
