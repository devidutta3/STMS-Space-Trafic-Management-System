# 🛰️ STMS - Visual System Diagrams

## Complete System Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                          WEB BROWSER                            │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │  Interactive 3D Dashboard (Three.js)                     │  │
│  │  ┌────────────────────────────────────────────────────┐  │  │
│  │  │ 3D Viewport: Orbital shells + Objects + Alerts     │  │  │
│  │  │ • LEO (2,000 km)  ──────┐                          │  │  │
│  │  │ • MEO (10,000 km) ───── ├─ Orbits                  │  │  │
│  │  │ • HEO (20,000 km) ───── ┤                          │  │  │
│  │  │ • GEO (35,786 km) ──────┘                          │  │  │
│  │  │                                                     │  │  │
│  │  │ Objects:                                            │  │  │
│  │  │ 🔵 SENTINEL-X1 (Primary)                           │  │  │
│  │  │ 🟢 DEB-xxxx (Safe)                                 │  │  │
│  │  │ 🟡 DEB-xxxx (Caution)                              │  │  │
│  │  │ 🔴 DEB-xxxx (Critical)                             │  │  │
│  │  └────────────────────────────────────────────────────┘  │  │
│  │                                                            │  │
│  │  ┌────────────────────────────────────────────────────┐  │  │
│  │  │ Sidebar: Real-time Telemetry                       │  │  │
│  │  │ • Primary Asset: SENTINEL-X1                       │  │  │
│  │  │ • Distance: 589.7 km                               │  │  │
│  │  │ • Risk: HIGH / MEDIUM / LOW                        │  │  │
│  │  │ • Probability: 2.1e-5                              │  │  │
│  │  │ • Status: ⚠️ Collision Warning                      │  │  │
│  │  │ • Traffic: 🔴2 🟡5 🟢73                             │  │  │
│  │  └────────────────────────────────────────────────────┘  │  │
│  └──────────────────────────────────────────────────────────┘  │
│                         ↕ WebSocket (20Hz)                     │
└─────────────────────────────────────────────────────────────────┘
                              ↓↑
         ┌────────────────────────────────────────────────┐
         │      FLASK + FLASK-SOCKETIO SERVER             │
         │      (Python Backend)                          │
         │                                                │
         │  ┌──────────────────────────────────────────┐  │
         │  │ REST API Endpoints                       │  │
         │  ├──────────────────────────────────────────┤  │
         │  │ GET /api/health                          │  │
         │  │ GET /api/ssa/analysis                    │  │
         │  │ GET /api/ssa/conjunction                 │  │
         │  │ GET /api/ssa/alerts                      │  │
         │  │ GET /api/ssa/primary                     │  │
         │  └──────────────────────────────────────────┘  │
         │                                                │
         │  ┌──────────────────────────────────────────┐  │
         │  │ WebSocket Events                         │  │
         │  ├──────────────────────────────────────────┤  │
         │  │ → ssa_update (20Hz broadcast)            │  │
         │  │ ← request_update (on demand)             │  │
         │  └──────────────────────────────────────────┘  │
         │                ↓↑                               │
         │  ┌──────────────────────────────────────────┐  │
         │  │ SSAEngine (Main Orchestrator)            │  │
         │  └──────────────────────────────────────────┘  │
         └────────────────────────────────────────────────┘
                              ↓↑
    ┌────────────────────────────────────────────────────────┐
    │  SPACE SITUATIONAL AWARENESS PROCESSING PIPELINE       │
    ├────────────────────────────────────────────────────────┤
    │                                                        │
    │  Step 1: SATELLITE & DEBRIS DATA INGESTION            │
    │  ┌──────────────────────────────────────────────────┐ │
    │  │ SpaceObject(80 debris + 1 primary)              │ │
    │  │ • Orbital radius & speed                        │ │
    │  │ • Position (x, y, z)                            │ │
    │  │ • Velocity (vx, vy, vz)                         │ │
    │  │ • Mass & RCS properties                         │ │
    │  │ • Orbital elements (ecc, incl)                  │ │
    │  └──────────────────────────────────────────────────┘ │
    │                       ↓                                │
    │  Step 2: ORBIT PROCESSING ENGINE                      │
    │  ┌──────────────────────────────────────────────────┐ │
    │  │ OrbitProcessingEngine                           │ │
    │  │ • Cartesian → Keplerian conversion              │ │
    │  │ • Range calculation                             │ │
    │  │ • Velocity magnitude                            │ │
    │  │ • Lat/Lon coordinates                           │ │
    │  │ • Orbital element derivation                    │ │
    │  └──────────────────────────────────────────────────┘ │
    │                       ↓                                │
    │  Step 3: PROXIMITY DETECTION                          │
    │  ┌──────────────────────────────────────────────────┐ │
    │  │ ProximityDetector                               │ │
    │  │ • Euclidean distance (all pairs)                │ │
    │  │ • Relative velocity vector                      │ │
    │  │ • Time to Closest Approach (TCA)                │ │
    │  │                                                 │ │
    │  │ Distance Thresholds:                            │ │
    │  │ • 10.0 km = SAFE_DISTANCE                       │ │
    │  │ • 6.0 km  = WARNING_THRESHOLD                   │ │
    │  │ • 3.8 km  = DANGER_THRESHOLD                    │ │
    │  └──────────────────────────────────────────────────┘ │
    │                       ↓                                │
    │  Step 4: COLLISION RISK ANALYZER                      │
    │  ┌──────────────────────────────────────────────────┐ │
    │  │ CollisionRiskAnalyzer                           │ │
    │  │ • Hard body radius calculation                  │ │
    │  │ • Gaussian probability model:                   │ │
    │  │                                                 │ │
    │  │   Pc = (1/(σ√2π)) × e^(-d²/2σ²)                │ │
    │  │                                                 │ │
    │  │   where:                                        │ │
    │  │   d = miss distance                             │ │
    │  │   σ = positional uncertainty (~0.15 km)        │ │
    │  │                                                 │ │
    │  │ • Mahalanobis distance metric                   │ │
    │  └──────────────────────────────────────────────────┘ │
    │                       ↓                                │
    │  Step 5: RISK CLASSIFICATION                          │
    │  ┌──────────────────────────────────────────────────┐ │
    │  │ RiskClassifier                                  │ │
    │  │                                                 │ │
    │  │ Distance-Based:                                 │ │
    │  │ • Distance > 6.0 km    → 🟢 GREEN (LOW)        │ │
    │  │ • 3.8-6.0 km           → 🟡 YELLOW (MEDIUM)    │ │
    │  │ • Distance < 3.8 km    → 🔴 RED (HIGH)         │ │
    │  │                                                 │ │
    │  │ Probability-Based Adjustment:                   │ │
    │  │ • Pc > 1e-4   → Boost to HIGH                  │ │
    │  │ • 1e-6<Pc<1e-4 → Keep classification           │ │
    │  │ • Pc < 1e-6   → Keep classification            │ │
    │  │                                                 │ │
    │  │ Score Calculation: 0-10 scale                   │ │
    │  │ • Base score from distance                      │ │
    │  │ • Adjusted by probability                       │ │
    │  │ • Refined by relative velocity                  │ │
    │  └──────────────────────────────────────────────────┘ │
    │                       ↓                                │
    │  Step 6: VISUALIZATION & ALERTS                       │
    │  ┌──────────────────────────────────────────────────┐ │
    │  │ Results Aggregation                             │ │
    │  │ • Alert generation (HIGH risk objects)          │ │
    │  │ • Risk count summary (RED/YELLOW/GREEN)         │ │
    │  │ • Minimum miss distance tracking                │ │
    │  │ • Nearest object identification                 │ │
    │  │ • 3D visualization coordinates                  │ │
    │  │ • WebSocket broadcast (20Hz)                    │ │
    │  │ • API response preparation                      │ │
    │  └──────────────────────────────────────────────────┘ │
    └────────────────────────────────────────────────────────┘
                              ↓
                    Final Output: Dashboard
                  + REST API Responses
                  + WebSocket Events
