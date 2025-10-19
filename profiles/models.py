from django.db import models
from django.contrib.auth.models import User
from django.db.models.signals import post_save
from django.dispatch import receiver


class UserProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    username = models.CharField(max_length=50, unique=True)
    name = models.CharField(max_length=100)
    bio = models.TextField(blank=True)
    interests = models.TextField(blank=True)

    def __str__(self):
        return self.user.username

    @receiver(post_save, sender=User)
    def create_or_update_user_profile(sender, instance, created, **kwargs):
        from .models import UserProfile

        if created:
            UserProfile.objects.create(
                user=instance,
                username=instance.username,
                name=instance.get_full_name() or instance.username
            )
        else:
            UserProfile.objects.get_or_create(
                user=instance,
                defaults={
                    "username": instance.username,
                    "name": instance.get_full_name() or instance.username
                },
            )