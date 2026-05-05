from django.utils import timezone
from events.models import Event

from accounts.utils import is_admin, is_user

from events.utils import auto_update_event_status


def voting_status(request):
    auto_update_event_status()
    active_event = None
    voting_open = False

    if request.user.is_authenticated:
        if is_admin(request.user):
            active_event = Event.objects.filter(
                status='live',
                approval_status='approved',
                creator=request.user  # only this admin's events
            ).first()
        else:
            active_event = Event.objects.filter(
                status='live',
                approval_status='approved',
            ).first()

        if active_event:
            now = timezone.now()
            voting_open = active_event.start_time <= now <= active_event.end_time

    return {
        'active_event': active_event,
        'voting_open': voting_open,
    }
