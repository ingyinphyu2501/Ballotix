from django.conf import settings
from django.db import models

# Create your models here.
class Nominee(models.Model):
    name = models.CharField(max_length=50)
    image = models.ImageField(upload_to='nominees/images/')
    description = models.TextField(null=True, blank=True)

    creator = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='created_nominees'
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.name
