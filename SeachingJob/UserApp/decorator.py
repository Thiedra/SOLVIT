from django.contrib.auth.decorators import user_passes_test

def role_required(role_name):
    def check_role(user):
        return user.is_authenticated and user.role == role_name
    return user_passes_test(check_role)


