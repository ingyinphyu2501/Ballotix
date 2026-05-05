from django.db import models

# Create your models here.
class Category(models.Model):
    event = models.ForeignKey('events.Event', on_delete=models.CASCADE, related_name='categories')
    name = models.CharField(max_length=50, unique=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name_plural = "Categories"

    def __str__(self):
        return self.name
