import jwt
from django.conf import settings
from django.contrib.auth import get_user_model
from typing import Optional


User = get_user_model()


def create_jwt_for_user(user: User) -> str:
    payload = {"user_id": user.id}
    token = jwt.encode(payload, settings.SECRET_KEY, algorithm="HS256")
    # PyJWT>=2 returns str already
    return token


def get_user_from_token(token: str) -> Optional[User]:
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=["HS256"])
        user_id = payload.get("user_id")
        if not user_id:
            return None
        return User.objects.filter(id=user_id).first()
    except Exception:
        return None


def get_user_from_request(request) -> Optional[User]:
    """
    Authorization: Bearer <token> header से current user निकालने का helper।
    """
    auth_header = request.META.get("HTTP_AUTHORIZATION", "")
    if not auth_header.startswith("Bearer "):
        return None
    token = auth_header.split(" ", 1)[1].strip()
    if not token:
        return None
    return get_user_from_token(token)

