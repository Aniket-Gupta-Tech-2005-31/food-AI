from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta
from typing import List, Tuple
import math
import random


@dataclass
class PredictedPoint:
    time: str
    price: float
    lower: float
    upper: float


@dataclass
class ContextFeatures:
    hour: int
    weekday: int
    is_weekend: bool
    is_lunch_peak: bool
    is_dinner_peak: bool
    is_festival: bool


def _build_context(dt: datetime) -> ContextFeatures:
    """
    एक टाइमस्टैम्प से high‑level फीचर्स निकालता है:
    - hour, weekday
    - weekend flag
    - lunch/dinner peak
    - simple festival heuristic
    """
    weekday = dt.weekday()
    hour = dt.hour
    is_weekend = weekday >= 5
    is_lunch_peak = 12 <= hour <= 15
    is_dinner_peak = 19 <= hour <= 22

    # Demo festival heuristic: मान लो महीने की 1–3 और 25–31 तारीख में festivals / offers ज़्यादा होते हैं
    is_festival = dt.day in list(range(1, 4)) + list(range(25, 32))

    return ContextFeatures(
        hour=hour,
        weekday=weekday,
        is_weekend=is_weekend,
        is_lunch_peak=is_lunch_peak,
        is_dinner_peak=is_dinner_peak,
        is_festival=is_festival,
    )


def _apply_feature_effects(
    base_price: float, ctx: ContextFeatures, dish: str, location: str
) -> Tuple[float, float]:
    """
    फीचर‑बेस्ड प्राइस जनरेटर:
    - टाइम ऑफ डे (लंच / डिनर peak)
    - वीकेंड vs वीकडे
    - festival / offer days
    - डिश टाइप (paneer, biryani, pizza etc) और location sensitivity

    Returns: (mean_price, std_dev) जिसके आस‑पास हम confidence band बनाते हैं।
    """
    price = base_price

    # टाइम ऑफ डे – peak hours में surge
    if ctx.is_lunch_peak:
        price *= 1.12  # ~12% surge
    if ctx.is_dinner_peak:
        price *= 1.18  # ~18% surge

    # weekend behavior
    if ctx.is_weekend:
        price *= 1.07

    # festival / events – कभी‑कभी high, कभी offers
    if ctx.is_festival:
        # 50% cases में surge, 50% में heavy discount
        if hash(dish + location) % 2 == 0:
            price *= 1.20
        else:
            price *= 0.85

    # dish based adjustment (spicy / premium / veg)
    dish_lower = dish.lower()
    if "paneer" in dish_lower or "biryani" in dish_lower or "pizza" in dish_lower:
        price *= 1.05
    if "salad" in dish_lower or "diet" in dish_lower or "healthy" in dish_lower:
        price *= 0.92

    # location sensitivity (high‑rent areas etc – सिर्फ hashed pattern)
    loc_hash = abs(hash(location)) % 100
    if loc_hash > 70:
        price *= 1.08
    elif loc_hash < 25:
        price *= 0.95

    # नॉइज़ / variability – peak समय में volatility ज़्यादा
    base_vol = 6.0
    if ctx.is_lunch_peak or ctx.is_dinner_peak or ctx.is_weekend:
        base_vol = 10.0

    return price, base_vol


