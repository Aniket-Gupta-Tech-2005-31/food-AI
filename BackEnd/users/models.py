from django.conf import settings
from django.db import models


class UserProfile(models.Model):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="profile"
    )
    phone = models.CharField(max_length=20, blank=True)
    veg_preference = models.BooleanField(default=True)
    spicy_level = models.IntegerField(default=2)  # 1-5
    budget_preference = models.IntegerField(default=3)  # 1-5

    def __str__(self) -> str:  # pragma: no cover - simple repr
        return f"Profile({self.user.email})"


