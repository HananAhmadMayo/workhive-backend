from rest_framework import viewsets, filters, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, IsAuthenticatedOrReadOnly
from django_filters.rest_framework import DjangoFilterBackend
from .models import Job, Category, Application, SavedJob
from .serializers import *

class JobViewSet(viewsets.ModelViewSet):
    queryset = Job.objects.filter(is_active=True).select_related('employer', 'category')
    permission_classes = [IsAuthenticatedOrReadOnly]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['job_type', 'is_remote', 'category', 'experience_level']
    search_fields = ['title', 'description', 'employer__company_name']
    ordering_fields = ['created_at', 'salary_min', 'views_count']

    def get_serializer_class(self):
        if self.action == 'retrieve':
            return JobDetailSerializer
        return JobListSerializer

    def perform_create(self, serializer):
        serializer.save(employer=self.request.user)

    def retrieve(self, request, *args, **kwargs):
        instance = self.get_object()
        instance.views_count += 1
        instance.save(update_fields=['views_count'])
        return super().retrieve(request, *args, **kwargs)

    @action(detail=True, methods=['post'], permission_classes=[IsAuthenticated])
    def apply(self, request, pk=None):
        job = self.get_object()
        if Application.objects.filter(job=job, applicant=request.user).exists():
            return Response({'error': 'Already applied'}, status=status.HTTP_400_BAD_REQUEST)
        serializer = ApplicationSerializer(data=request.data, context={'request': request})
        if serializer.is_valid():
            serializer.save(job=job)
            job.applications_count += 1
            job.save(update_fields=['applications_count'])
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    @action(detail=True, methods=['post', 'delete'], permission_classes=[IsAuthenticated])
    def save_job(self, request, pk=None):
        job = self.get_object()
        if request.method == 'POST':
            SavedJob.objects.get_or_create(user=request.user, job=job)
            return Response({'saved': True})
        SavedJob.objects.filter(user=request.user, job=job).delete()
        return Response({'saved': False})

    @action(detail=False, methods=['get'], permission_classes=[IsAuthenticated])
    def my_jobs(self, request):
        jobs = Job.objects.filter(employer=request.user)
        serializer = JobListSerializer(jobs, many=True)
        return Response(serializer.data)

    @action(detail=False, methods=['get'], permission_classes=[IsAuthenticated])
    def saved(self, request):
        saved = SavedJob.objects.filter(user=request.user).select_related('job')
        jobs = [s.job for s in saved]
        serializer = JobListSerializer(jobs, many=True)
        return Response(serializer.data)
