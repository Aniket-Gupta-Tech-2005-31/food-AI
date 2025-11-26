from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/", include("users.urls")),
    path("api/", include("scraper.urls")),
    path("api/", include("prediction.urls")),
    path("api/", include("compare.urls")),
    path("api/", include("cart.urls")),
]


