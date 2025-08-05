from django.conf import settings
from django.db import models
from UserApp.models import CustomUser

JOB_TYPE_CHOICES = [
    ('full-time', 'Full Time'),
    ('part-time', 'Part Time'),
    ('contract', 'Contract'),
    ('internship', 'Internship'),
]

class Job(models.Model):
    title = models.CharField(max_length=255)
    company_name = models.CharField(max_length=255)
    location = models.CharField(max_length=255)
    job_type = models.CharField(max_length=50, choices=JOB_TYPE_CHOICES)
    description = models.TextField()
    requirements = models.TextField()
    salary = models.CharField(max_length=100, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    posted_by = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='jobs')
    is_active = models.BooleanField(default=True)
    is_approved = models.BooleanField(default=False)
    def __str__(self):
        return f"{self.title} at {self.company_name}"


#jobApplication model

class JobApplication(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('shortlisted', 'Shortlisted'),
        ('rejected', 'Rejected'),
        ('hired', 'Hired'),
    ]

    job = models.ForeignKey('Job', on_delete=models.CASCADE)
    applicant = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    cover_letter = models.TextField()
    cv = models.FileField(upload_to='applications/cvs/')
    cover_letter_file = models.FileField(upload_to='applications/cover_letters/', blank=True, null=True)

    applied_at = models.DateTimeField(auto_now_add=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')  # ✅ Add status

    class Meta:
        unique_together = ('job', 'applicant')

    def __str__(self):
        return f"{self.applicant.email} → {self.job.title} ({self.status})"

# In models.py
class SavedJob(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    job = models.ForeignKey('Job', on_delete=models.CASCADE)
    saved_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('user', 'job')


class JobSeekerProfile(models.Model):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL, 
        on_delete=models.CASCADE,
        related_name='jobseeker_profile'
    )
    phone = models.CharField(max_length=20, blank=True)
    location = models.CharField(max_length=100, blank=True)
    portfolio_url = models.URLField(blank=True)
    professional_summary = models.TextField(blank=True)
    resume = models.FileField(upload_to='resumes/', blank=True)
    
    # Skills (comma-separated)
    skills = models.TextField(blank=True, help_text="Comma-separated list of skills")
    
    def get_skills_list(self):
        return [skill.strip() for skill in self.skills.split(',') if skill.strip()]

    def __str__(self):
        return f"{self.user.get_full_name()}'s Profile"
