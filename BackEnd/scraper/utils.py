import os
import random
from typing import Dict, List

import requests
from bs4 import BeautifulSoup


def _build_search_urls(dish: str, location: str) -> Dict[str, str]:
    query = f"{dish} {location}".strip().replace(" ", "%20")
    return {
        "Zomato": f"https://www.zomato.com/search?dishv2_id=0&q={query}",
        "Swiggy": f"https://www.swiggy.com/search?q={query}",
    }


def _try_scrape_platform_price(name: str, url: str) -> float | None:
    """
    Lightweight HTML scraping (best-effort).
    NOTE: Zomato/Swiggy heavy JS + anti-bot यूज़ करते हैं, इसलिए
    ये हमेशा काम नहीं करेगा; production के लिए Selenium/Playwright चाहिए।
    """
    try:
        headers = {
            "User-Agent": (
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 (KHTML, like Gecko) "
                "Chrome/124.0 Safari/537.36"
            )
        }
        resp = requests.get(url, headers=headers, timeout=5)
        if resp.status_code != 200:
            return None
        soup = BeautifulSoup(resp.text, "html.parser")

        # यह selector placeholder है; आपको असली HTML inspect करके adjust करना होगा
        text_candidates = soup.find_all(text=True)
        prices: List[float] = []
        for t in text_candidates:
            s = t.strip().replace(",", "")
            if s.startswith("₹"):
                s = s.replace("₹", "")
            if s.isdigit():
                v = int(s)
                if 50 <= v <= 2000:
                    prices.append(float(v))
        if not prices:
            return None
        return float(sorted(prices)[0])
    except Exception:
        return None


def mock_scrape_prices(dish: str, location: str) -> Dict[str, List[dict]]:
    """
    अगर ENV `USE_REAL_SCRAPE=1` है तो पहले Zomato/Swiggy से
    real HTML scrape करने की कोशिश करेगा, वरना deterministic mock data देगा।
    """
    use_real = os.environ.get("USE_REAL_SCRAPE") == "1"

    base_price = None
    zomato_price = None
    swiggy_price = None

    if use_real:
        urls = _build_search_urls(dish, location)
        zomato_price = _try_scrape_platform_price("Zomato", urls["Zomato"])
        swiggy_price = _try_scrape_platform_price("Swiggy", urls["Swiggy"])

    # fallback या pure mock
    if zomato_price is None or swiggy_price is None:
        random.seed(f"{dish}-{location}")
        base_price = random.randint(150, 300)
        zomato_price = zomato_price or (base_price + random.randint(-10, 20))
        swiggy_price = swiggy_price or (base_price + random.randint(-20, 25))
    else:
        base_price = int((zomato_price + swiggy_price) / 2)

    def make_platform(name: str, price: float) -> dict:
        delivery = random.randint(20, 45)
        platform_fee = random.randint(5, 15)
        taxes = int(price * 0.05)
        total = int(price) + delivery + platform_fee + taxes
        distance = round(random.uniform(0.5, 4.0), 1)
        return {
            "name": name,
            "restaurant_name": f"{dish} Hub {name}",
            "base_price": int(price),
            "delivery_fee": delivery,
            "platform_fee": platform_fee,
            "taxes": taxes,
            "total_price": total,
            "distance_km": distance,
        }

    platforms = [
        make_platform("Zomato", zomato_price),
        make_platform("Swiggy", swiggy_price),
    ]
    cheapest = min(platforms, key=lambda x: x["total_price"])
    second = max(platforms, key=lambda x: x["total_price"])

    return {
        "dish": dish,
        "location": location,
        "platforms": platforms,
        "cheapest_platform": cheapest["name"],
        "savings": second["total_price"] - cheapest["total_price"],
        "base_price_for_prediction": cheapest["base_price"],
        "savings_aggregate": second["total_price"] - cheapest["total_price"],
    }

