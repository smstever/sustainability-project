from django.db import models
from django.conf import settings


class Activities(models.Model): 
    title = models.CharField(max_length = 50)
    topic = models.CharField(max_length = 50)
    favorited = models.BooleanField(default=False)
    def __str__(self):
        return self.title

class UserActData(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        db_column='userid',
    )
    activity = models.ForeignKey(
        'Activities',
        on_delete=models.CASCADE,
        db_column='activity_id',
    )
    input = models.TextField()
    description = models.TextField(blank=True)
    time_logged = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'user_act_data'