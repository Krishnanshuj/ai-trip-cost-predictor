import streamlit as st
import pandas as pd
import joblib
from datetime import date, timedelta

from pricing_apis import (
    get_flight_price,
    get_hotel_price,
    get_destination_context,
    get_transit_summary,
)


@st.cache_resource
def load_model():
    return joblib.load("trip_cost_model.pkl")


model = load_model()


st.set_page_config(
    page_title="AI Trip Cost Predictor",
    page_icon="✈️",
    layout="centered",
)

st.title("✈️ AI Trip Cost Predictor & Analyzer")
st.write(
    "Get a **realistic estimate** of your trip cost using **live transport & hotel data**, "
    "plus **destination context** (food, local travel, activities & hidden gems)."
)


st.sidebar.header("Plan Your Trip")

origin = st.sidebar.selectbox("Origin City", ["Delhi", "Mumbai", "Bangalore"])
destination = st.sidebar.selectbox(
    "Destination", ["Goa", "Manali", "Jaipur", "Bangkok"]
)

transport_mode_display = st.sidebar.selectbox(
    "Primary Transport Mode",
    ["Flight", "Train", "Bus"],
)
transport_mode = transport_mode_display.lower()

today = date.today()
start_date = st.sidebar.date_input(
    "Start Date", today + timedelta(days=10), min_value=today
)
end_date = st.sidebar.date_input(
    "End Date", today + timedelta(days=14), min_value=start_date
)

num_travelers = st.sidebar.number_input(
    "Number of Travelers", min_value=1, max_value=10, value=2, step=1
)

season = st.sidebar.selectbox("Season", ["peak", "off_peak"])

accommodation_type = st.sidebar.selectbox(
    "Accommodation Type",
    ["hostel", "budget_hotel", "mid_hotel", "luxury_hotel"],
)

activity_level = st.sidebar.selectbox("Activity Level", ["low", "medium", "high"])

daily_meal_style = st.sidebar.selectbox(
    "Meal Style", ["street_food", "mix", "restaurant"]
)

predict_btn = st.sidebar.button("🔮 Predict Trip Cost")


def pick(items, index, default=None):
    if not items:
        return default
    return items[index % len(items)]



