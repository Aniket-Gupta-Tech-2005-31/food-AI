from django.urls import path

from . import views

urlpatterns = [
    path("add-to-cart/", views.add_to_cart, name="add-to-cart"),
    path("get-cart/", views.get_cart, name="get-cart"),
]


