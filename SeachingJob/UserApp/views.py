from django.shortcuts import render, redirect
from django.contrib.auth import login, authenticate, logout
from .forms import UserRegistrationForm, CustomLoginForm
from .models import CustomUser
from django.contrib.auth.decorators import login_required
from JobsApp.models import JobApplication, Job
from datetime import datetime, timedelta


def home_view(request):
    # Get jobs posted in the last 7 days, ordered by newest first
    recent_cutoff = datetime.now() - timedelta(days=7)
    featured_jobs = Job.objects.filter(
        created_at__gte=recent_cutoff
    ).order_by('-created_at')[:3]  # Get 3 most recent
    
    return render(request, 'users/home.html', {
        'featured_jobs': featured_jobs
    })


# def home_view(request):
#     return render(request, 'users/home.html')

def register_view(request):
    if request.method == 'POST':
        form = UserRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.set_password(form.cleaned_data['password'])  # Hash the password
            user.save()
            login(request, user)
            return redirect_role_based(user)
    else:
        form = UserRegistrationForm()
    return render(request, 'users/register.html', {'form': form})

def login_view(request):
    if request.method == 'POST':
        form = CustomLoginForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            return redirect_role_based(user)
    else:
        form = CustomLoginForm()
    return render(request, 'users/login.html', {'form': form})

def logout_view(request):
    logout(request)
    return redirect('home')

def redirect_role_based(user):
    if user.role == 'admin':
        return redirect('/admin/')
    elif user.role == 'recruiter':
        return redirect('/dashboard/recruiter/')
    elif user.role == 'jobseeker':
        return redirect('/dashboard/jobseeker/')
    else:
        return redirect('home')
    
    

# def redirect_role_based(user):
#     if user.role == 'admin':
#         return redirect('/admin/')
#     return redirect(f'/dashboard/{user.role}/')

