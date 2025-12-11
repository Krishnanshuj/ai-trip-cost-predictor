import requests

SERPAPI_KEY = "Serp-Api"

BASE_URL = "https://serpapi.com/search"

AIRPORT_CODES = {
    "Delhi": "DEL",
    "Mumbai": "BOM",
    "Bangalore": "BLR",
    "Goa": "GOI",
    "Manali": "KUU", 
    "Jaipur": "JAI",
    "Bangkok": "BKK",
}


def _clean_price(price_str):
    """Convert '₹9,421' or '$123' → 9421 / 123"""
    if not price_str:
        return None
    digits = "".join(ch for ch in str(price_str) if ch.isdigit())
    return int(digits) if digits else None


def get_flight_price(origin_city, destination_city, depart_date,
                     return_date=None, currency="INR"):
    """
    Uses Google Flights via SerpAPI to get approx round-trip price per person.
    """
    origin = AIRPORT_CODES.get(origin_city, origin_city)
    destination = AIRPORT_CODES.get(destination_city, destination_city)

    params = {
        "engine": "google_flights",
        "departure_id": origin,
        "arrival_id": destination,
        "outbound_date": depart_date,
        "currency": currency,
        "api_key": SERPAPI_KEY,
    }
    if return_date:
        params["return_date"] = return_date

    resp = requests.get(BASE_URL, params=params, timeout=30)
    data = resp.json()

    print("Flight API response:", data)

    try:
        if "best_flights" in data and data["best_flights"]:
            price_str = data["best_flights"][0].get("price")
        elif "other_flights" in data and data["other_flights"]:
            price_str = data["other_flights"][0].get("price")
        else:
            price_str = data.get("price")
        return _clean_price(price_str)
    except Exception:
        return None


def get_hotel_price(destination_city, checkin_date, checkout_date,
                    currency="INR"):
    """
    Uses Google Hotels via SerpAPI to estimate avg price per night.
    """
    params = {
        "engine": "google_hotels",
        "q": f"hotels in {destination_city}",
        "check_in_date": checkin_date,
        "check_out_date": checkout_date,
        "currency": currency,
        "api_key": SERPAPI_KEY,
    }

    resp = requests.get(BASE_URL, params=params, timeout=30)
    data = resp.json()

    print("Hotel API response:", data)

    prices = []
    for prop in (data.get("properties") or [])[:10]:
        price_str = (
            prop.get("rate_per_night")
            or prop.get("price")
            or prop.get("total_rate")
        )
        price = _clean_price(price_str)
        if price:
            prices.append(price)

    if not prices:
        return None

    return int(sum(prices) / len(prices))


def _clean_price_level(level):
    if level is None:
        return 2
    try:
        return int(level)
    except Exception:
        return 2


