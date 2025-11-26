from django.conf import settings
from django.db import models


class CartItem(models.Model):
    # user-specific cart; anonymous users के लिए user null रह सकता है
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="cart_items",
    )
    dish = models.CharField(max_length=255)
    location = models.CharField(max_length=255, blank=True)
    platform = models.CharField(max_length=50)
    total_price = models.FloatField()
    zomato_link = models.URLField()
    swiggy_link = models.URLField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self) -> str:  # pragma: no cover
        return f"{self.dish} @ {self.platform}"

