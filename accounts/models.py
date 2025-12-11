from django.db import models
from django.contrib.auth.models import User

# Create your models here.

class Profile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    phone_number = models.CharField(max_length=20)
    sex = models.CharField(max_length=10, choices=[('male', 'Male'), ('female', 'Female'), ('other', 'Other')])
    birthdate = models.DateField()
    country = models.CharField(max_length=50)
    region = models.CharField(max_length=50)
    current_address = models.CharField(max_length=255)
    email_verified = models.BooleanField(default=False)
    activation_sent_at = models.DateTimeField(null=True, blank=True)
    profile_pic = models.ImageField(upload_to='profile_pics/', blank=True, null=True)

    def __str__(self):
        return f"{self.user.username} Profile"
