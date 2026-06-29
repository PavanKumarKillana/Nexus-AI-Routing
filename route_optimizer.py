import json

def load_data(filename):
    with open(filename, 'r') as file:
        return json.load(file)

def build_graph(schedules):
    # Step 1: Group all stops by their train number
    trains = {}
    for stop in schedules:
        t_no = stop.get('train_number')
        if t_no not in trains:
            trains[t_no] = []
        trains[t_no].append(stop)

    # Step 2: Build the Graph (Adjacency List)
    # Key = Station Code
    # Value = List of possible destinations from here on specific trains
    graph = {}
    
    for t_no, stops in trains.items():
        # Look at every pair of stops for this train
        for i in range(len(stops)):
            for j in range(i + 1, len(stops)):
                start_station = stops[i].get('station_code')
                end_station = stops[j].get('station_code')
                
                # We skip stops that don't have a valid code
                if not start_station or not end_station:
                    continue
                    
                if start_station not in graph:
                    graph[start_station] = []
                    
                # Add the Edge!
                graph[start_station].append({
                    "train_no": t_no,
                    "dest": end_station,
                    "departure": stops[i].get('departure'),
                    "arrival": stops[j].get('arrival')
                })
                
    return graph

if __name__ == "__main__":
    print("Loading data...")
    data = load_data('test_schedules.json')
    
    print("Building the railway graph...")
    railway_graph = build_graph(data)
    
    print(f"Success! Graph built with {len(railway_graph)} unique stations.")
    
    # Let's test what's available from a specific station!
    # Let's see what trains leave from NGP (Nagpur)
    test_station = "NGP"
    if test_station in railway_graph:
        print(f"\n--- Here are a few direct trains leaving from {test_station} ---")
        # Print just the first 5 so we don't spam the terminal
        for edge in railway_graph[test_station][:5]:
            print(f"Train {edge['train_no']} ➡️ To {edge['dest']} (Departs {edge['departure']}, Arrives {edge['arrival']})")
    else:
        print(f"Station {test_station} not found in this small dataset.")
