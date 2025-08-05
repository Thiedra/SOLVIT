from django.urls import path
from .views import (
    create_job_view, 
    JobDetailView, 
    job_list_view,  
    recruiter_dashboard_view, 
    jobseeker_dashboard,
    apply_to_job,
    update_application_status,
    recruiter_jobs,
    view_applicants,
    recruiter_applications,
    jobseeker_dashboard,
    jobseeker_applications,
    saved_jobs,
    jobseeker_profile,
    jobseeker_profile_edit
)
from . import admin_views

urlpatterns = [
    # Job posting and browsing
    path('post/', create_job_view, name='create_job'),
    path('browse/', job_list_view, name='job_list'),  # This is your job_list URL
    path('<int:pk>/', JobDetailView.as_view(), name='job_detail'),
    
    # Dashboard URLs
    path('recruiter/dashboard/', recruiter_dashboard_view, name='recruiter_dashboard'),
    path('seeker/dashboard/', jobseeker_dashboard, name='jobseeker_dashboard'),
    
    # Application handling
    path('<int:pk>/apply/', apply_to_job, name='apply_to_job'),
    path('applications/<int:application_id>/status/<str:new_status>/', 
         update_application_status, name='update_application_status'),
    
    # Recruiter application management
    path('recruiter/jobs/', recruiter_jobs, name='recruiter_jobs'),
    path('jobs/<int:job_id>/applicants/', view_applicants, name='view_applicants'),
    path('recruiter/applications/', recruiter_applications, name='recruiter_applications'),
]

# Admin URLs (correctly extended using +=)
urlpatterns += [
    path('admin/jobs/', admin_views.admin_job_list, name='admin_job_list'),
    path('admin/jobs/approve/<int:job_id>/', admin_views.approve_job, name='admin_approve_job'),
    path('admin/jobs/toggle/<int:job_id>/', admin_views.toggle_job_status, name='admin_toggle_job_status'),
    path('admin/users/', admin_views.user_list, name='admin_user_list'),
    path('admin/users/toggle/<int:user_id>/', admin_views.toggle_user_status, name='admin_toggle_user_status'),
]

# Jobseeker URLs (correctly extended using +=)
urlpatterns += [
    path('seeker/dashboard/', jobseeker_dashboard, name='jobseeker_dashboard'),
    path('seeker/applications/', jobseeker_applications, name='jobseeker_applications'),
    path('seeker/saved-jobs/', saved_jobs, name='saved_jobs'),
    path('seeker/profile/', jobseeker_profile, name='jobseeker_profile'),
    path('seeker/profile/edit/', jobseeker_profile_edit, name='jobseeker_profile_edit'),
]



