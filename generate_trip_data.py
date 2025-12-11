import pandas as pd
import random
from datetime import date, timedelta
import time

from pricing_apis import get_flight_price, get_hotel_price

origins = ["Delhi", "Mumbai", "Bangalore"]
destinations = ["Goa", "Manali", "Jaipur", "Bangkok"]
seasons = ["peak", "off_peak"]
accommodation_types = ["hostel", "budget_hotel", "mid_hotel", "luxury_hotel"]
activity_levels = ["low", "medium", "high"]
meal_styles = ["street_food", "mix", "restaurant"]


def estimate_total_cost(flight, hotel_per_night, trip_days,
                        meal_style, activity_level, num_travelers):
    stay_cost = hotel_per_night * trip_days

    if meal_style == "street_food":
        food = 300 * trip_days * num_travelers
    elif meal_style == "mix":
        food = 600 * trip_days * num_travelers
    else:
        food = 1200 * trip_days * num_travelers

    if activity_level == "low":
        activities = 300 * trip_days * num_travelers
    elif activity_level == "medium":
        activities = 700 * trip_days * num_travelers
    else:
        activities = 1500 * trip_days * num_travelers

    hidden = int(0.10 * (flight + stay_cost + food + activities))
    return flight + stay_cost + food + activities + hidden


def main():
    rows = []

    today = date.today()
    start_date = today + timedelta(days=7)

    samples_to_generate = 20

    
    default_hotel_by_type = {
        "hostel": 1000,
        "budget_hotel": 2200,
        "mid_hotel": 4000,
        "luxury_hotel": 9000,
    }

    for i in range(samples_to_generate):
        origin = random.choice(origins)
        destination = random.choice(destinations)
        if origin == destination:
            continue

        trip_days = random.randint(3, 7)
        num_travelers = random.randint(1, 3)
        season = random.choice(seasons)
        acc_type = random.choice(accommodation_types)
        activity = random.choice(activity_levels)
        meals = random.choice(meal_styles)

        depart = start_date + timedelta(days=random.randint(0, 40))
        return_d = depart + timedelta(days=trip_days)

        depart_str = depart.isoformat()
        return_str = return_d.isoformat()

        print(f"\n[{i+1}/{samples_to_generate}] {origin} → {destination}, {depart_str}–{return_str}")

        
        flight_price_per_person = get_flight_price(origin, destination, depart_str, return_str)
        if flight_price_per_person is None:
            print("  Skipping: flight price not available")
            time.sleep(1)
            continue

       
        if not (500 <= flight_price_per_person <= 200000):
            print(f"  Skipping: suspicious flight price {flight_price_per_person}")
            time.sleep(1)
            continue

        
        hotel_price_per_night = get_hotel_price(destination, depart_str, return_str)

        if hotel_price_per_night is None:
            print("  Hotel price missing, using rule-based estimate")
            hotel_price_per_night = default_hotel_by_type[acc_type]
        elif not (300 <= hotel_price_per_night <= 30000):
            print(f"  Hotel price suspicious ({hotel_price_per_night}), using rule-based estimate")
            hotel_price_per_night = default_hotel_by_type[acc_type]

        base_flight_cost = flight_price_per_person * num_travelers

        total_cost = estimate_total_cost(
            base_flight_cost,
            hotel_price_per_night,
            trip_days,
            meals,
            activity,
            num_travelers,
        )

        rows.append([
            origin, destination, trip_days, num_travelers, season,
            acc_type, activity, meals, base_flight_cost,
            hotel_price_per_night, total_cost
        ])

        time.sleep(1)

    df = pd.DataFrame(rows, columns=[
        "origin", "destination", "trip_duration_days", "num_travelers", "season",
        "accommodation_type", "activity_level", "daily_meal_style",
        "base_flight_cost", "base_hotel_per_night", "total_cost"
    ])

    df.to_csv("trip_data.csv", index=False)
    print("\nSaved", len(df), "rows to trip_data.csv")


if __name__ == "__main__":
    main()
