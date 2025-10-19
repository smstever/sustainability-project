from django.db import models

class Profile(models.Model):
    username = models.CharField(max_length=50, unique=True)
    name = models.CharField(max_length=100)
    bio = models.TextField(blank=True)
    interests = models.TextField(blank=True)  # comma-separated list

    def get_interests_list(self):
        return [i.strip() for i in self.interests.split(',')] if self.interests else []

    def __str__(self):
        return self.name