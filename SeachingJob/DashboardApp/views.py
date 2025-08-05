from django.shortcuts import render
from django.contrib.auth.decorators import login_required, user_passes_test
from UserApp.utils import is_recruiter, is_jobseeker

@login_required
@user_passes_test(is_recruiter)
def recruiter_dashboard(request):
    return render(request, 'dashboard/recruiter_dashboard.html')

@login_required
@user_passes_test(is_jobseeker)
def jobseeker_dashboard(request):
    return render(request, 'dashboard/jobseeker_dashboard.html')
