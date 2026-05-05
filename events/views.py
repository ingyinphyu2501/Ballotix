from datetime import datetime
import json

from django.contrib import messages
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.auth.models import Group
from django.db.models import Count, Max, Q
from django.http import JsonResponse
from django.shortcuts import render, redirect, get_object_or_404
from django.utils import timezone
from django.views.decorators.http import require_POST
from events.models import Event

from categories.models import Category

from events.models import EventNominee

from voting.models import Vote

from accounts.utils import is_superadmin, is_admin

from accounts.utils import is_admin_or_superadmin


# Create your views here.

@login_required
@user_passes_test(is_admin_or_superadmin)
def admin_events(request):
    if is_superadmin(request.user):
        events = Event.objects.all().order_by('-created_at')
    elif is_admin(request.user):
        events = Event.objects.filter(creator=request.user).order_by('-created_at')

    search_key = request.GET.get('searchKey')
    if search_key:
        events = events.filter(Q(title__icontains=search_key) )

    return render(request, 'admin/event/list.html', {'events': events})

@login_required
@user_passes_test(lambda u: Group.objects.get(name='Admin') in u.groups.all())
def admin_events_create(request):
    if request.method == 'POST':
        image = request.FILES.get('image')
        title = request.POST.get('title')
        description = request.POST.get('description')
        start_time = request.POST.get('startTime')
        end_time = request.POST.get('endTime')

        start_dt = datetime.strptime(start_time, "%Y-%m-%dT%H:%M")
        end_dt = datetime.strptime(end_time, "%Y-%m-%dT%H:%M")

        tz = timezone.get_current_timezone()
        start_dt = timezone.make_aware(start_dt, tz)
        end_dt = timezone.make_aware(end_dt, tz)

        has_error = False
        now = timezone.now()

        if Event.objects.filter(title=title).exists():
            messages.error(request, "Title already taken.")
            has_error = True

        # Start time must be in the future
        if start_dt <= now:
            messages.error(request, "Start time must be in the future.")
            has_error = True

        # End time must be after start time
        if start_dt >= end_dt:
            messages.error(request, "End time must be after start time.")
            has_error = True

        # Overlapping events (any date, not only same day)
        overlap_exists = Event.objects.filter(
            start_time__lt=end_dt,
            end_time__gt=start_dt
        ).exists()

        if overlap_exists:
            messages.error(request, "This event overlaps with another event.")
            has_error = True

        if has_error:
            return redirect('admin_events_create')

        Event.objects.create(
            image=image,
            title=title,
            description=description,
            start_time=start_dt,
            end_time=end_dt,
            creator=request.user,
        )

        return redirect('admin_events')

    return render(request, 'admin/event/create.html')


@login_required
@user_passes_test(is_admin_or_superadmin)
def admin_events_update(request, id):
    event = get_object_or_404(Event, id=id)

    if request.method == 'POST':
        image = request.FILES.get('image')
        title = request.POST.get('title')
        description = request.POST.get('description')
        start_time = request.POST.get('startTime')
        end_time = request.POST.get('endTime')

        has_error = False
        now = timezone.now()

        # Title uniqueness (exclude current event)
        if Event.objects.filter(title=title).exclude(id=event.id).exists():
            messages.error(request, "Title already taken.")
            has_error = True

        # If time fields are provided, validate them
        if start_time and end_time:
            start_dt = datetime.strptime(start_time, "%Y-%m-%dT%H:%M")
            end_dt = datetime.strptime(end_time, "%Y-%m-%dT%H:%M")

            tz = timezone.get_current_timezone()
            start_dt = timezone.make_aware(start_dt, tz)
            end_dt = timezone.make_aware(end_dt, tz)

            # Start time must be in future
            if start_dt <= now:
                messages.error(request, "Start time must be in the future.")
                has_error = True

            # End must be after start
            if start_dt >= end_dt:
                messages.error(request, "End time must be after start time.")
                has_error = True

            # Overlap check (exclude current event)
            overlap_exists = Event.objects.filter(
                start_time__lt=end_dt,
                end_time__gt=start_dt
            ).exclude(id=event.id).exists()

            if overlap_exists:
                messages.error(request, "This event overlaps with another event.")
                has_error = True

        if has_error:
            return render(request, 'admin/event/update.html', {'event': event})

        # Update fields
        if image is not None:
            event.image = image

        event.title = title
        event.description = description

        # Update time only if provided
        if start_time and end_time:
            event.start_time = start_dt
            event.end_time = end_dt

        event.save()
        return redirect('admin_events_approval_details', id=event.id)

    return render(request, 'admin/event/update.html', {'event': event})

@login_required
@user_passes_test(lambda u: Group.objects.get(name='Admin') in u.groups.all())
def admin_events_delete(request, id):
    event = Event.objects.get(id=id)
    event.delete()
    return redirect('admin_events')

