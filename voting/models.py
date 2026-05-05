from django.contrib.auth.models import User
from django.db import models

from categories.models import Category
from events.models import Event, EventNominee


# Create your models here.
class Vote(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    event = models.ForeignKey(Event, on_delete=models.CASCADE)
    category = models.ForeignKey(Category, on_delete=models.CASCADE)
    event_nominee = models.ForeignKey(EventNominee, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('user', 'event', 'category')

    def __str__(self):
        return f'{self.user.username} voted in {self.event.title} - {self.category.name} - {self.event_nominee.nominee} '
