from django.db import models
from django.contrib.auth.models import User
from django.db.models.signals import post_save
from django.dispatch import receiver

def user_directory_path(instance, filename):
    email = instance.user.username
    email_id = email[:-10]
    return f'profile_pics/{email_id}/{filename}'

class UserProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    username = models.CharField(max_length=50, unique=True)
    name = models.CharField(max_length=100)
    bio = models.TextField(blank=True)
    interests = models.TextField(blank=True)
    profile_picture = models.ImageField(
        upload_to=user_directory_path,
        blank=True,
        null=True,
        default='images/default_profile.png'
    )
    notify_messages = models.BooleanField(default=True)
    notify_event_updates = models.BooleanField(default=True)
    notify_mentions = models.BooleanField(default=True)
    notify_other = models.BooleanField(default=True)

    has_completed_onboarding = models.BooleanField(default=False)

    def __str__(self):
        return self.user.username

    @property
    def display_picture_url(self):
        if self.profile_picture:
            return self.profile_picture.url
        return '/static/images/default_profile.png'

@receiver(post_save, sender=User)
def create_or_update_user_profile(sender, instance, created, **kwargs):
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