# @login_required
# @user_passes_test(lambda u: Group.objects.get(name='Admin') in u.groups.all())
# @require_POST
# def admin_events_update_status(request, id):
#     if request.method == "POST":
#         event = get_object_or_404(Event, id=id)
#         new_status = request.POST.get("status")
#         now = timezone.now()
#
#         # Cache time states
#         has_started = now >= event.start_time
#         has_ended = now >= event.end_time
#         is_live_window = event.start_time <= now <= event.end_time
#
#         if new_status == "live":
#
#             # Only one live event allowed
#             already_live = (
#                 Event.objects
#                 .filter(status="live")
#                 .exclude(id=event.id)
#                 .exists()
#             )
#
#             if already_live:
#                 messages.error(request, "Another event is already LIVE. Wait until it ends.")
#                 return redirect("admin_events")
#
#             if not has_started:
#                 messages.error(request, "Event cannot be set to LIVE because it hasn't started yet.")
#                 return redirect("admin_events")
#
#             if has_ended:
#                 messages.error(request, "Event cannot be set to LIVE because it has already ended.")
#                 return redirect("admin_events")
#
#         elif new_status == "upcoming":
#
#             if has_ended:
#                 messages.error(request, "Event cannot be set to UPCOMING because it has already ended.")
#                 return redirect("admin_events")
#
#             if is_live_window:
#                 messages.error(request, "Event cannot be set to UPCOMING because it is currently LIVE.")
#                 return redirect("admin_events")
#
#         elif new_status == "ended":
#
#             if not has_started:
#                 messages.error(request, "Event cannot be set to ENDED because it hasn't started yet.")
#                 return redirect("admin_events")
#
#             if not has_ended:
#                 messages.error(request, "Event cannot be set to ENDED because it is still ongoing.")
#                 return redirect("admin_events")
#
#         # Update status
#         event.status = new_status
#         event.save()
#         return redirect('admin_events')
#
#     return render(request, 'admin/event/list.html')

@login_required
@user_passes_test(lambda u: Group.objects.get(name='Admin') in u.groups.all())
def admin_events_details(request, id):
    event = Event.objects.get(id=id)

    if event.status == 'live':
        return redirect('admin_voting_result')

    categories = Category.objects.filter(event=event)

    nominees = EventNominee.objects.filter(
        event=event,
    ).select_related(
        'nominee', 'event', 'category',
    ).annotate(
        vote_count=Count('vote')
    ).order_by('-vote_count')

    category_id = request.GET.get('category')
    selected_category = None
    if category_id:
        selected_category = get_object_or_404(Category, id=category_id)
        nominees = nominees.filter(category=selected_category)

    last_vote_time = Vote.objects.filter(
        event=event,
    ).aggregate(last=Max('created_at'))['last']

    return render(request, 'admin/event/details.html', {
        'event': event,
        'categories': categories,
        'selected_category': selected_category,
        'nominees': nominees,
        'last_vote_time': last_vote_time,
    })

@login_required
@user_passes_test(lambda u: Group.objects.get(name='Superadmin') in u.groups.all())
def admin_events_approval(request):
    events = Event.objects.all().order_by('-created_at')
    return render(request, 'admin/event/approval.html', {'events': events})

@login_required
@user_passes_test(lambda u: Group.objects.get(name='Superadmin') in u.groups.all())
def admin_events_approval_details(request, id):
    event = Event.objects.get(id=id)
    categories = Category.objects.filter(event=event)
    nominees = EventNominee.objects.filter(event=event).select_related('nominee', 'event', 'category')

    category_id = request.GET.get('category')
    selected_category = None
    if category_id:
        selected_category = get_object_or_404(Category, id=category_id)
        nominees = nominees.filter(category=selected_category)

    return render(request, 'admin/event/approval-details.html', {
        'event': event,
        'categories': categories,
        'selected_category': selected_category,
        'nominees': nominees,
    })

@login_required
@user_passes_test(lambda u: Group.objects.get(name='Superadmin') in u.groups.all())
def admin_events_approval_status_update(request, id):
    if request.method == "POST":
        event = get_object_or_404(Event, id=id)
        new_approval_status = request.POST.get("approvalStatus")
        now = timezone.now()

        if new_approval_status not in ["approved", "pending", "rejected"]:
            messages.error(request, "Invalid approval status.")
            return redirect('admin_events_approval')

        # If rejected → immediately end it
        if new_approval_status == "rejected":
            event.status = "ended"

        # If approved again → recalculate correct status
        elif new_approval_status == "approved":
            if now < event.start_time:
                event.status = "upcoming"
            elif event.start_time <= now <= event.end_time:
                event.status = "live"
            else:
                event.status = "ended"

        event.approval_status = new_approval_status
        event.save()

        return redirect('admin_events_approval')

    return render(request, 'admin/event/approval.html')


@login_required
@user_passes_test(lambda u: Group.objects.get(name='User') in u.groups.all())
def user_events(request):
    live_event = Event.objects.filter(status='live', approval_status='approved').first()

    ended_events = Event.objects.none()

    if live_event:
        # Filter ended events created by the same admin as the live event
        ended_events = Event.objects.filter(
            status='ended',
            creator=live_event.creator
        ).order_by('-end_time')

    return render(request, 'user/events/list.html', {'events': ended_events})

@login_required
@user_passes_test(lambda u: Group.objects.get(name='User') in u.groups.all())
def user_events_details(request, id):
    event = get_object_or_404(Event, id=id)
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

    winner = nominees.first()

    return render(request, 'user/events/details.html', {
        'event': event,
        'categories': categories,
        'selected_category': selected_category,
        'winner': winner,
    })
