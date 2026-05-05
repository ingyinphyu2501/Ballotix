from django.contrib.auth.models import User
from django.db import models

from voting.models import Vote


# Create your models here.
class Certificate(models.Model):
    vote = models.ForeignKey(Vote, on_delete=models.CASCADE)
    certificate_code = models.CharField(max_length=20, unique=True)
    issued_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.certificate_code
