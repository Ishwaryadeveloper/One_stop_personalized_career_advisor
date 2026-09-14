from django.db import models

# Create your models here.
from django.db import models

class Profile(models.Model):
    name = models.CharField(max_length=100)
    education = models.CharField(max_length=100)
    skills = models.CharField(max_length=200)
    interests = models.CharField(max_length=200)

    def __str__(self):
        return self.name