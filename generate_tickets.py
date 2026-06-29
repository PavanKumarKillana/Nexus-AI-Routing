import json
import random
from datetime import datetime, timedelta

def generate_tickets():
    print("Reading trains...")
    with open('schedules.json', 'r') as f:
        schedules = json.load(f)
        
    tickets_db = {}
    base_date = datetime.now()
    
    for train in schedules:
        train_no = train.get('train_no') or train.get('train_number')
        if not train_no: continue
        
        if train_no not in tickets_db:
            tickets_db[train_no] = {}
            # Simulate 15 days of tickets
            for i in range(15):
                d_str = (base_date + timedelta(days=i)).strftime("%Y-%m-%d")
                
                # 15% chance of confirmed ticket, 85% waitlisted
                if random.random() > 0.85:
                    tickets_db[train_no][d_str] = "AVAILABLE"
                else:
                    tickets_db[train_no][d_str] = f"WL {random.randint(5, 250)}"
                    
    with open('mock_tickets_db.json', 'w') as f:
        json.dump(tickets_db, f)
    print(f"Generated 15-day ticket simulation for {len(tickets_db)} trains!")

if __name__ == "__main__":
    generate_tickets()
