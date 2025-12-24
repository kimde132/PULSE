from django.db import models


class News(models.Model):
    title = models.CharField(max_length=255)
    description = models.TextField()
    link = models.URLField()
    pub_date = models.DateTimeField()

    def __str__(self):
        return self.title