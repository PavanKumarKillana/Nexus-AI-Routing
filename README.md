# Nexus Analytics: Predictive Railway Routing Engine

Nexus is a visionary, AI-driven railway routing engine built as a final-year B.Tech project. It solves the critical problem of Waitlisted train tickets in India by autonomously finding multi-hop and nearby-station fallback routes that guarantee a confirmed ticket.

## Core Features
1. **Intelligent 3-Phase Routing Fallback:**
   - **Phase 1 (True Direct):** Prioritizes direct trains with confirmed tickets.
   - **Phase 1.5 (Nearby Station Hack):** Scans all stations within a 75km radius. If a confirmed train is available from a neighboring city, it recommends a "Cab to Station" route, dynamically deduplicating identical trains to only show the closest optimal hub.
   - **Phase 2 (Multi-Hop):** Constructs an optimal 2-leg journey through a hub station, strictly ensuring both legs are confirmed.
2. **AI Cumulative Risk Factor:**
   - Evaluates the historical delay data of trains to calculate connection safety. If Train A is historically 45 minutes late, the buffer time for Train B dynamically shrinks. Tight connections receive a high "Risk Factor %".
3. **Geospatial Heuristics (Haversine Formula):**
   - Eliminates mathematically impractical routes. A detour cannot exceed 30% of the direct flight distance.
4. **Django REST API & Visionary UI:**
   - Modern, glassmorphism dashboard powered by Tailwind CSS.

## Tech Stack
- **Backend:** Python, Django, Django REST Framework
- **Algorithms:** Graph Traversal, Haversine Geospatial Filtering, Cumulative Delay Risk Analysis
- **Frontend:** HTML5, Tailwind CSS, Vanilla JS
- **Data:** Simulated 15-Day Rolling IRCTC Availability Database (5,200+ trains)

## How to Run
1. Activate Virtual Environment: `source venv/bin/activate`
2. Install Dependencies: `pip install -r requirements.txt`
3. Run Server: `python manage.py runserver`
4. Visit `http://127.0.0.1:8000/`
