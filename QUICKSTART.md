# 🚀 QUICK START GUIDE

## In 3 Minutes

### 1. Install (30 seconds)
```bash
pip install -r requirements.txt
```

### 2. Run (5 seconds)
```bash
python app.py
```

### 3. Open Dashboard (5 seconds)
Open browser: **http://localhost:5000**

---

## What You'll See

### Left Sidebar
- 🛰️ **Primary Satellite**: SENTINEL-X1
- 📊 **Risk Distribution**: Color bar showing RED/YELLOW/GREEN counts
- 📡 **Telemetry**: Minimum miss distance, nearest object, collision probability
- 🚨 **Status**: Nominal Traffic / Elevated / Collision Warning

### 3D Viewport
- **Blue sphere**: SENTINEL-X1 (your satellite)
- **Green spheres**: Safe debris (distance > 6.0 km)
- **Yellow spheres**: Caution debris (3.8-6.0 km)
- **Red spheres**: Critical debris (< 3.8 km)
- **Red line**: Connection to nearest debris
- **Concentric circles**: Orbit shells at different altitudes

### Controls
- **Drag**: Rotate view
- **Scroll**: Zoom
- **Right-click + Drag**: Pan

---

## API Examples

### Check System Health
```bash
curl http://localhost:5000/api/health
```

### Get Current Analysis
```bash
curl http://localhost:5000/api/ssa/analysis | jq '.'
```

### Get Conjunction Events
```bash
curl http://localhost:5000/api/ssa/conjunction | jq '.conjunction_events | .[0:3]'
```

### Get Alerts
```bash
curl http://localhost:5000/api/ssa/alerts | jq '.total_alerts'
```

---

## Run Tests

```bash
python test_api.py
```

This will verify:
- ✅ Server connectivity
- ✅ All API endpoints
- ✅ Response times
- ✅ Data quality
- ✅ System health

---

## Understanding Risk Levels

| Risk | Color | Distance | What It Means | Action |
|------|-------|----------|--------------|--------|
| HIGH | 🔴 RED | < 3.8 km | **COLLISION RISK** | Immediate alert |
| MEDIUM | 🟡 YELLOW | 3.8-6.0 km | **CLOSE APPROACH** | Monitor & alert |
| LOW | 🟢 GREEN | > 6.0 km | **Safe** | Routine tracking |

---

## Key Metrics Explained

### Minimum Miss Distance
- How close the satellite came to debris
- Smaller = more risk
- Measured in km

### Nearest Object ID
- Which debris is closest
- Format: DEB-XXXX (debris) or satellite name

### Collision Probability (Pc)
- Statistical likelihood of collision
- Pc > 1e-4: Very high risk
- Pc < 1e-8: Negligible risk

### Risk Counts
- RED: Number of critical objects
- YELLOW: Number of caution objects
- GREEN: Number of safe objects

---

## Common Tasks

### Monitor Specific Satellite
Edit `app.py` line 330:
```python
primary_asset = SpaceObject(
    "YOUR-SAT-NAME",  # Change this
    "MEO", 16, 0.004, 
    mass=2500, rcs=3.5, is_main=True
)
```

### Change Risk Thresholds
Edit `app.py` lines 215-217:
```python
DANGER_LIMIT = 3.8          # Change this (km)
WARNING_THRESHOLD = 6.0     # Change this (km)
SAFE_LIMIT = 10.0           # Change this (km)
```

### Increase Update Frequency
Edit `app.py` line 440:
```python
socketio.sleep(0.05)  # Change from 50ms to faster
```

---

## Troubleshooting

### Port 5000 Already in Use
```bash
# Find what's using port 5000
netstat -ano | findstr :5000

# Kill the process
taskkill /PID <PID> /F

# Or use different port (edit app.py last line)
```

### Module Import Errors
```bash
pip install --upgrade -r requirements.txt
```

### Dashboard Not Loading
1. Check browser console (F12)
2. Verify server is running: `curl http://localhost:5000/api/health`
3. Clear browser cache and refresh
4. Try different browser

### WebSocket Connection Failed
- Ensure Flask-SocketIO is installed
- Check for firewall blocking localhost:5000
- Try disabling browser extensions

---

## Performance Monitoring

### Watch Real-time Metrics
```bash
# Update every second
watch -n 1 'curl -s http://localhost:5000/api/ssa/analysis | jq ".data | {distance: .min_miss_distance_km, risks: .risk_counts, nearest: .nearest_object.id}"'
```

### Test with Load
```bash
# Make 100 requests in parallel
for i in {1..100}; do
  curl -s http://localhost:5000/api/ssa/analysis &
done
wait
```

---

## System Information

| Component | Value |
|-----------|-------|
| **Framework** | Flask + Flask-SocketIO |
| **Frontend** | Three.js + HTML/CSS |
| **Update Rate** | 20 Hz (50ms) |
| **Objects** | 80 debris + 1 satellite |
| **API Endpoints** | 5 REST + WebSocket |
| **Memory** | ~50-100 MB |
| **CPU** | 5-10% per cycle |

---

## Documentation

| File | Purpose |
|------|---------|
| `ARCHITECTURE.md` | System design & components |
| `SYSTEM_GUIDE.md` | Deployment & API reference |
| `API_REFERENCE.py` | Code examples |
| `test_api.py` | Testing suite |
| `IMPLEMENTATION_SUMMARY.md` | What was built |

---

## Next Steps

1. ✅ Get system running (`python app.py`)
2. ✅ Open dashboard (http://localhost:5000)
3. ✅ Run tests (`python test_api.py`)
4. ✅ Explore APIs (`curl` examples above)
5. ✅ Read full docs (see Documentation section)
6. ✅ Customize system (edit app.py as needed)
7. ✅ Integrate with your systems

---

## Key URLs

- **Dashboard**: http://localhost:5000
- **Health Check**: http://localhost:5000/api/health
- **Analysis**: http://localhost:5000/api/ssa/analysis
- **Conjunctions**: http://localhost:5000/api/ssa/conjunction
- **Alerts**: http://localhost:5000/api/ssa/alerts
- **Primary**: http://localhost:5000/api/ssa/primary

---

## Need Help?

1. **Read**: `SYSTEM_GUIDE.md`
2. **Test**: `python test_api.py`
3. **Check**: Server console output
4. **Try**: Different browser/API client
5. **Review**: `ARCHITECTURE.md` for how components work

---

**Status**: ✅ Ready to Go!

Start the backend and enjoy real-time satellite collision risk analysis! 🛰️
