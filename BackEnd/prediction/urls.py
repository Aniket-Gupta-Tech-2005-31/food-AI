from django.urls import path

from . import views

urlpatterns = [
    path("predict-price/", views.predict_price, name="predict-price"),
]


