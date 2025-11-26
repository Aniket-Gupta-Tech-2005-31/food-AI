from urllib.parse import quote_plus

from django.views.decorators.csrf import csrf_exempt
from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status

from .models import CartItem
from users.utils import get_user_from_request


def _build_deep_links(dish: str, location: str) -> tuple[str, str]:
    """
    Zomato / Swiggy के लिए simple deep-link like URLs बनाता है।
    असली प्रोडक्शन में यहाँ restaurant-id और dish-id चाहिए होंगे।
    """
    q = quote_plus(f"{dish} {location}")
    zomato = f"https://www.zomato.com/search?q={q}"
    swiggy = f"https://www.swiggy.com/search?q={q}"
    return zomato, swiggy


def _serialize_cart_item(c: CartItem) -> dict:
    return {
        "dish": c.dish,
        "location": c.location,
        "platform": c.platform,
        "total_price": c.total_price,
        "zomato_link": c.zomato_link,
        "swiggy_link": c.swiggy_link,
    }


@csrf_exempt
@api_view(["POST"])
def add_to_cart(request):
    user = get_user_from_request(request)
    if user is None:
        return Response(
            {"detail": "कृपया पहले login / signup करें।"},
            status=status.HTTP_401_UNAUTHORIZED,
        )

    dish = request.data.get("dish")
    location = request.data.get("location", "")
    platform = request.data.get("platform")
    total_price = request.data.get("total_price")

    if not all([dish, platform, total_price is not None]):
        return Response(
            {"detail": "dish, platform और total_price ज़रूरी हैं।"},
            status=status.HTTP_400_BAD_REQUEST,
        )

    zomato_link, swiggy_link = _build_deep_links(dish, location)

    CartItem.objects.create(
        user=user,
        dish=dish,
        location=location,
        platform=platform,
        total_price=total_price,
        zomato_link=zomato_link,
        swiggy_link=swiggy_link,
    )

    qs = CartItem.objects.filter(user=user).order_by("-created_at")[:20]
    items = [_serialize_cart_item(c) for c in qs]

    return Response({"cart": items})


@api_view(["GET"])
def get_cart(request):
    user = get_user_from_request(request)
    if user is None:
        return Response({"cart": []})

    qs = CartItem.objects.filter(user=user).order_by("-created_at")[:20]
    items = [_serialize_cart_item(c) for c in qs]
    return Response({"cart": items})