```

---

## Data Flow Diagram

```
┌─────────────────────────────────────────────────────────┐
│ INPUT: Satellite & Debris Ephemeris                     │
│ • 80 Debris Objects                                     │
│ • 1 Primary Satellite (SENTINEL-X1)                     │
│ • Position, Velocity, Physical Properties               │
└─────────────────────────────────────────────────────────┘
                          ↓
        ┌────────────────────────────────────┐
        │ Position Update (Each Cycle)       │
        │ angle += speed (orbital motion)    │
        │ x = r×cos(angle)                   │
        │ y = r×tilt×sin(angle)              │
        │ z = r×sin(angle)                   │
        └────────────────────────────────────┘
                          ↓
        ┌────────────────────────────────────┐
        │ For Each Debris Object:            │
        └────────────────────────────────────┘
                          ↓
        ┌────────────────────────────────────┐
        │ Calculate Distance:                │
        │ d = √[(x₁-x₂)² + (y₁-y₂)² + ...  │
        └────────────────────────────────────┘
                          ↓
        ┌────────────────────────────────────┐
        │ Calculate Relative Velocity:       │
        │ v_rel = √[Δvx² + Δvy² + Δvz²]    │
        └────────────────────────────────────┘
                          ↓
        ┌────────────────────────────────────┐
        │ Calculate Collision Probability:   │
        │ Pc = (1/(σ√2π)) × e^(-d²/2σ²)   │
        └────────────────────────────────────┘
                          ↓
        ┌────────────────────────────────────┐
        │ Classify Risk:                     │
        │ IF d < 3.8: HIGH (RED)             │
        │ ELIF d < 6.0: MEDIUM (YELLOW)     │
        │ ELSE: LOW (GREEN)                  │
        └────────────────────────────────────┘
                          ↓
        ┌────────────────────────────────────┐
        │ Generate Risk Object:              │
        │ {                                  │
        │   id, distance, probability,       │
        │   risk_level, risk_code,           │
        │   risk_score, action_required      │
        │ }                                  │
        └────────────────────────────────────┘
                          ↓
        ┌────────────────────────────────────┐
        │ Aggregate Results:                 │
        │ • Track minimum distance           │
        │ • Update risk counts               │
        │ • Generate alerts for HIGH         │
        │ • Prepare visualization            │
        └────────────────────────────────────┘
                          ↓
        ┌────────────────────────────────────┐
        │ OUTPUT: Analysis Result            │
        │ {                                  │
        │   timestamp, primary, traffic,     │
        │   risk_summary, nearest_object,    │
        │   alerts, visualization            │
        │ }                                  │
        └────────────────────────────────────┘
                          ↓
        ┌────────────────────────────────────┐
        │ Distribution:                      │
        │ • REST API (5 endpoints)           │
        │ • WebSocket (20Hz stream)          │
        │ • Dashboard Update                 │
        └────────────────────────────────────┘
```

---

## Risk Classification Decision Tree

```
                    Debris Object
                         ↓
                  Calculate Distance
                         ↓
                    ┌─────────────────┐
                    │ d < 3.8 km ?    │
                    └─────┬───────┬───┘
                          │       │
                        YES      NO
                          │       │
                          ↓       ↓
                      🔴RED   ┌─────────────────┐
                      HIGH    │ d < 6.0 km ?    │
                              └─────┬───────┬───┘
                                    │       │
                                  YES      NO
                                    │       │
                                    ↓       ↓
                                🟡YEL   🟢GRN
                              MEDIUM    LOW
                                    ↓       ↓
                    ┌───────────────────────────┐
                    │ Calculate Probability Pc   │
                    └─────────┬────────┬─────────┘
                              │        │
                         ┌────┴──┐   ┌─┴────┐
                         │       │   │      │
                      YES │       │ NO│      │
                         ↓       ↓   ↓      ↓
                    Pc>1e-4   Pc<1e-8  Keep  Keep
                         │       │    │     │
                         ↓       ↓    ↓     ↓
                    Boost to  Reduce  │     │
                    HIGH      Concern │     │
                         │       │    │     │
                         └───┬───┴─┬──┴─────┘
                             ↓    ↓
                      ┌─────────────────┐
                      │ Calculate Score │
                      │ (0-10 scale)    │
                      └────────┬────────┘
                               ↓
                      ┌─────────────────┐
                      │ Generate Output │
                      │ {level, code,   │
                      │  score, action} │
                      └────────┬────────┘
                               ↓
                      ┌─────────────────┐
                      │ IF HIGH RISK:   │
                      │ Generate Alert  │
                      └─────────────────┘
```

---

## API Call Sequence Diagram

```
Client                Server              SSA Engine
  │                     │                      │
  ├──GET /api/health───→│                      │
  │                     ├──Check Status────────→│
  │                     │←──Status OK───────────┤
  │←───200 + JSON───────┤                      │
  │                     │                      │
  ├──GET /api/ssa/analysis──→                  │
  │                     ├──run_complete_analysis()──→
  │                     │                      │
  │                     │  Process Pipeline:  │
  │                     │  1. Update positions│
  │                     │  2. Calculate distances
  │                     │  3. Compute risks   │
  │                     │  4. Classify        │
  │                     │  5. Generate alerts │
  │                     │                      │
  │                     │←──Analysis Result────┤
  │←───200 + JSON───────┤                      │
  │                     │                      │
  ├──WebSocket Connect──→                      │
  │                     ├──Register Client─────→
  │←─Connection OK──────┤                      │
  │                     │                      │
  │ (Continuous Stream) │                      │
  │                     │←─ssa_update (20Hz)──┤
  │←────New Data────────┤←─ssa_update (20Hz)──┤
  │                     │                      │
  ├──WebSocket Disconnect──→                   │
  │                     ├──Unregister─────────→│
  │                     │                      │
```

---

## 3D Dashboard Layout

```
┌──────────────────────────────────────────────────────────────────┐
│                     STMS DASHBOARD                               │
├──────────────────────────────────────────────────────────────────┤
│                                                                  │
│  ┌────────────┐  ┌────────────────────────────────────────────┐ │
│  │  SIDEBAR   │  │         3D VIEWPORT                        │ │
│  │            │  │                                            │ │
│  │ SENTINEL-X1│  │                    ╭───╮                  │ │
│  │ 1,240 KM   │  │                  ╱       ╲                │ │
│  │            │  │                ╱  GEO    ╲    35,786km   │ │
│  │ ────────   │  │              ╱      ●○●    ╲              │ │
│  │             │  │            ╱               ╲              │ │
│  │ TRAFFIC:   │  │          ╭─────────────────╮              │ │
│  │ 🔴 RED:  2  │  │          │   HEO           │    20k km  │ │
│  │ 🟡 YEL:  5  │  │        ╱─│  ● ●  ●        │──╲          │ │
│  │ 🟢 GRN: 73  │  │      ╱   │    ●  ●        │   ╲         │ │
│  │            │  │    ╱     ╭─────────────────╮    ╲        │ │
│  │ ────────   │  │  ╱ MEO  │  ● ★ ●  ●●  ●   │     ╲       │ │
│  │             │  │ │ 10k   │  ●    ●  ●●     │      │      │ │
│  │ DISTANCE:  │  │ │       ╭─────────────────╮│      │      │ │
│  │ 589.7 KM   │  │ │ LEO  │● ● ● ● ● ● ● ● ││      │      │ │
│  │            │  │ │ 2k   │●  ●  RED  ●  ●  ││      │      │ │
│  │ ID: DEB-..│  │ │       ╰─────────────────╯│      │      │ │
│  │            │  │ │          (EARTH)        │      │      │ │
│  │ Pc:2.1e-5 │  │  │                         │     ╱       │ │
│  │            │  │   ╰─────────────────────────────╱        │ │
│  │            │  │     ★ = Primary (SENTINEL-X1)            │ │
│  │ 🔴 WARNING!│  │     ● = Debris (Safe/Caution/Critical)   │ │
│  │            │  │     Red Line = Conjunction               │ │
│  │            │  │                                            │ │
│  │            │  │  Drag: Rotate | Scroll: Zoom | RClick:Pan│ │
│  └────────────┘  └────────────────────────────────────────────┘ │
│                                                                  │
└──────────────────────────────────────────────────────────────────┘
```

---

## System Update Cycle (20Hz / 50ms)

```
T=0ms
├─ Update all positions
├─ Calculate all distances (O(n²))
├─ Compute probabilities
├─ Classify risks
├─ Generate alerts
├─ Prepare output
└─ Emit WebSocket update
     ↓
T=50ms → Next cycle
     ↓
T=100ms
├─ (repeat)
     ↓
T=150ms → (repeat)
     ↓
... (continuous at 20Hz)

Performance breakdown (per cycle):
├─ Position updates: ~5ms
├─ Distance calculations: ~10ms
├─ Risk analysis: ~15ms
├─ Classification: ~5ms
├─ Output preparation: ~10ms
└─ WebSocket emit: ~5ms
   Total: ~50ms (meets 20Hz target)
```

---

**Visual System Overview Complete** 🎯

For more details, see:
- [ARCHITECTURE.md](ARCHITECTURE.md) - Component details
- [SYSTEM_GUIDE.md](SYSTEM_GUIDE.md) - Integration guide
- [API_REFERENCE.py](API_REFERENCE.py) - Code examples
