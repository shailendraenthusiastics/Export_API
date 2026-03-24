from django.db import models


class UserData(models.Model):
    name = models.CharField(max_length=25)
    city = models.CharField(max_length=30)
    mobile_number = models.CharField(max_length=10)
    status = models.BooleanField(default=True)
    custom_form_data = models.TextField()

    def __str__(self):
        return self.name


class UserInfo(models.Model):
    user = models.ForeignKey(
        UserData, on_delete=models.CASCADE, related_name="UserInfo"
    )
    mobile_number = models.CharField(max_length=10)
    address = models.TextField()
    profile_image = models.ImageField(upload_to="profile_images/")

    def __str__(self):
        return f"{self.user.name} - UserInfo"
