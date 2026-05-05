from django.contrib import admin

from events.models import Event, EventNominee

# Register your models here.
admin.site.register(Event)
admin.site.register(EventNominee)