if predict_btn:
    trip_duration_days = (end_date - start_date).days
    if trip_duration_days <= 0:
        st.error("❌ End date must be AFTER start date.")
        st.stop()

    start_str = start_date.isoformat()
    end_str = end_date.isoformat()

    with st.spinner("Fetching live data and calculating cost..."):

        
        base_transport_cost = None
        transit_info = None

        if transport_mode == "flight":
            flight_price_per_person = get_flight_price(origin, destination, start_str, end_str)
            if flight_price_per_person is None:
                st.error("❌ Could not fetch flight price. Try different dates.")
                st.stop()

            if not (500 <= flight_price_per_person <= 200000):
                st.warning("Flight API returned suspicious price. Using fallback estimate.")
                if destination in ["Goa", "Jaipur", "Manali"]:
                    flight_price_per_person = 6000
                else:
                    flight_price_per_person = 15000

            base_transport_cost = float(flight_price_per_person * num_travelers)

           
            transit_info = get_transit_summary(origin, destination)

        else:
           
            transit_info = get_transit_summary(origin, destination)
            if transit_info is None:
                st.error("❌ Could not fetch transit info for this route. Try Flight or different route.")
                st.stop()

            if transport_mode == "bus":
                per_person = transit_info.get("bus_fare_est")
            else:
                per_person = transit_info.get("train_fare_est")

            if per_person is None:
                st.error("❌ Could not estimate transit fare. Try Flight mode.")
                st.stop()

            base_transport_cost = float(per_person * num_travelers)

        base_flight_cost = base_transport_cost  

       
        hotel_price_per_night = get_hotel_price(destination, start_str, end_str)

        default_hotel_by_type = {
            "hostel": 1000,
            "budget_hotel": 2200,
            "mid_hotel": 4000,
            "luxury_hotel": 9000,
        }

        if hotel_price_per_night is None or not (300 <= hotel_price_per_night <= 30000):
            hotel_price_per_night = default_hotel_by_type[accommodation_type]

        base_hotel_per_night = float(hotel_price_per_night)

        
        context = get_destination_context(destination)

        
        food_spots = context.get("top_food_spots", []) 
        activities = context.get("top_activities", [])
        hidden_gems = context.get("hidden_gems", [])

        avg_meal_cost = context.get("avg_meal_cost_per_person", 350)
        local_travel_per_day = context.get("local_travel_cost_per_day", 500)

        meals_per_day = 2.5
        food_cost = float(avg_meal_cost * meals_per_day * trip_duration_days * num_travelers)
        local_travel_total = float(local_travel_per_day * trip_duration_days)

       
        input_df = pd.DataFrame({
            "origin": [origin],
            "destination": [destination],
            "trip_duration_days": [trip_duration_days],
            "num_travelers": [num_travelers],
            "season": [season],
            "accommodation_type": [accommodation_type],
            "activity_level": [activity_level],
            "daily_meal_style": [daily_meal_style],
            "base_flight_cost": [base_flight_cost],
            "base_hotel_per_night": [base_hotel_per_night],
        })

        raw_pred = float(model.predict(input_df)[0])

       
        rule_base_cost = (
            base_transport_cost
            + (base_hotel_per_night * trip_duration_days)
            + food_cost
            + local_travel_total
        )

        if rule_base_cost <= 0:
            safe_pred = raw_pred
        else:
            ratio = raw_pred / rule_base_cost
            if 0.5 <= ratio <= 2.0:
                safe_pred = 0.5 * raw_pred + 0.5 * rule_base_cost
            else:
                safe_pred = rule_base_cost * 1.2

        min_total = rule_base_cost * 0.9
        max_total = rule_base_cost * 1.8
        total_cost = max(min(safe_pred, max_total), min_total)

        transport_cost = base_transport_cost
        stay_cost = float(base_hotel_per_night * trip_duration_days)
        activity_cost = float(0.15 * total_cost)
        hidden_cost = float(
            total_cost - (transport_cost + stay_cost + food_cost + local_travel_total + activity_cost)
        )
        if hidden_cost < 0:
            hidden_cost = 0.0

   
    st.subheader("Trip Summary")
    st.write(f"**{origin} → {destination}**")
    st.write(f"**Transport:** {transport_mode_display}")
    st.write(f"**Duration:** {trip_duration_days} days")
    st.write(f"**Travelers:** {num_travelers}")
    st.write(f"**Dates:** {start_str} → {end_str}")

    st.subheader("💰 Estimated Total Trip Cost")
    st.markdown(f"## ₹ **{total_cost:,.2f}**")

    
    st.subheader("Cost Breakdown")
    if transport_mode == "flight":
        transport_label = "Flights (all travelers)"
    elif transport_mode == "bus":
        transport_label = "Bus (all travelers)"
    else:
        transport_label = "Train (all travelers)"

    breakdown_df = pd.DataFrame({
        "Component": [
            transport_label,
            "Stay (all nights)",
            "Food (estimated)",
            "Local Travel",
            "Activities (estimated)",
            "Hidden / Misc",
        ],
        "Cost (₹)": [
            float(transport_cost),
            float(stay_cost),
            float(food_cost),
            float(local_travel_total),
            float(activity_cost),
            float(hidden_cost),
        ],
    })
    st.table(breakdown_df)

   
    st.subheader("🍽️ Must-try Food Places ")
    if not food_spots:
        st.write("No live food recommendations found.")
    else:
        for idx, place in enumerate(food_spots[:5], start=1):
            name = place.get("name", f"Food Place {idx}")
            rating = place.get("rating")
            address = place.get("address")
            line = f"**{name}**"
            if rating:
                line += f" — ⭐ {rating}"
            st.markdown(line)
            if address:
                st.caption(address)
            st.write("---")

   
    st.subheader("🎡 Recommended Activities / Attractions ")
    if not activities:
        st.write("No live activity recommendations found.")
    else:
        for idx, act in enumerate(activities[:5], start=1):
            name = act.get("name", f"Activity {idx}")
            rating = act.get("rating")
            address = act.get("address")
            line = f"**{name}**"
            if rating:
                line += f" — ⭐ {rating}"
            st.markdown(line)
            if address:
                st.caption(address)
            st.write("---")

    
    st.subheader("🌿 Hidden Gems ")
    if not hidden_gems:
        st.write("No hidden spots found for this destination.")
    else:
        for idx, spot in enumerate(hidden_gems[:5], start=1):
            name = spot.get("name", f"Hidden {idx}")
            rating = spot.get("rating")
            address = spot.get("address")
            line = f"**{name}**"
            if rating:
                line += f" — ⭐ {rating}"
            st.markdown(line)
            if address:
                st.caption(address)
            st.write("---")

   
    st.subheader("📅 Suggested Day-by-Day Itinerary")
    st.write(
        "Generated itinerary (morning / afternoon / evening) using top activities, food spots and hidden gems."
    )

   
    food_pool = food_spots[:5] if food_spots else []
    act_pool = activities[:5] if activities else []
    hidden_pool = hidden_gems if hidden_gems else []

    
    if not food_pool:
        food_pool = [{"name": "Local restaurant", "address": ""}] * 5
    if not act_pool:
        act_pool = [{"name": "Explore local area", "address": ""}] * 5
    if not hidden_pool:
        hidden_pool = [{"name": "Relax at a scenic spot", "address": ""}] * 5

    for day in range(trip_duration_days):
        day_date = (start_date + timedelta(days=day)).isoformat()
        st.markdown(f"### Day {day+1} — {day_date}")

       
        morning_activity = pick(act_pool, day * 2, {"name": "Sightseeing"})
        morning_food = pick(food_pool, day * 1, {"name": "Breakfast spot"})
        st.markdown(f"**Morning:** {morning_activity.get('name')} — Start early to avoid crowds.")
        if morning_food.get("name"):
            st.markdown(f"_Breakfast / snack suggestion:_ **{morning_food.get('name')}**")
            if morning_food.get("address"):
                st.caption(morning_food.get("address"))

      
        afternoon_hidden = pick(hidden_pool, day, {"name": "Local hidden spot"})
        afternoon_food = pick(food_pool, day + 1, {"name": "Lunch spot"})
        st.markdown(f"**Afternoon:** Visit **{afternoon_hidden.get('name')}** — great for photos & calm time.")
        if afternoon_food.get("name"):
            st.markdown(f"_Lunch suggestion:_ **{afternoon_food.get('name')}**")
            if afternoon_food.get("address"):
                st.caption(afternoon_food.get("address"))

       
        evening_activity = pick(act_pool, day * 2 + 1, {"name": "Evening activity"})
        evening_food = pick(food_pool, day + 2, {"name": "Dinner spot"})
        st.markdown(f"**Evening:** {evening_activity.get('name')} — perfect to unwind.")
        if evening_food.get("name"):
            st.markdown(f"_Dinner suggestion:_ **{evening_food.get('name')}**")
            if evening_food.get("address"):
                st.caption(evening_food.get("address"))

       
        
        st.write("---")

    st.success("Itinerary generated — tweak the plan by changing activity level or trip length.")
