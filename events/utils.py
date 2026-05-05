from django.utils import timezone
from events.models import Event

def auto_update_event_status():
    now = timezone.now()

    # End everything that is expired
    Event.objects.filter(
        end_time__lte=now
    ).exclude(status="ended").update(status="ended")

    # Find events that SHOULD be live right now
    valid_live_events = Event.objects.filter(
        approval_status="approved",
        start_time__lte=now,
        end_time__gt=now
    ).order_by("start_time")

    if valid_live_events.exists():
        next_event = valid_live_events.first()

        # End all other live events
        Event.objects.filter(status="live").exclude(id=next_event.id).update(status="ended")

        # Set correct one to live
        if next_event.status != "live":
            next_event.status = "live"
            next_event.save()

    # Ensure future events are upcoming
    Event.objects.filter(
        start_time__gt=now
    ).exclude(status="upcoming").update(status="upcoming")