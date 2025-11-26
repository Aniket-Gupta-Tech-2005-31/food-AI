from django.views.decorators.csrf import csrf_exempt
from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status

from scraper.utils import mock_scrape_prices


@csrf_exempt
@api_view(["POST"])
def recommendations(request):
    dish = request.data.get("dish")
    location = request.data.get("location")
    if not dish or not location:
        return Response(
            {"detail": "dish और location दोनों ज़रूरी हैं।"},
            status=status.HTTP_400_BAD_REQUEST,
        )

    price_data = mock_scrape_prices(dish, location)
    platforms = price_data["platforms"]
    base_total = min(p["total_price"] for p in platforms)

    # simple content + price based variations
    base_name = dish.strip()
    variations = [
        ("Paneer Angara", -40),
        ("Paneer Butter Masala", -20),
        ("Paneer Tikka", 0),
        ("Veg Biryani", -30),
        ("Grilled Salad", -50),
    ]

    rec_items = []
    for name, diff in variations:
        price = max(80, base_total + diff)
        reason = "similar taste, सस्ता विकल्प" if diff < 0 else "popular choice"
        if "salad" in name.lower() or "grilled" in name.lower():
            reason = "healthy swap"
        rec_items.append(
            {
                "name": name,
                "price": price,
                "reason": reason,
            }
        )

    best_restaurants = [p["restaurant_name"] for p in platforms]

    return Response(
        {
            "items": rec_items[:4],
            "best_restaurants": best_restaurants,
        }
    )


