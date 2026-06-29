import json
import math
from datetime import datetime
from route_optimizer import build_graph, load_data

def haversine(lon1, lat1, lon2, lat2):
    R = 6371.0
    lon1, lat1, lon2, lat2 = map(math.radians, [lon1, lat1, lon2, lat2])
    dlon = lon2 - lon1
    dlat = lat2 - lat1
    a = math.sin(dlat/2)**2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlon/2)**2
    c = 2 * math.asin(math.sqrt(a))
    return R * c

def load_stations():
    stations_dict = {}
    with open('stations.json', 'r') as f:
        data = json.load(f)
        for feature in data.get('features', []):
            code = feature['properties'].get('code')
            geometry = feature.get('geometry')
            if code and geometry and geometry['type'] == 'Point':
                coords = geometry['coordinates']
                stations_dict[code] = {"lon": coords[0], "lat": coords[1], "name": feature['properties'].get('name')}
    return stations_dict

def get_time_difference_mins(arr_time_str, dep_time_str):
    arr = datetime.strptime(arr_time_str, "%H:%M:%S")
    dep = datetime.strptime(dep_time_str, "%H:%M:%S")
    diff_mins = (dep - arr).total_seconds() / 60.0
    if diff_mins < 0: diff_mins += (24 * 60)
    return diff_mins

def load_ai_database():
    try:
        with open('mock_train_db.json', 'r') as f:
            return json.load(f)
    except FileNotFoundError:
        return {}

def load_tickets_database():
    try:
        with open('mock_tickets_db.json', 'r') as f:
            return json.load(f)
    except FileNotFoundError:
        return {}

def get_availability(tickets_db, train_no, travel_date):
    if train_no not in tickets_db or travel_date not in tickets_db[train_no]:
        return "WL 100", 1500 # Heavy penalty if no data
    status = tickets_db[train_no][travel_date]
    if status == "AVAILABLE":
        return status, 0
    else:
        wl_number = int(status.split()[1])
        return status, wl_number * 15

