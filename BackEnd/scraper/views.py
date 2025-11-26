from django.views.decorators.csrf import csrf_exempt
from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status

from .utils import mock_scrape_prices
from users.utils import get_user_from_request


@csrf_exempt
@api_view(["POST"])
def get_prices(request):
    dish = request.data.get("dish")
    location = request.data.get("location")
    if not dish or not location:
        return Response(
            {"detail": "dish और location दोनों ज़रूरी हैं।"},
            status=status.HTTP_400_BAD_REQUEST,
        )
    data = mock_scrape_prices(dish, location)
    return Response(data)


@csrf_exempt
@api_view(["POST"])
def search(request):
    """
    Simple search endpoint – डेमो के लिए सिर्फ scraped data से ही response।
    """
    dish = request.data.get("dish")
    location = request.data.get("location")
    if not dish or not location:
        return Response(
            {"detail": "dish और location दोनों ज़रूरी हैं।"},
            status=status.HTTP_400_BAD_REQUEST,
        )
    data = mock_scrape_prices(dish, location)
    suggestions = [
        {"dish": dish, "restaurant": p["restaurant_name"], "platform": p["name"]}
        for p in data["platforms"]
    ]
    return Response({"results": suggestions})


@csrf_exempt
@api_view(["POST"])
def home_dishes(request):
    """
    Homepage के लिए curated dishes की list,
    हर dish के लिए Zomato/Swiggy prices के साथ।
    """
    location = request.data.get("location")
    if not location:
        return Response(
            {"detail": "location ज़रूरी है।"},
            status=status.HTTP_400_BAD_REQUEST,
        )

    # user-based recommendation – पहले user के favourite dishes, फिर curated list
    user = get_user_from_request(request)

    base_dishes = [
        "Paneer Tikka",
        "Paneer Butter Masala",
        "Veg Biryani",
        "Chicken Biryani",
        "Margherita Pizza",
        "Grilled Salad",
        "Burger Combo",
        "Pasta Alfredo",
    ]

    user_dishes: list[str] = []
    if user is not None:
        from cart.models import CartItem  # local import to avoid circular

        qs = (
            CartItem.objects.filter(user=user)
            .order_by("-created_at")
            .values_list("dish", flat=True)
        )
        seen = set()
        for d in qs:
            if d not in seen:
                seen.add(d)
                user_dishes.append(d)
            if len(user_dishes) >= 6:
                break

    final_dishes: list[str] = []
    for d in user_dishes + base_dishes:
        if d not in final_dishes:
            final_dishes.append(d)

    cards = [mock_scrape_prices(d, location) for d in final_dishes]
    return Response({"items": cards})

