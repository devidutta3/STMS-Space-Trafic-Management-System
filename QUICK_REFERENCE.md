# 🎯 STMS - Quick Reference Card

## Installation & Running

```bash
# Install dependencies
pip install -r requirements.txt

# Run backend
python app.py

# Test all endpoints
python test_api.py

# Access dashboard
http://localhost:5000
```

## Core API Endpoints

| Endpoint | Method | Purpose |
|----------|--------|---------|
| `/api/health` | GET | System status |
| `/api/ssa/analysis` | GET | Current snapshot |
| `/api/ssa/conjunction` | GET | Close approaches |
| `/api/ssa/alerts` | GET | Alert history |
| `/api/ssa/primary` | GET | Satellite telemetry |

## Risk Levels Reference

| Level | Color | Distance | Probability | Action |
|-------|-------|----------|-------------|--------|
| HIGH | 🔴 RED | < 3.8 km | > 1e-4 | ⚠️ Immediate |
| MEDIUM | 🟡 YELLOW | 3.8-6.0 km | 1e-6 to 1e-4 | ⚠️ Alert |
| LOW | 🟢 GREEN | > 6.0 km | < 1e-6 | ✓ Monitor |

## Key Classes

| Class | Purpose | Key Methods |
|-------|---------|-------------|
| `SpaceObject` | Satellite/debris data | `update_position()` |
| `OrbitProcessingEngine` | Orbital elements | `calculate_orbital_elements()` |
| `ProximityDetector` | Distance detection | `calculate_distance()` |
| `CollisionRiskAnalyzer` | Risk calculation | `calculate_probability_of_collision()` |
| `RiskClassifier` | Risk categorization | `classify_risk()` |
| `SSAEngine` | Main orchestrator | `run_complete_analysis()` |

## Documentation Files

| File | Content | Read Time |
|------|---------|-----------|
| README.md | Overview | 5 min |
| QUICKSTART.md | Setup guide | 5 min |
| ARCHITECTURE.md | Design | 15 min |
| SYSTEM_GUIDE.md | Reference | 20 min |
| API_REFERENCE.py | Examples | 10 min |
| VISUAL_DIAGRAMS.md | Diagrams | 10 min |

## Useful Commands

```bash
# Check health
curl http://localhost:5000/api/health

# Get analysis
curl http://localhost:5000/api/ssa/analysis | jq '.'

# Get conjunctions
curl http://localhost:5000/api/ssa/conjunction | jq '.conjunction_events[0:3]'

# Monitor real-time
watch -n 1 'curl -s http://localhost:5000/api/ssa/analysis | jq ".data.min_miss_distance_km"'
```

## Dashboard Features

- 🔵 **Blue Dot**: Primary satellite
- 🟢 **Green Dots**: Safe debris
- 🟡 **Yellow Dots**: Caution debris
- 🔴 **Red Dots**: Critical debris
- **Drag**: Rotate 3D view
- **Scroll**: Zoom in/out
- **Right-click + Drag**: Pan

## Performance Specs

| Metric | Value |
|--------|-------|
| Update Cycle | 50 ms |
| Broadcast Rate | 20 Hz |
| API Response | < 100 ms |
| Memory | 50-100 MB |
| Objects | 81 (80+1) |

## Customization

### Change Risk Thresholds
```python
# In app.py, RiskClassifier class
DANGER_LIMIT = 3.8          # HIGH risk km
WARNING_THRESHOLD = 6.0     # MEDIUM risk km
```

### Adjust Update Frequency
```python
# In app.py, background_telemetry_stream()
socketio.sleep(0.05)  # 50ms = 20Hz
```

### Modify Debris Count
```python
# In app.py, SSAEngine.initialize_debris()
for i in range(80):  # Change 80 to desired number
```

## Troubleshooting

| Issue | Solution |
|-------|----------|
| Port 5000 in use | `netstat -ano \| findstr :5000` → kill process |
| Module not found | `pip install --upgrade -r requirements.txt` |
| Dashboard not loading | Clear cache, check console (F12) |
| WebSocket connection failed | Verify server running, check firewall |

