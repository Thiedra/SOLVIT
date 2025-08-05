from django.shortcuts import render, redirect, get_object_or_404
from JobsApp.models import Job
from JobsApp.models import CustomUser
from django.contrib.admin.views.decorators import staff_member_required

@staff_member_required
def admin_job_list(request):
    jobs = Job.objects.all().order_by('-created_at')
    return render(request, 'admin_panel/job_list.html', {'jobs': jobs})

@staff_member_required
def approve_job(request, job_id):
    job = get_object_or_404(Job, id=job_id)
    job.is_approved = True
    job.save()
    return redirect('admin_job_list')

@staff_member_required
def toggle_job_status(request, job_id):
    job = get_object_or_404(Job, id=job_id)
    job.is_active = not job.is_active
    job.save()
    return redirect('admin_job_list')


@staff_member_required
def user_list(request):
    users = CustomUser.objects.exclude(is_superuser=True)
    return render(request, 'admin_panel/user_list.html', {'users': users})

@staff_member_required
def toggle_user_status(request, user_id):
    user = get_object_or_404(CustomUser, id=user_id)
    user.is_active = not user.is_active
    user.save()
    return redirect('admin_user_list')
