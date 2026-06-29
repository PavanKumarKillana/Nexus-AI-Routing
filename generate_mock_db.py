import json
import random

def create_mock_db():
    print("Reading 10,000+ trains...")
    with open('schedules.json', 'r') as f:
        schedules = json.load(f)
        
    mock_db = {}
    days_of_week = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
    
    for train in schedules:
        train_no = train.get('train_number')
        if not train_no: continue
        if train_no not in mock_db:
            # Fake the schedule: 50% of trains run daily, 50% run only on specific days
            if random.random() > 0.5:
                running_days = days_of_week # Daily
            else:
                running_days = random.sample(days_of_week, random.randint(2, 4))
                
            # Fake the AI prediction output
            delay = random.randint(0, 120)
            
            # Risk score (1-100). Higher delay = higher risk
            risk_score = min(100, int((delay / 120.0) * 100) + random.randint(-10, 10))
            risk_score = max(1, risk_score)
            
            mock_db[train_no] = {
                "running_days": running_days,
                "predicted_delay_mins": delay,
                "ai_risk_score": risk_score
            }
            
    print(f"Generated AI Predictions & Schedules for {len(mock_db)} trains!")
    with open('mock_train_db.json', 'w') as f:
        json.dump(mock_db, f, indent=4)
        
    print("Success! Saved to 'mock_train_db.json'")

if __name__ == "__main__":
    create_mock_db()
