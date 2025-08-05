from django.db.models import Count, Q
from django.core.mail import send_mail
from django.contrib.auth.decorators import login_required, user_passes_test
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.core.paginator import Paginator
from django.utils import timezone
from datetime import timedelta
from django.contrib.admin.views.decorators import staff_member_required
from django.views.generic import DetailView
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.auth import login, authenticate, logout
from .forms import JobPostForm, JobApplicationForm, JobSeekerProfileForm
from .models import Job, JobApplication, JobSeekerProfile, SavedJob



# ====================== UTILITY FUNCTIONS ======================
def is_jobseeker(user):
    return user.is_authenticated and user.role == 'jobseeker'

def is_recruiter(user):
    return user.is_authenticated and user.role == 'recruiter'

# ====================== JOB POSTING VIEWS ======================
@login_required
@user_passes_test(is_recruiter)
def create_job_view(request):
    if request.method == 'POST':
        form = JobPostForm(request.POST)
        if form.is_valid():
            job = form.save(commit=False)
            job.posted_by = request.user
            job.save()
            messages.success(request, "Job posted successfully!")
            return redirect('recruiter_dashboard')
    else:
        form = JobPostForm()
    return render(request, 'jobs/create_job.html', {'form': form})

def job_list_view(request):
    query = request.GET.get('q', '')
    location = request.GET.get('location', '')
    job_type = request.GET.get('job_type', '')

    jobs = Job.objects.filter(is_active=True, is_approved=True)

    if query:
        jobs = jobs.filter(
            Q(title__icontains=query) | 
            Q(description__icontains=query) |
            Q(company__icontains=query)
        )
    if location:
        jobs = jobs.filter(location__icontains=location)
    if job_type:
        jobs = jobs.filter(job_type__iexact=job_type)

    paginator = Paginator(jobs, 10)
    page = request.GET.get('page')
    jobs_paginated = paginator.get_page(page)

    context = {
        'jobs': jobs_paginated,
        'query': query,
        'location': location,
        'job_type': job_type,
    }
    return render(request, 'jobs/job_list.html', context)

class JobDetailView(DetailView):
    model = Job
    template_name = 'jobs/job_detail.html'
    context_object_name = 'job'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        if self.request.user.is_authenticated and self.request.user.role == 'jobseeker':
            context['has_applied'] = JobApplication.objects.filter(
                job=self.object,
                applicant=self.request.user
            ).exists()
        return context

# ====================== APPLICATION VIEWS ======================
@login_required
@user_passes_test(is_jobseeker)
def apply_to_job(request, pk):
    job = get_object_or_404(Job, pk=pk)
    
    if JobApplication.objects.filter(job=job, applicant=request.user).exists():
        messages.info(request, "You have already applied for this job.")
        return redirect('job_detail', pk=pk)

    if request.method == 'POST':
        form = JobApplicationForm(request.POST, request.FILES)
        if form.is_valid():
            application = form.save(commit=False)
            application.job = job
            application.applicant = request.user
            application.save()
            
            # Send notification emails
            send_mail(
                'Application Submitted',
                f'You have successfully applied for {job.title}',
                None,
                [request.user.email],
                fail_silently=True,
            )
            send_mail(
                f'New Application for {job.title}',
                f'{request.user.get_full_name()} has applied to your job posting.',
                None,
                [job.posted_by.email],
                fail_silently=True,
            )
            
            messages.success(request, "Application submitted successfully!")
            return redirect('job_detail', pk=pk)
    else:
        form = JobApplicationForm()

    return render(request, 'jobs/apply.html', {'form': form, 'job': job})

# ====================== RECRUITER VIEWS ======================
@login_required
@user_passes_test(is_recruiter)
def recruiter_jobs(request):
    jobs = Job.objects.filter(posted_by=request.user).order_by('-created_at')
    return render(request, 'jobs/recruiter_jobs.html', {'jobs': jobs})

@login_required
@user_passes_test(is_recruiter)
def view_applicants(request, job_id):
    job = get_object_or_404(Job, id=job_id, posted_by=request.user)
    applications = JobApplication.objects.filter(job=job).select_related('applicant')
    return render(request, 'jobs/view_applicants.html', {
        'job': job,
        'applications': applications
    })

@login_required
@user_passes_test(is_recruiter)
def recruiter_applications(request):
    applications = JobApplication.objects.filter(
        job__posted_by=request.user
    ).select_related('applicant', 'job').order_by('-applied_at')
    
    status_filter = request.GET.get('status')
    if status_filter:
        applications = applications.filter(status=status_filter)
    
    return render(request, 'jobs/recruiter_applications.html', {
        'applications': applications,
        'status_choices': JobApplication.STATUS_CHOICES,
    })

