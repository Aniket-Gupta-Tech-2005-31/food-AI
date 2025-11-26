from django.contrib.auth import authenticate, get_user_model
from django.views.decorators.csrf import csrf_exempt
from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status

from .models import UserProfile
from .utils import create_jwt_for_user


User = get_user_model()


@csrf_exempt
@api_view(["POST"])
def signup(request):
    name = request.data.get("name")
    email = request.data.get("email")
    password = request.data.get("password")
    if not all([name, email, password]):
        return Response(
            {"detail": "name, email और password ज़रूरी हैं।"},
            status=status.HTTP_400_BAD_REQUEST,
        )
    if User.objects.filter(email=email).exists():
        return Response(
            {"detail": "इस email से user पहले से मौजूद है।"},
            status=status.HTTP_400_BAD_REQUEST,
        )
    user = User.objects.create_user(username=email, email=email, password=password)
    user.first_name = name
    user.save()
    UserProfile.objects.create(user=user)
    token = create_jwt_for_user(user)
    return Response({"token": token, "name": name, "email": email})


@csrf_exempt
@api_view(["POST"])
def login(request):
    email = request.data.get("email")
    password = request.data.get("password")
    if not all([email, password]):
        return Response(
            {"detail": "email और password ज़रूरी हैं।"},
            status=status.HTTP_400_BAD_REQUEST,
        )
    user = authenticate(username=email, password=password)
    if not user:
        return Response(
            {"detail": "गलत email या password।"},
            status=status.HTTP_400_BAD_REQUEST,
        )
    token = create_jwt_for_user(user)
    return Response({"token": token, "name": user.first_name, "email": user.email})


