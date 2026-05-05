def is_admin(user):
    return user.is_authenticated and user.groups.filter(name='Admin').exists()

def is_superadmin(user):
    return user.is_authenticated and user.groups.filter(name='Superadmin').exists()

def is_admin_or_superadmin(user):
    return user.groups.filter(name__in=['Admin', 'Superadmin']).exists()

def is_user(user):
    return user.is_authenticated and user.groups.filter(name='User').exists()