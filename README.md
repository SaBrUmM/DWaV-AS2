# Traffic Visualisation – Assignment 2

## Project Structure

```
traffic_project/
├── docker-compose.yml
├── sender/
│   ├── Dockerfile
│   ├── requirements.txt
│   ├── sender.py          ← Python script (Part 1)
│   └── ip_addresses.csv   ← put your CSV here
└── flask_server/
    ├── Dockerfile
    ├── requirements.txt
    ├── app.py             ← Flask server (Part 2)
    └── static/
        └── index.html     ← Three.js visualisation (Part 3)
```

---

## Setup & Running (Docker – Part 4)

### Prerequisites
- Docker Desktop (or Docker Engine + Docker Compose v2)
- The `ip_addresses.csv` file placed in `sender/`

### 1. Copy the CSV
```bash
cp ip_addresses.csv traffic_project/sender/ip_addresses.csv
```

### 2. Build and start everything
```bash
cd traffic_project
docker compose up --build
```

Docker will:
1. Build the Flask server image and start it on port 5000
2. Wait until Flask is healthy (health-check polls `/`)
3. Build the sender image and start transmitting packets at their original time intervals

### 3. Open the visualisation
Open your browser at: **http://localhost:5000**

You will see a 3D rotating globe with dots appearing in real time as packets arrive. Suspicious packets appear in red, normal ones in blue.

### 4. Stop
```bash
docker compose down
```

---

## Running without Docker (for development)

### Flask server
```bash
cd flask_server
pip install -r requirements.txt
python app.py
```

### Sender (in a second terminal)
```bash
cd sender
pip install -r requirements.txt
FLASK_URL=http://localhost:5000/packet python sender.py
```

---

## What each part does

### Part 1 – sender.py
- Reads `ip_addresses.csv`
- Sorts rows by timestamp
- Sleeps between packets to replay original time gaps
- POSTs each packet as JSON to the Flask `/packet` endpoint

### Part 2 – app.py (Flask)
- `POST /packet` — receives and stores packets in memory
- `GET /packets?since=<ts>` — returns packets newer than a timestamp (for polling)
- `GET /stats` — returns totals, suspicious count, top locations, and a timeline
- `GET /` — serves the frontend

### Part 3 – static/index.html (Three.js)
- Rotating 3D globe with atmosphere glow
- Blue dots = normal packets, red dots = suspicious
- Dots fade and expand over ~12 seconds (don't just pop and disappear)
- Hover tooltip shows IP, coordinates, and suspicious status
- Drag to rotate the globe manually
- Sidebar: live total/suspicious counters, activity timeline chart, top locations list, recent packet log

### Part 4 – Docker
- `flask_server/Dockerfile` — Python 3.11 Flask image
- `sender/Dockerfile` — Python 3.11 sender image
- `docker-compose.yml` — orchestrates both; sender waits for Flask health-check before starting

---

## Submission checklist
- [ ] `sender.py` reads CSV and sends packets with correct time intervals
- [ ] Flask server receives, stores, and re-serves packets
- [ ] Globe visualisation runs in browser with at least 2 interactive features (drag rotation + tooltip)
- [ ] All three parts wrapped in Docker and started with `docker compose up --build`
- [ ] Submit as a `.zip` of the entire `traffic_project/` folder (include the CSV)
