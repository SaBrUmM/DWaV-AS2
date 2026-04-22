from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
from collections import defaultdict
import threading
import os

app = Flask(__name__, static_folder="static")
CORS(app)

# In-memory store for received packets
packets = []
lock = threading.Lock()

@app.route("/packet", methods=["POST"])
def receive_packet():
    data = request.get_json(force=True)
    required = {"ip", "lat", "lon", "timestamp", "suspicious"}
    if not data or not required.issubset(data.keys()):
        return jsonify({"error": "Invalid packet"}), 400

    packet = {
        "ip": data["ip"],
        "lat": float(data["lat"]),
        "lon": float(data["lon"]),
        "timestamp": int(data["timestamp"]),
        "suspicious": int(data["suspicious"])
    }

    with lock:
        packets.append(packet)

    return jsonify({"status": "ok"}), 200


@app.route("/packets", methods=["GET"])
def get_packets():
    """Frontend polls this to get all packets received so far."""
    since = request.args.get("since", 0, type=int)
    with lock:
        result = [p for p in packets if p["timestamp"] > since]
    return jsonify(result)


@app.route("/stats", methods=["GET"])
def get_stats():
    """Return aggregate stats for the sidebar."""
    with lock:
        total = len(packets)
        suspicious = sum(1 for p in packets if p["suspicious"])

        # Top locations by rounded lat/lon
        loc_count = defaultdict(int)
        for p in packets:
            key = f"{round(p['lat'], 1)},{round(p['lon'], 1)}"
            loc_count[key] += 1

        top_locs = sorted(loc_count.items(), key=lambda x: -x[1])[:10]
        top_locs_out = [{"loc": k, "count": v} for k, v in top_locs]

        # Activity per second (last 60s)
        if packets:
            min_ts = min(p["timestamp"] for p in packets)
            max_ts = max(p["timestamp"] for p in packets)
            bucket = defaultdict(int)
            for p in packets:
                bucket[p["timestamp"]] += 1
            timeline = [{"ts": ts, "count": bucket[ts]}
                        for ts in range(min_ts, max_ts + 1) if bucket[ts]]
        else:
            timeline = []

    return jsonify({
        "total": total,
        "suspicious": suspicious,
        "top_locations": top_locs_out,
        "timeline": timeline
    })


@app.route("/", methods=["GET"])
def index():
    return send_from_directory(app.static_folder, "index.html")


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False)
