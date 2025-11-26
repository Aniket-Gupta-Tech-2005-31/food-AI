from django.urls import path

from . import views

urlpatterns = [
    path("get-prices/", views.get_prices, name="get-prices"),
    path("search/", views.search, name="search"),
    path("home-dishes/", views.home_dishes, name="home-dishes"),
]



