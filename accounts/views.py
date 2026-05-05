from django.contrib import messages
from django.contrib.auth import logout, authenticate, login
from django.contrib.auth.decorators import login_required, user_passes_test
from django.db.models import Count, Q
from django.http import JsonResponse
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.models import User, Group
from django.utils.timezone import localtime

from events.models import Event

from categories.models import Category

from events.models import EventNominee

from voting.models import Vote

from accounts.utils import is_superadmin

from accounts.utils import is_admin_or_superadmin

from accounts.utils import is_admin


# Create your views here.
def register_view(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        email = request.POST.get('email')
        password = request.POST.get('password')
        confirm_password = request.POST.get('confirmPassword')

        has_error = False

        if password != confirm_password:
            messages.error(request, 'Passwords do not match.')
            has_error = True

        if User.objects.filter(username=username).exists():
            messages.error(request, "Username already taken.")
            has_error = True

        if has_error:
            return redirect('register')

        user = User.objects.create_user(
            username=username,
            email=email,
            password=password,
        )

        user.groups.add(Group.objects.get(name="User"))
        user.save()
        return redirect('login')

    return render(request, 'authentication/register.html')

def login_view(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')

        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)

            if user.groups.filter(name="Superadmin").exists():
                return redirect('admin_calendar')

            elif user.groups.filter(name="Admin").exists():
                return redirect('admin_calendar')

            else:
                return redirect('user_home')
        else:
            messages.error(request, 'Credentials do not match.')
            return redirect('login')

    return render(request, 'authentication/login.html')

@login_required
def logout_view(request):
    logout(request)
    return redirect('login')

@login_required
@user_passes_test(is_admin_or_superadmin)
def admin_dashboard(request):
    events = Event.objects.filter(
        approval_status__in=['approved', 'pending']
    )

    data = []
    for e in events:
        data.append({
            "id": e.id,
            "title": e.title,
            "start": localtime(e.start_time).strftime("%Y-%m-%dT%H:%M"),
            "end": localtime(e.end_time).strftime("%Y-%m-%dT%H:%M"),
            "status": e.status,
            "approval": e.approval_status,
            "creator_id": e.creator.id if e.creator else None,  # ✅ add creator_id

        })

    return JsonResponse(data, safe=False)


@login_required
@user_passes_test(is_admin_or_superadmin)
def admin_calendar(request):
    if is_superadmin(request.user):
        return render(request, "admin/home/superadmin-calendar.html")
    elif is_admin(request.user):
        return render(request, "admin/home/admin-calendar.html")

@login_required
@user_passes_test(lambda u: Group.objects.get(name='Admin') in u.groups.all())
def admin_profile_update(request):
    if request.method == 'POST':
        user = request.user
        username = request.POST.get('username')
        email = request.POST.get('email')

        if User.objects.filter(username=username).exclude(id=user.id).exists():
            messages.error(request, "Username already taken.")
            return redirect('admin_profile_edit')

        user.username = username
        user.email = email
        user.save()
        return redirect('admin_profile_edit')

    return render(request, 'admin/profile/update.html')

@login_required
@user_passes_test(lambda u: Group.objects.get(name='Superadmin') in u.groups.all())
def admin_users_list(request):
    users = User.objects.filter(groups__name='User').order_by('-date_joined')

    search_key = request.GET.get('searchKey')
    if search_key:
        users = users.filter(
            Q(username__icontains=search_key) |
            Q(email__icontains=search_key)
        )

    return render(request, 'admin/account/user-list.html', {'users': users})

@login_required
@user_passes_test(lambda u: Group.objects.get(name='Superadmin') in u.groups.all())
def admin_users_history(request, id):
    user = get_object_or_404(User, id=id)
    user_history = Vote.objects.filter(user=user)
    return render(request, 'admin/account/user-history.html', {
        'user_history': user_history,
        'user': user,
    })

@login_required
@user_passes_test(lambda u: Group.objects.get(name='Superadmin') in u.groups.all())
def admin_new(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        email = request.POST.get('email')
        password = request.POST.get('password')
        confirm_password = request.POST.get('confirmPassword')

        has_error = False

        if password != confirm_password:
            messages.error(request, 'Passwords do not match.')
            has_error = True

        if User.objects.filter(username=username).exists():
            messages.error(request, "Username already taken.")
            has_error = True

        if has_error:
            return redirect('admin_new')

        user = User.objects.create_user(
            username=username,
            email=email,
            password=password,
        )

        user.groups.add(Group.objects.get(name="Admin"))
        user.save()
        return redirect('admin_admins_list')

    return render(request, 'admin/account/new-admin.html')

@login_required
@user_passes_test(lambda u: Group.objects.get(name='Superadmin') in u.groups.all())
def admin_admins_list(request):
    admins = User.objects.filter(groups__name='Admin').order_by('-date_joined')

    search_key = request.GET.get('searchKey')
    if search_key:
        admins = admins.filter(
            Q(username__icontains=search_key) |
            Q(email__icontains=search_key)
        )
    return render(request, 'admin/account/admin-list.html', {'admins': admins})

@login_required
@user_passes_test(lambda u: Group.objects.get(name='User') in u.groups.all())
def user_home(request):
    event = Event.objects.filter(status='live', approval_status='approved').first()
    categories = Category.objects.filter(event=event)

    category_id = request.GET.get('category')
    if category_id:
        selected_category = get_object_or_404(Category, id=category_id)
    else:
        selected_category = categories.first()

    nominees = EventNominee.objects.filter(
        event=event,
        category=selected_category
    ).select_related('nominee').annotate(
        vote_count=Count('vote')
    ).order_by('-vote_count')

    total_votes = Vote.objects.filter(
        event=event,
        category=selected_category
    ).count()

    # Add percentage to each nominee
    for n in nominees:
        n.percentage = (n.vote_count / total_votes * 100) if total_votes > 0 else 0

    top_three_nominees = nominees[:3]

    return render(request, 'user/home/home.html', {
        'event': event,
        'categories': categories,
        'selected_category': selected_category,
        'top_three_nominees': top_three_nominees,
        'total_votes': total_votes,
    })


@login_required
@user_passes_test(lambda u: Group.objects.get(name='User') in u.groups.all())
def user_profile_update(request):
    if request.method == 'POST':
        user = request.user
        username = request.POST.get('username')
        email = request.POST.get('email')

        if User.objects.filter(username=username).exclude(id=user.id).exists():
            messages.error(request, "Username already taken.")
            return redirect('user_profile_edit')

        user.username = username
        user.email = email
        user.save()
        return redirect('user_profile_edit')
    return render(request, 'user/profile/update.html')

@login_required
@user_passes_test(lambda u: Group.objects.get(name='User') in u.groups.all())
def user_password_change(request):
    return render(request, 'user/profile/change-password.html')