def _generate_history_and_forecast(
    dish: str, location: str, base_price: float, history_hours: int = 24 * 7
) -> Tuple[List[PredictedPoint], List[PredictedPoint]]:
    """
    एक pseudo‑ARIMA / seasonality aware मॉडल:
    - 7 दिन का synthetic history generate
    - उसी behavior को आगे 24 घंटे project करता है

    Future में आप यहाँ पर असली ARIMA / Prophet / LSTM plug कर सकते हैं –
    interface वही रहेगा।
    """
    random.seed(f"{dish}-{location}-{base_price}")

    now = datetime.now().replace(minute=0, second=0, microsecond=0)

    history: List[PredictedPoint] = []

    # history create करें – backwards
    for h in range(history_hours, 0, -1):
        t = now - timedelta(hours=h)
        ctx = _build_context(t)
        mean_price, std = _apply_feature_effects(base_price, ctx, dish, location)

        # gaussian noise
        noise = random.gauss(0, std)
        price = max(60.0, mean_price + noise)

        # 95% confidence approx: ±1.3*std
        lower = max(40.0, price - 1.3 * std)
        upper = price + 1.3 * std

        history.append(
            PredictedPoint(
                time=t.strftime("%d-%m %H:%M"),
                price=round(price, 2),
                lower=round(lower, 2),
                upper=round(upper, 2),
            )
        )

    # अब अगला 24‑घंटा forecast – last historical पॉइंट से continuation
    forecast: List[PredictedPoint] = []
    last_price = history[-1].price
    for step in range(1, 25):
        t = now + timedelta(hours=step)
        ctx = _build_context(t)
        mean_price, std = _apply_feature_effects(base_price, ctx, dish, location)

        # AR(1)‑जैसा behavior: पिछले price से smooth transition
        alpha = 0.55
        target = mean_price
        drift = alpha * (target - last_price)

        noise = random.gauss(0, std * 0.6)
        price = max(60.0, last_price + drift + noise)

        lower = max(40.0, price - 1.1 * std)
        upper = price + 1.1 * std

        point = PredictedPoint(
            time=t.strftime("%H:%M"),
            price=round(price, 2),
            lower=round(lower, 2),
            upper=round(upper, 2),
        )
        forecast.append(point)
        last_price = price

    return history, forecast


def predict_price_series(dish: str, location: str, base_price: float) -> dict:
    """
    Advanced heuristic मॉडल (feature‑rich synthetic):

    - multiple features: time‑of‑day, weekend, festival windows,
      dish category, location sensitivity
    - pseudo ARIMA‑style temporal smoothing
    - confidence band (lower / upper) for हर टाइमस्टेप

    Output format backend / frontend के लिए stable रखा गया है।
    """
    history, forecast = _generate_history_and_forecast(dish, location, base_price)

    min_point = min(forecast, key=lambda p: p.price)
    max_point = max(forecast, key=lambda p: p.price)

    summary = (
        f"अगले 24 घंटों में अनुमानित न्यूनतम कीमत लगभग ₹{min_point.price} "
        f"{min_point.time} के आसपास और अधिकतम ₹{max_point.price} रहने की संभावना है।"
    )

    # peak hours detection – वह window जहाँ average price ज्यादा हो
    def _hour_bucket(p: PredictedPoint) -> int:
        # time string 'HH:MM'
        return int(p.time.split(":")[0])

    buckets = {}
    for p in forecast:
        h = _hour_bucket(p)
        buckets.setdefault(h, []).append(p.price)

    best_hours = sorted(
        buckets.items(), key=lambda kv: sum(kv[1]) / len(kv[1])
    )[:2]  # lowest avg price
    worst_hours = sorted(
        buckets.items(), key=lambda kv: sum(kv[1]) / len(kv[1]), reverse=True
    )[:2]

    def _format_range(pairs) -> str:
        hours = sorted(h for h, _ in pairs)
        if not hours:
            return "–"
        start = hours[0]
        end = hours[-1] + 1
        return f"{start}:00–{end}:00"

    cheap_window = _format_range(best_hours)
    expensive_window = _format_range(worst_hours)

    model_used = (
        "Feature‑rich pseudo ARIMA (time‑of‑day, weekend, festival, "
        "dish & location signals)"
    )

    # simple synthetic "accuracy" – जितनी volatility कम, उतनी ज़्यादा accuracy
    prices = [p.price for p in history[-24:]]
    avg = sum(prices) / len(prices)
    var = sum((x - avg) ** 2 for x in prices) / max(1, len(prices) - 1)
    volatility = math.sqrt(var)
    accuracy_score = max(65.0, 95.0 - volatility)  # 65–95% के बीच

    return {
        "timeline": [p.__dict__ for p in forecast],
        "summary": summary,
        "model_used": model_used,
        "peak_hours": expensive_window,
        "cheap_hours": cheap_window,
        "accuracy": f"{accuracy_score:.1f}% (synthetic)",
        "history_hours": [p.__dict__ for p in history[-24:]],
    }


