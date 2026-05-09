from django.contrib import admin
from .models import Job, JobApplication


@admin.register(Job)
class JobAdmin(admin.ModelAdmin):
    list_display = ['title', 'company', 'location', 'job_type', 'recruiter', 'total_applications', 'is_active', 'created_at']
    list_filter = ['job_type', 'experience', 'is_active']
    search_fields = ['title', 'company', 'location']
    list_editable = ['is_active']
    ordering = ['-created_at']

    def total_applications(self, obj):
        return obj.applications.count()
    total_applications.short_description = 'Applications'


@admin.register(JobApplication)
class JobApplicationAdmin(admin.ModelAdmin):
    list_display = ['user', 'job', 'status', 'applied_at']
    list_filter = ['status']
    list_editable = ['status']
    search_fields = ['user__username', 'job__title']
    ordering = ['-applied_at']
