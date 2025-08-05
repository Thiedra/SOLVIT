# admin.py
from django.contrib import admin
from .models import Job, JobApplication

@admin.register(Job)
class JobAdmin(admin.ModelAdmin):
    list_display = ('title', 'company_name', 'location', 'job_type', 'posted_by', 'is_active', 'is_approved', 'created_at')
    list_filter = ('job_type', 'is_active', 'is_approved', 'created_at')
    search_fields = ('title', 'company_name', 'location', 'posted_by__email')
    ordering = ('-created_at',)

@admin.register(JobApplication)
class JobApplicationAdmin(admin.ModelAdmin):
    list_display = ('job', 'applicant', 'status', 'applied_at')
    list_filter = ('status', 'applied_at')
    search_fields = ('job__title', 'applicant__email')
    ordering = ('-applied_at',)
