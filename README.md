✈️ AI Trip Cost Predictor & Analyzer

Real-time travel budgeting using Machine Learning + Live APIs + Streamlit

The AI Trip Cost Predictor & Analyzer is an intelligent travel-planning tool that predicts the total cost of a trip using real-time flight/hotel data, local food/activity insights, destination context, and a machine learning model trained on generated real-world pricing patterns.

It provides:

✔️ Live Flight, Bus, Train, and Hotel pricing using SerpAPI

✔️ Top local foods, must-try spots, and activities

✔️ Hidden gems & offbeat recommendations

✔️ Machine learning–powered total trip cost prediction (XGBoost)

✔️ Smart rule-based fallback system to avoid unrealistic prices

✔️ Automatic day-by-day itinerary generation

✔️ Interactive dashboard built using Streamlit

✔️ Works for multiple transport modes (Flight / Bus / Train)

🚀 Features
🔵 1. Real-time Price Fetching

Uses SerpAPI to fetch:

✈️ Flight prices

🏨 Hotel prices

🍛 Street food & restaurants

🎡 Attractions & activities

🗺️ Hidden gems

🚍 Bus / 🚆 Train fare approximations

🟠 2. AI Trip Cost Prediction

A trained XGBoost regression model predicts the final cost using features like:

Origin & Destination

Stay duration

Travelers

Accommodation type

Activity level

Meal style

Real-time base flight/hotel cost

🟢 3. Rule-based Safety Layer

Prevents impossible outputs (e.g., 10 trillion INR).

Defines realistic min/max bounds

Blends ML prediction with rule-based baseline

Guarantees believable pricing

🟣 4. Beautiful Streamlit Dashboard

The UI includes:

City + date selection

Transport mode selection

Hotel type, activity level, meal preferences

Live cost breakdown table

5 food recommendations

5 activities

Hidden gems

Auto-generated day-by-day itinerary with morning/afternoon/evening plans

🧠 Machine Learning Model
Model Used: XGBoost Regressor
Training Data: Real + synthetic hybrid using live API data

Trained on fields:

origin  
destination  
trip_duration_days  
num_travelers  
season  
accommodation_type  
activity_level  
daily_meal_style  
base_flight_cost  
base_hotel_per_night  


Output:

total_cost


Model file generated:

trip_cost_model.pkl

🗂️ Project Structure
AI Trip Cost Predictor and Analyzer/
│
├── streamlit_app.py               # Main dashboard
├── pricing_apis.py                # API functions (flights, hotels, food, activities)
├── generate_trip_data.py          # Collects real trip data for training
├── train_model.py                 # ML model training script
├── trip_data.csv                  # Generated dataset
├── trip_cost_model.pkl            # Trained ML model
├── requirements.txt               # Python dependencies
├── .gitignore
└── README.md

🔧 Installation
1. Clone the repository
git clone https://github.com/<your-username>/ai-trip-cost-predictor.git
cd ai-trip-cost-predictor

2. Create a virtual environment
python -m venv .venv


Activate:

Windows

.venv\Scripts\activate


Mac / Linux

source .venv/bin/activate

3. Install dependencies
pip install -r requirements.txt

🔑 Environment Variables

Create a .env file:

SERPAPI_KEY=your_api_key_here


Make sure .env is ignored via .gitignore.

▶️ Run the Project
Start Streamlit app
streamlit run streamlit_app.py


App will open at:

http://localhost:8501

🗺️ How Trip Cost Is Calculated
Component	Source
Flights	SerpAPI (Google Flights)
Hotel pricing	SerpAPI (Google Hotels)
Food cost	Google Maps price level
Local travel	Destination-based heuristics
Activities	Google Maps live activity data
Hidden cost	10–20% buffer
ML Cost	XGBoost regression
🗓️ Auto-Generated Itinerary

For every day, the app generates:

☀️ Morning: Activity + breakfast suggestion

🌤️ Afternoon: Hidden gem + lunch

🌙 Evening: Activity + dinner

💡 Extra travel tips

Example:

Day 1:
Morning — Basilica of Bom Jesus  
Afternoon — Miramar Beach (hidden gem)  
Evening — Dona Paula Sunset Point  
Meals — Local street food picks added

🔮 Future Enhancements

Multi-city trip planning

Weather-aware itinerary

Google Maps travel-time integration

Budget vs luxury modes

Export itinerary as PDF

Add booking links for flights & hotels

🤝 Contributing

Pull requests are welcome!
For major changes, please open an issue first to discuss what you would like to change.

⭐ Show Your Support

If you like this project:

➡️ Star the repo ⭐ on GitHub
➡️ Share it with friends
➡️ Use it in your portfolio!

📬 Contact

Developer: Krishnanshu Jaiswal
For help integrating ML or APIs, raise a GitHub issue or message me.
