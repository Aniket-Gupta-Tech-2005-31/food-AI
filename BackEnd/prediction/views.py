from django.views.decorators.csrf import csrf_exempt
from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status

from scraper.utils import mock_scrape_prices
from ml_models.predictor import predict_price_series


@csrf_exempt
@api_view(["POST"])
def predict_price(request):
    dish = request.data.get("dish")
    location = request.data.get("location")
    if not dish or not location:
        return Response(
            {"detail": "dish और location दोनों ज़रूरी हैं।"},
            status=status.HTTP_400_BAD_REQUEST,
        )

    # पहले current prices से base price निकालें
    price_data = mock_scrape_prices(dish, location)
    base_price = price_data["base_price_for_prediction"]

    prediction = predict_price_series(dish, location, base_price)
    return Response(prediction)


