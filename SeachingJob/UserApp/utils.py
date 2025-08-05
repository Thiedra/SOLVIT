# from django.http import HttpResponseForbidden

# def recruiter_required(view_func):
#     def wrapper(request, *args, **kwargs):
#         if request.user.is_authenticated and request.user.role == 'recruiter':
#             return view_func(request, *args, **kwargs)
#         return HttpResponseForbidden("You are not authorized to access this page.")
#     return wrapper

# def jobseeker_required(view_func):
#     def wrapper(request, *args, **kwargs):
#         if request.user.is_authenticated and request.user.role == 'jobseeker':
#             return view_func(request, *args, **kwargs)
#         return HttpResponseForbidden("You are not authorized to access this page.")
#     return wrapper


def is_recruiter(user):
    return user.is_authenticated and user.role == 'recruiter'

def is_jobseeker(user):
    return user.is_authenticated and user.role == 'jobseeker'