## System Requirements

- Python 3.8+
- pip (package manager)
- Browser (Chrome, Firefox, Safari, Edge)
- Port 5000 available
- 100-200 MB disk space

## File Structure

```
project/
├── app.py                    # Main backend
├── requirements.txt          # Dependencies
├── test_api.py              # Test suite
├── templates/
│   └── index.html           # Dashboard
├── README.md                # Overview
├── QUICKSTART.md            # Setup
├── ARCHITECTURE.md          # Design
├── SYSTEM_GUIDE.md          # Reference
├── API_REFERENCE.py         # Examples
├── VISUAL_DIAGRAMS.md       # Diagrams
└── DOCUMENTATION_INDEX.md   # Navigation
```

## Success Indicators

✅ Server shows "SSA Engine Online"  
✅ Dashboard opens at http://localhost:5000  
✅ 3D visualization loads  
✅ test_api.py shows all PASS  
✅ Real-time updates visible  
✅ Sidebar shows telemetry  

## Key Metrics

- **Distance**: Current closest approach (km)
- **Probability (Pc)**: Statistical collision likelihood
- **Risk Score**: 0-10 scale
- **Risk Counts**: RED/YELLOW/GREEN distribution
- **Update Rate**: 20 Hz (50ms cycles)

## Example API Response

```json
{
  "status": "success",
  "data": {
    "primary_asset": "SENTINEL-X1",
    "min_miss_distance_km": 589.7,
    "nearest_object": {
      "id": "DEB-4512",
      "distance": 4.2,
      "probability": 2.1e-05,
      "class": {
        "level": "HIGH",
        "code": "RED",
        "score": 9.2
      }
    },
    "risk_counts": {
      "red": 2,
      "yellow": 5,
      "green": 73
    }
  }
}
```

## Common Code Patterns

### Get Current Analysis
```python
import requests
r = requests.get('http://localhost:5000/api/ssa/analysis')
data = r.json()['data']
```

### Get HIGH Risk Objects
```python
r = requests.get('http://localhost:5000/api/ssa/conjunction')
high_risk = [e for e in r.json()['conjunction_events'] 
             if e['risk_level'] == 'HIGH']
```

### Monitor in Real-time
```bash
while true; do
  clear
  curl -s http://localhost:5000/api/ssa/analysis | jq '.data'
  sleep 1
done
```

## WebSocket Connection (JavaScript)

```javascript
const socket = io('http://localhost:5000');
socket.on('ssa_update', (data) => {
  console.log('Distance:', data.analysis.distance_km);
  console.log('Risks:', data.analysis.counts);
});
```

## Getting Help

| Question | Resource |
|----------|----------|
| How to start? | QUICKSTART.md |
| How does it work? | ARCHITECTURE.md |
| API documentation? | SYSTEM_GUIDE.md |
| Code examples? | API_REFERENCE.py |
| Troubleshooting? | SYSTEM_GUIDE.md (Troubleshooting) |
| Visual overview? | VISUAL_DIAGRAMS.md |

## Deployment

### Development
```bash
python app.py
```

### Production (Gunicorn)
```bash
pip install gunicorn
gunicorn --worker-class eventlet -w 1 app:app
```

### Docker (Optional)
```bash
docker build -t stms .
docker run -p 5000:5000 stms
```

## System Status Check

```bash
# Quick health check
curl http://localhost:5000/api/health

# Expected output (200 OK):
{
  "status": "operational",
  "version": "1.0.0",
  "timestamp": "2024-01-31T12:34:56.789Z"
}
```

## Terminal Commands Reference

```bash
# Install & run
pip install -r requirements.txt && python app.py

# Test in new terminal
python test_api.py

# Check if running
curl http://localhost:5000/api/health

# Kill on Windows
taskkill /F /IM python.exe

# Find process on Windows
netstat -ano | findstr :5000
```

---

**Quick Reference Card - STMS v1.0.0**  
Print this or bookmark for quick lookup! 🎯
