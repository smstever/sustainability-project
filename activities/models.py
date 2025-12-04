from django.db import models
from django.conf import settings


class Activities(models.Model): 
    title = models.CharField(max_length = 50)
    topic = models.CharField(max_length = 50)
    def __str__(self):
        return self.title
    
class FavoritedList(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        db_column='userid',
        unique=True
    )
    class Meta:
        db_table = 'favorited_list'

class UserFavAct(models.Model):
    favoritedList = models.ForeignKey(
        'FavoritedList',
        on_delete=models.CASCADE,
        db_column='fav_list_id',
    )
    activity = models.ForeignKey(
        'Activities',
        on_delete=models.CASCADE,
        db_column='activity_id',
    )
    class Meta:
        unique_together = ('favoritedList', 'activity')
        db_table = 'user_fav_act'
        

class ActDescriptionOptions(models.Model):
    activity = models.ForeignKey(
        'Activities',
        on_delete=models.CASCADE,
        db_column='activity_id',
    )
    description = models.TextField()
    class Meta:
        db_table = 'act_description_options'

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
    description = models.ForeignKey(
        'ActDescriptionOptions',
        on_delete=models.CASCADE,
        db_column = 'description',
    )
    time_logged = models.DateTimeField(auto_now_add=True)
    class Meta:
        db_table = 'user_act_data'