def find_ultimate_routes(graph, stations, ai_db, tickets_db, source_code, dest_code, travel_date):
    valid_routes = []
    s_loc = stations.get(source_code)
    d_loc = stations.get(dest_code)
    if not s_loc or not d_loc: return []
        
    direct_dist = haversine(s_loc['lon'], s_loc['lat'], d_loc['lon'], d_loc['lat'])

    # --- PHASE 1: DIRECT TRAIN SEARCH ---
    direct_trains_found = set()
    for train1 in graph.get(source_code, []):
        if train1['dest'] == dest_code:
            t1_status, t1_penalty = get_availability(tickets_db, train1['train_no'], travel_date)
            if t1_status == "AVAILABLE":
                direct_trains_found.add(train1['train_no'])
                valid_routes.append({
                    "is_direct": True,
                    "is_nearby": False,
                    "train_1": train1['train_no'],
                    "t1_status": t1_status,
                    "hub": None,
                    "hub_name": None,
                    "train_2": None,
                    "t2_status": None,
                    "buffer": 0,
                    "distance": int(direct_dist),
                    "risk_factor": 0,
                    "score": -1000
                })

    # --- PHASE 1.5: NEARBY STATION ALTERNATIVE (Cab to nearby Hub) ---
    nearby_temp = {}
    for nearby_code, n_loc in stations.items():
        if nearby_code == source_code: continue
        dist_to_nearby = haversine(s_loc['lon'], s_loc['lat'], n_loc['lon'], n_loc['lat'])
        
        if dist_to_nearby <= 75:
            for train1 in graph.get(nearby_code, []):
                if train1['dest'] == dest_code:
                    t1_status, t1_penalty = get_availability(tickets_db, train1['train_no'], travel_date)
                    if t1_status == "AVAILABLE":
                        t_no = train1['train_no']
                        # If we already have a confirmed ticket from the origin, don't take a cab!
                        if t_no in direct_trains_found: continue
                        
                        route = {
                            "is_direct": False,
                            "is_nearby": True,
                            "nearby_code": nearby_code,
                            "nearby_name": n_loc['name'],
                            "nearby_dist": int(dist_to_nearby),
                            "train_1": t_no,
                            "t1_status": t1_status,
                            "hub": None,
                            "hub_name": None,
                            "train_2": None,
                            "t2_status": None,
                            "buffer": 0,
                            "distance": int(dist_to_nearby + haversine(n_loc['lon'], n_loc['lat'], d_loc['lon'], d_loc['lat'])),
                            "risk_factor": 0,
                            "score": -500 + int(dist_to_nearby)
                        }
                        # Deduplicate: Only keep the closest nearby station for this specific train
                        if t_no not in nearby_temp or route['nearby_dist'] < nearby_temp[t_no]['nearby_dist']:
                            nearby_temp[t_no] = route
                            
    valid_routes.extend(nearby_temp.values())

    # If we found direct or nearby confirmed tickets, we can return them immediately!
    if len(valid_routes) > 0:
        valid_routes.sort(key=lambda x: x['score'])
        return valid_routes

    # --- PHASE 2: MULTI-HOP SEARCH (Fallback) ---
    for train1 in graph.get(source_code, []):
        hub = train1['dest']
        h_loc = stations.get(hub)
        if not h_loc: continue
        
        dist_to_hub = haversine(s_loc['lon'], s_loc['lat'], h_loc['lon'], h_loc['lat'])
        dist_hub_to_dest = haversine(h_loc['lon'], h_loc['lat'], d_loc['lon'], d_loc['lat'])
        total_dist = dist_to_hub + dist_hub_to_dest
        
        # Geofencing Impractical Routes
        if total_dist > (direct_dist * 1.3): continue

        for train2 in graph.get(hub, []):
            if train2['dest'] == dest_code:
                t1_arr = train1['arrival']
                t2_dep = train2['departure']
                if t1_arr == "None" or t2_dep == "None": continue
                
                sch_buffer = get_time_difference_mins(t1_arr, t2_dep)
                
                # --- CUMULATIVE DELAY LOGIC ---
                t1_ai = ai_db.get(train1['train_no'], {"predicted_delay_mins": 0, "ai_risk_score": 0})
                t2_ai = ai_db.get(train2['train_no'], {"predicted_delay_mins": 0, "ai_risk_score": 0})
                
                act_buffer = sch_buffer - t1_ai["predicted_delay_mins"] + t2_ai["predicted_delay_mins"]
                
                risk_factor = t1_ai["ai_risk_score"]
                if act_buffer < 45: 
                    risk_factor += 30 
                risk_factor = min(100, risk_factor) 
                
                if 30 <= act_buffer <= 300: 
                    t1_status, t1_penalty = get_availability(tickets_db, train1['train_no'], travel_date)
                    t2_status, t2_penalty = get_availability(tickets_db, train2['train_no'], travel_date)
                    
                    # USER REQUIREMENT: Multi-hop must have AVAILABLE tickets only!
                    if t1_status != "AVAILABLE" or t2_status != "AVAILABLE":
                        continue

                    cost_score = act_buffer + (total_dist * 0.5) + t1_penalty + t2_penalty + risk_factor
                    
                    valid_routes.append({
                        "is_direct": False,
                        "is_nearby": False,
                        "train_1": train1['train_no'],
                        "t1_status": t1_status,
                        "hub": hub,
                        "hub_name": h_loc['name'],
                        "train_2": train2['train_no'],
                        "t2_status": t2_status,
                        "buffer": int(act_buffer),
                        "distance": int(total_dist),
                        "risk_factor": int(risk_factor),
                        "score": cost_score
                    })
                    
    valid_routes.sort(key=lambda x: x['score'])
    return valid_routes
