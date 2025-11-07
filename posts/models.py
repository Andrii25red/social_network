from django.db import models
from django.contrib.auth.models import User
# Create your models here.

class Profil(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    bio = models.TextField(blank=True, null=True)
    followers = models.ManyToManyField(User, blank=True, related_name='following_profiles')

    def __str__(self):
        return f"Профіль користувача {self.user.username}"

    def followers_count(self):
        return self.followers.count()
    
class Publication(models.Model):
    profile = models.ForeignKey(Profil, on_delete=models.CASCADE, related_name='publicatones')
    likes = models.ManyToManyField(User, related_name='liked_publicationes', blank=True)
    time = models.DateTimeField(auto_now_add=True)
    text = models.TextField(blank=True, null=True)
    def __str__(self):
        return f"Публікації користувача {self.profile.user.username}"
    def like_counte(self):
        return self.likes.count()
    def is_liked(self, user):
        return self.likes.filter(id=user.id).exists()
    def is_liked_by(self, user):
        return self.likes.filter(id=user.id).exists()

    
class MediaItem(models.Model):
    publication = models.ForeignKey(Publication, on_delete=models.CASCADE, related_name='media_items', null= False, blank=False)
    file = models.FileField(upload_to='publications/')
    def is_image(self):
        return self.file.name.lower().endswith(('.png', '.jpg', '.jpeg', '.gif'))
    def is_video(self):
        return self.file.name.lower().endswith(('.mp4', '.mov', '.avi', '.mkv'))
