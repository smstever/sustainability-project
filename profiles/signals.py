from django.db.models.signals import post_save
from django.dispatch import receiver
from django.contrib.auth.models import User as AuthUser
from .models import UserProfile


@receiver(post_save, sender=AuthUser)
def create_or_update_user_profile(sender, instance, created, **kwargs):
    if created:
        UserProfile.objects.create(
            user=instance,
            username=instance.username,
            name=instance.first_name or instance.username
        )
    else:
        instance.userprofile.save()