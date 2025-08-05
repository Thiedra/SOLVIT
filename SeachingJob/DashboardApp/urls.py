from django.urls import path
from .views import recruiter_dashboard, jobseeker_dashboard

urlpatterns = [
    path('recruiter/', recruiter_dashboard, name='recruiter_dashboard'),
    path('jobseeker/', jobseeker_dashboard, name='jobseeker_dashboard'),
]
