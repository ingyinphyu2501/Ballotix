from accounts.utils import is_admin, is_superadmin

def user_roles(request):
    return {
        'is_admin': is_admin(request.user),
        'is_superadmin': is_superadmin(request.user),
    }