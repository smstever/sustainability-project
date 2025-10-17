from django.db import models

class Activities(models.Model): 
    title = models.CharField(max_length = 50)
    topic = models.CharField(max_length = 50)
    favorited = models.BooleanField()
    def __str__(self):
        return self.title