def get_destination_context(destination_city, currency="INR"):
    """
    Uses Google Maps via SerpAPI to estimate:
    - avg_meal_cost_per_person
    - local_travel_cost_per_day
    - top food spots
    - top activities
    - hidden_gems (offbeat places)
    """

   
    params_food = {
        "engine": "google_maps",
        "type": "search",
        "q": f"street food in {destination_city}",
        "api_key": SERPAPI_KEY,
    }
    resp_food = requests.get(BASE_URL, params=params_food, timeout=30)
    data_food = resp_food.json()

    food_results = data_food.get("local_results", []) or data_food.get("local_results_v2", [])
    price_levels = []
    food_spots = []

    for place in food_results[:10]:
        numeric_level = place.get("price_level_number")
        if numeric_level is not None:
            price_levels.append(_clean_price_level(numeric_level))

        food_spots.append({
            "name": place.get("title"),
            "rating": place.get("rating"),
            "reviews": place.get("reviews"),
            "address": place.get("address"),
        })

    if price_levels:
        avg_price_level = sum(price_levels) / len(price_levels)
    else:
        avg_price_level = 2

    if currency == "INR":
        if avg_price_level <= 1.5:
            avg_meal_cost = 150
        elif avg_price_level <= 2.5:
            avg_meal_cost = 350
        elif avg_price_level <= 3.5:
            avg_meal_cost = 700
        else:
            avg_meal_cost = 1200
    else:
        if avg_price_level <= 1.5:
            avg_meal_cost = 5
        elif avg_price_level <= 2.5:
            avg_meal_cost = 10
        elif avg_price_level <= 3.5:
            avg_meal_cost = 20
        else:
            avg_meal_cost = 40

   
    params_act = {
        "engine": "google_maps",
        "type": "search",
        "q": f"things to do in {destination_city}",
        "api_key": SERPAPI_KEY,
    }
    resp_act = requests.get(BASE_URL, params=params_act, timeout=30)
    data_act = resp_act.json()
    act_results = data_act.get("local_results", []) or data_act.get("local_results_v2", [])

    activities = []
    for place in act_results[:10]:
        activities.append({
            "name": place.get("title"),
            "rating": place.get("rating"),
            "reviews": place.get("reviews"),
            "address": place.get("address"),
        })

   
    hidden_spots = []
    try:
        params_hidden = {
            "engine": "google_maps",
            "type": "search",
            "q": f"hidden gems in {destination_city}",
            "api_key": SERPAPI_KEY,
        }
        resp_hidden = requests.get(BASE_URL, params=params_hidden, timeout=30)
        data_hidden = resp_hidden.json()
        hidden_results = (
            data_hidden.get("local_results", [])
            or data_hidden.get("local_results_v2", [])
        )

        for place in hidden_results[:5]:
            hidden_spots.append(
                {
                    "name": place.get("title"),
                    "rating": place.get("rating"),
                    "address": place.get("address"),
                }
            )
    except Exception as e:
        print("Error fetching hidden gems:", e)

   
    if destination_city == "Manali":
        local_travel_cost_per_day = 800
    elif destination_city == "Goa":
        local_travel_cost_per_day = 700
    elif destination_city == "Bangkok":
        local_travel_cost_per_day = 600
    else:
        local_travel_cost_per_day = 500

    return {
        "avg_meal_cost_per_person": avg_meal_cost,
        "local_travel_cost_per_day": local_travel_cost_per_day,
        "top_food_spots": food_spots[:3],
        "top_activities": activities[:3],
        "hidden_gems": hidden_spots,
    }


def get_transit_summary(origin_city, destination_city, currency="INR"):
    """
    Uses SerpAPI Google Maps Directions (transit) to get rough bus/train info.

    Returns:
      {
        "distance_km": float | None,
        "distance_str": str | None,
        "duration_str": str | None,
        "bus_fare_est": int | None,
        "train_fare_est": int | None,
      }
      or None if nothing found.
    """
    params = {
        "engine": "google_maps_directions",
        "start_addr": f"{origin_city}, India",
        "end_addr": f"{destination_city}, India",
        "travel_mode": 3,  
        "hl": "en",
        "gl": "in",
        "api_key": SERPAPI_KEY,
    }

    data = {}
    try:
        resp = requests.get(BASE_URL, params=params, timeout=30)
        data = resp.json()
        print("Transit API response:", data)

        directions = data.get("directions", [])
        if not directions:
            return None

        d0 = directions[0]
        distance_m = d0.get("distance")
        distance_km = distance_m / 1000.0 if isinstance(distance_m, (int, float)) else None

        distance_str = d0.get("formatted_distance")
        duration_str = d0.get("formatted_duration")

        trips = d0.get("trips") or []
        fare_bus = None
        fare_train = None

        if trips:
            trip0 = trips[0]
            fare = trip0.get("fare") or {}
            fare_text = fare.get("text")
            fare_val = _clean_price(fare_text)
            if fare_val:
                fare_bus = fare_val

       
        if distance_km:
            if fare_bus is None:
               
                fare_bus = int(distance_km * 1.5)
           
            fare_train = int(distance_km * 1.0)

        return {
            "distance_km": distance_km,
            "distance_str": distance_str,
            "duration_str": duration_str,
            "bus_fare_est": fare_bus,
            "train_fare_est": fare_train,
        }

    except Exception as e:
        print("Error parsing transit directions:", e, "Raw:", data)
        return None


if __name__ == "__main__":
   
    print("Flight test:", get_flight_price("Delhi", "Goa", "2026-02-10", "2026-02-15"))
    print("Hotel test:", get_hotel_price("Goa", "2026-02-10", "2026-02-15"))
    print("Context test:", get_destination_context("Manali"))
    print("Transit test:", get_transit_summary("Delhi", "Goa"))

