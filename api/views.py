from django.shortcuts import render
from rest_framework.decorators import api_view
from rest_framework.response import Response
from datetime import datetime

from ultimate_router import find_ultimate_routes, load_stations, load_ai_database, load_tickets_database
from route_optimizer import build_graph, load_data

print("Loading 10,000+ Trains into Django Memory...")
schedules = load_data('schedules.json')
stations = load_stations()
graph = build_graph(schedules)
ai_db = load_ai_database()
tickets_db = load_tickets_database()
print("Database Ready to take orders!")

def home_page(request):
    return render(request, 'index.html')

@api_view(['GET'])
def search_routes(request):
    src = request.GET.get('source', 'LTT')
    dst = request.GET.get('destination', 'NDLS')
    
    # Default to today if no date provided
    date_str = request.GET.get('date')
    if not date_str:
        date_str = datetime.now().strftime("%Y-%m-%d")
        
    routes = find_ultimate_routes(graph, stations, ai_db, tickets_db, src, dst, date_str)
    
    return Response({
        "status": "success",
        "total_found": len(routes),
        "source": src,
        "destination": dst,
        "date": date_str,
        "top_5_routes": routes[:5]
    })
