import requests
import csv
import time
from datetime import datetime

# --- YOUR REAL API KEY ---
RAPID_API_KEY = "93343e3fc3msh183ab196b792934p119736jsn65e6c2297d4f" 

TARGET_TRAINS = ["18029", "12625", "16787", "12289", "12442"]
CSV_FILE = "delay_dataset.csv"

def setup_csv():
    try:
        with open(CSV_FILE, 'x', newline='') as file:
            writer = csv.writer(file)
            writer.writerow(["Date", "Train_Number", "Station", "Minutes_Late"])
    except FileExistsError:
        pass

def scrape_train_delays():
    url = "https://indian-railway-irctc.p.rapidapi.com/api/trains/v1/train/status"

    headers = {
        "Content-Type": "application/json",
        "x-rapidapi-key": RAPID_API_KEY,
        "x-rapidapi-host": "indian-railway-irctc.p.rapidapi.com",
        "x-rapid-api": "rapid-api-database"
    }

    print(f"[{datetime.now()}] Waking up to scrape real live data from RapidAPI...")
    today_date_str = datetime.now().strftime("%Y%m%d")

    with open(CSV_FILE, 'a', newline='') as file:
        writer = csv.writer(file)

        # Loop through all our target trains
        for train_no in TARGET_TRAINS:
            querystring = {
                "departure_date": today_date_str,
                "isH5": "true",
                "client": "web",
                "deviceIdentifier": "Mozilla%20Firefox-138.0.0.0",
                "train_number": train_no
            }
            
            try:
                print(f"\n📡 Pinging IRCTC Server for Train {train_no}...")
                response = requests.get(url, headers=headers, params=querystring)
                data = response.json()
                
                # I am printing the raw JSON so we can analyze it and find where the "delay" variable is!
                print("\n✅ SERVER RESPONDED! Here is the Live Data:")
                print(json.dumps(data, indent=2)[:1000] + "\n... (truncated)")
                
                # Extract a short status message or default to 0 delay
                status_msg = data.get('body', {}).get('train_status_message', 'No status available')
                current_date = datetime.now().strftime("%Y-%m-%d %H:%M")
                writer.writerow([current_date, train_no, "LIVE_API", status_msg])
                file.flush() # Force write to disk immediately!
                
            except Exception as e:
                print(f"Failed to scrape {train_no}: {e}")

if __name__ == "__main__":
    import json
    setup_csv()
    print("Starting the Data Harvester for AI Training...")
    while True:
        scrape_train_delays()
        print("Sleeping for 4 hours to save API credits...")
        time.sleep(14400) # Sleep for 4 hours
