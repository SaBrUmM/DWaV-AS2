import csv
import json
import time
import requests
import os

CSV_FILE = os.environ.get("CSV_FILE", "ip_addresses.csv")
FLASK_URL = os.environ.get("FLASK_URL", "http://flask:5000/packet")

def load_packets(filepath):
    packets = []
    with open(filepath, newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            packets.append({
                "ip": row["ip address"],
                "lat": float(row["Latitude"]),
                "lon": float(row["Longitude"]),
                "timestamp": int(row["Timestamp"]),
                "suspicious": int(float(row["suspicious"]))
            })
    return packets

def send_packets(packets):
    # Sort by timestamp to maintain order
    packets.sort(key=lambda p: p["timestamp"])

    prev_ts = None
    for pkt in packets:
        ts = pkt["timestamp"]
        if prev_ts is not None:
            delay = ts - prev_ts
            if delay > 0:
                time.sleep(delay)
        prev_ts = ts

        try:
            resp = requests.post(FLASK_URL, json=pkt, timeout=5)
            print(f"Sent {pkt['ip']} -> {resp.status_code}")
        except Exception as e:
            print(f"Error sending {pkt['ip']}: {e}")

if __name__ == "__main__":
    print("Loading packets...")
    packets = load_packets(CSV_FILE)
    print(f"Loaded {len(packets)} packets. Starting transmission...")
    send_packets(packets)
    print("Done.")
