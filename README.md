# Nexus Analytics: Predictive AI Railway Routing Engine

🚀 **Live Demo:** [https://nexus-ai-routing.onrender.com](https://nexus-ai-routing.onrender.com)

Nexus is a visionary, AI-driven railway routing engine designed to solve the critical problem of Waitlisted train tickets in India. It autonomously finds multi-hop and nearby-station fallback routes that guarantee a confirmed ticket, using advanced graph algorithms and geospatial mathematics.

## 🧠 Core Architecture & Technical Challenges Overcome

### 1. Geospatial Geofencing (The "Graph Explosion" Problem)
- **Challenge:** When performing graph traversal across 10,000+ transit nodes, the algorithm would occasionally suggest geographically nonsensical detours (e.g., routing from Mumbai to Delhi via Chennai) simply because a train connection existed.
- **Solution:** Implemented the **Haversine Formula** to mathematically calculate the physical distance between stations using GPS coordinates. The algorithm actively "geofences" the search, instantly pruning any multi-hop detour that exceeds the direct physical flight distance by more than 30%.

### 2. O(1) Payload Deduplication (The "Cab to Nearby Station" Hack)
- **Challenge:** If a direct train is full, the engine scans all stations within a 75km radius for alternative confirmed trains. However, a single train might stop at multiple local stations, causing the UI to spam duplicate "Cab to Station" suggestions.
- **Solution:** Engineered a deduplication layer in the Django backend. Before JSON serialization, it aggregates routes by Train ID and retains only the geographically closest station in **O(1) time**, ensuring a clean, intelligent frontend render.

### 3. AI Cumulative Risk Engine
- **Feature:** Evaluates the historical delay data of trains to calculate connection safety. If Train A is historically 45 minutes late, the buffer time for Train B dynamically shrinks. 
- **Outcome:** Tight connections receive a high "Risk Factor %". If the buffer drops below a 30-minute safety threshold, the route is safely discarded.

## 🛠️ Tech Stack
- **Backend:** Python, Django, Django REST Framework
- **Algorithms:** Graph Traversal (BFS/A*), Haversine Geospatial Filtering, Cumulative Delay Risk Analysis
- **Frontend:** HTML5, Tailwind CSS, Vanilla JS
- **Database:** Simulated 15-Day Rolling IRCTC Availability DB (5,200+ trains)

## ⚙️ How to Run Locally
1. Activate Virtual Environment: `source venv/bin/activate`
2. Install Dependencies: `pip install -r requirements.txt`
3. Run Server: `python manage.py runserver`
4. Visit `http://127.0.0.1:8000/`