@login_required
@user_passes_test('recruiter')
def update_application_status(request, application_id, new_status):
    application = get_object_or_404(
        JobApplication, 
        id=application_id,
        job__posted_by=request.user
    )
    
    if new_status in dict(JobApplication.STATUS_CHOICES):
        application.status = new_status
        application.save()
        messages.success(request, f"Application status updated to {new_status}")
    
    return redirect('view_applicants', job_id=application.job.id)

# DASHBOARD VIEWS 
@login_required
@user_passes_test(is_recruiter)
def recruiter_dashboard_view(request):
    jobs = Job.objects.filter(posted_by=request.user)
    applications = JobApplication.objects.filter(job__in=jobs)
    
    context = {
        'total_jobs': jobs.count(),
        'total_applications': applications.count(),
        'job_application_counts': applications.values('job__title')
                              .annotate(app_count=Count('id')),
        'status_counts': applications.values('status')
                         .annotate(count=Count('id'))
    }
    return render(request, 'dashboard/recruiter_dashboard.html', context)

@login_required
@user_passes_test(is_jobseeker)
def jobseeker_dashboard(request):
    applications = JobApplication.objects.filter(applicant=request.user)
    
    context = {
        'total_applied': applications.count(),
        'status_counts': applications.values('status')
                         .annotate(count=Count('id')),
        'recent_application': applications.order_by('-applied_at').first(),
        'weekly_applications': applications.filter(
            applied_at__gte=timezone.now()-timedelta(days=7)).count()
    }
    return render(request, 'dashboard/jobseeker_dashboard.html', context)
# APPLICATION VIEWS
@login_required
@user_passes_test(is_jobseeker)
def jobseeker_applications(request):
    applications = JobApplication.objects.filter(
        applicant=request.user
    ).select_related('job').order_by('-applied_at')
    
    status_filter = request.GET.get('status')
    if status_filter:
        applications = applications.filter(status=status_filter)
    
    return render(request, 'jobs/applicationj.html', {
        'applications': applications,
        'status_choices': JobApplication.STATUS_CHOICES,
    })
#PROFILE VIEWS
@login_required
@user_passes_test(is_jobseeker)
def jobseeker_profile(request):
    profile, created = JobSeekerProfile.objects.get_or_create(user=request.user)
    return render(request, 'users/profile.html', {'profile': profile})

@login_required
@user_passes_test(is_jobseeker)
def jobseeker_profile_edit(request):
    profile = get_object_or_404(JobSeekerProfile, user=request.user)
    
    if request.method == 'POST':
        form = JobSeekerProfileForm(request.POST, request.FILES, instance=profile)
        if form.is_valid():
            form.save()
            messages.success(request, "Profile updated successfully!")
            return redirect('jobseeker_profile')
    else:
        form = JobSeekerProfileForm(instance=profile)
    
    return render(request, 'users/profile_edit.html', {'form': form})

# ADMIN VIEWS 

@staff_member_required
def admin_job_list(request):
    jobs = Job.objects.all().order_by('-created_at')
    return render(request, 'admin/job_list.html', {'jobs': jobs})

@staff_member_required
def approve_job(request, job_id):
    job = get_object_or_404(Job, pk=job_id)
    job.is_approved = True
    job.save()
    messages.success(request, "Job approved successfully!")
    return redirect('admin_job_list')

@staff_member_required
def toggle_job_status(request, job_id):
    job = get_object_or_404(Job, id=job_id)
    job.is_active = not job.is_active
    job.save()
    messages.success(request, f"Job {'activated' if job.is_active else 'deactivated'}")
    return redirect('admin_job_list')

# SAVED JOBS 
@login_required
@user_passes_test(is_jobseeker)
def saved_jobs(request):
    saved_jobs = SavedJob.objects.filter(user=request.user).select_related('job')
    return render(request, 'jobs/saved_jobs.html', {'saved_jobs': saved_jobs})

@login_required
@user_passes_test(is_jobseeker)
def toggle_save_job(request, job_id):
    job = get_object_or_404(Job, id=job_id)
    saved_job, created = SavedJob.objects.get_or_create(
        user=request.user,
        job=job
    )
    
    if not created:
        saved_job.delete()
        messages.success(request, "Job removed from saved jobs")
    else:
        messages.success(request, "Job saved successfully")
    
    return redirect(request.META.get('HTTP_REFERER', 'jobseeker_dashboard'))