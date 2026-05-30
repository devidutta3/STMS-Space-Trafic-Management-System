import math
import random
import time
import json
from flask import Flask, render_template, jsonify, request
from flask_socketio import SocketIO, emit
from datetime import datetime

app = Flask(__name__)
app.config['SECRET_KEY'] = 'space-traffic-secret-2024'
socketio = SocketIO(app, cors_allowed_origins="*")

# ============================================================================
#  🛰️ SATELLITE & DEBRIS DATA INGESTION LAYER
# ============================================================================
class SpaceObject:
    """Represents a satellite or debris object in orbit with ephemeris data"""
    def __init__(self, obj_id, orbit_type, radius, speed, mass=None, rcs=None, is_main=False):
        self.id = obj_id
        self.orbit_type = orbit_type  # 'LEO', 'MEO', 'HEO', 'GEO'
        self.radius = radius  # Orbital radius (normalized units)
        self.speed = speed    # Angular velocity
        self.is_main = is_main
        self.mass = mass or random.uniform(100, 5000)  # kg
        self.rcs = rcs or random.uniform(0.01, 10)     # Radar Cross Section (m²)
        
        # Orbital elements
        self.angle = random.uniform(0, math.pi * 2)
        self.tilt = random.uniform(-0.25, 0.25)
        self.eccentricity = random.uniform(0, 0.05) if not is_main else 0.001
        
        # Position state
        self.x, self.y, self.z = 0, 0, 0
        self.vx, self.vy, self.vz = 0, 0, 0  # Velocity components
        
        # Maneuver capability
        self.is_maneuverable = is_main or random.random() > 0.95
        
    def update_position(self):
        """Propagate orbital position using simplified SGP4 approximation"""
        self.angle += self.speed
        
        # Apply eccentricity perturbation
        rad_factor = 1 + self.eccentricity * math.cos(self.angle)
        
        # Cartesian coordinates
        self.x = math.cos(self.angle) * self.radius * rad_factor
        self.z = math.sin(self.angle) * self.radius * rad_factor
        self.y = math.sin(self.angle) * self.tilt * self.radius
        
        # Simple velocity calculation
        self.vx = -math.sin(self.angle) * self.speed * self.radius
        self.vy = math.cos(self.angle) * self.tilt * self.speed * self.radius
        self.vz = math.cos(self.angle) * self.speed * self.radius
        
        return {
            "id": self.id,
            "x": self.x, "y": self.y, "z": self.z,
            "vx": self.vx, "vy": self.vy, "vz": self.vz,
            "orbit_type": self.orbit_type,
            "isMain": self.is_main,
            "mass": self.mass,
            "rcs": self.rcs
        }

# ============================================================================
#  🔧 ORBIT PROCESSING ENGINE
# ============================================================================
class OrbitProcessingEngine:
    """Processes raw satellite ephemeris data into standardized orbit elements"""
    
    @staticmethod
    def calculate_orbital_elements(obj_data):
        """Convert Cartesian coords to Keplerian orbital elements"""
        x, y, z = obj_data['x'], obj_data['y'], obj_data['z']
        vx, vy, vz = obj_data['vx'], obj_data['vy'], obj_data['vz']
        
        # Simplified: just return raw + computed metrics
        r = math.sqrt(x**2 + y**2 + z**2)
        v = math.sqrt(vx**2 + vy**2 + vz**2)
        
        return {
            "position": {"x": x, "y": y, "z": z},
            "velocity": {"vx": vx, "vy": vy, "vz": vz},
            "range": r,
            "velocity_magnitude": v,
            "latitude": math.atan2(y, math.sqrt(x**2 + z**2)) * 180 / math.pi,
            "longitude": math.atan2(z, x) * 180 / math.pi
        }

# ============================================================================
#  📡 PROXIMITY DETECTION LOGIC
# ============================================================================
class ProximityDetector:
    """Detects close approaches between space objects"""
    
    SAFE_DISTANCE = 10.0      # km (normalized)
    WARNING_THRESHOLD = 6.0    # km
    DANGER_THRESHOLD = 3.8     # km
    
    @staticmethod
    def calculate_distance(obj1_pos, obj2_pos):
        """Euclidean distance in 3D"""
        dx = obj1_pos['x'] - obj2_pos['x']
        dy = obj1_pos['y'] - obj2_pos['y']
        dz = obj1_pos['z'] - obj2_pos['z']
        return math.sqrt(dx*dx + dy*dy + dz*dz)
    
    @staticmethod
    def calculate_relative_velocity(obj1, obj2):
        """Relative velocity vector"""
        dvx = obj1['vx'] - obj2['vx']
        dvy = obj1['vy'] - obj2['vy']
        dvz = obj1['vz'] - obj2['vz']
        return math.sqrt(dvx*dvx + dvy*dvy + dvz*dvz)
    
    @staticmethod
    def predict_closest_approach(primary, debris):
        """Estimate time to closest approach"""
        dx = debris['x'] - primary['x']
        dy = debris['y'] - primary['y']
        dz = debris['z'] - primary['z']
        
        dvx = debris['vx'] - primary['vx']
        dvy = debris['vy'] - primary['vy']
        dvz = debris['vz'] - primary['vz']
        
        # Simple linear approximation
        dot_product = dx*dvx + dy*dvy + dz*dvz
        vel_mag_sq = dvx*dvx + dvy*dvy + dvz*dvz
        
        if vel_mag_sq < 1e-6:
            return 0
        
        tca = -dot_product / vel_mag_sq
        return max(0, tca)

# ============================================================================
#  ⚠️ COLLISION RISK ANALYZER
# ============================================================================
class CollisionRiskAnalyzer:
    """Advanced collision probability and risk metrics"""
    
    @staticmethod
    def calculate_hard_body_radius(obj_data):
        """Calculate collision sphere based on RCS and object type"""
        rcs = obj_data.get('rcs', 0.5)
        # Simplified: RCS to radius conversion
        return 0.01 + (rcs ** 0.5) * 0.02
    
    @staticmethod
    def calculate_probability_of_collision(distance, uncertainty=0.15):
        """
        Gaussian collision probability model
        Based on Alfano conjunction assessment (Pc calculation)
        """
        if distance < 0.1:
            return 0.99
        
        sigma = uncertainty
        exp_term = -(distance ** 2) / (2 * sigma ** 2)
        
        # Gaussian probability
        return (1 / (sigma * math.sqrt(2 * math.pi))) * math.exp(exp_term)
    
    @staticmethod
    def calculate_mahalanobis_distance(state_vector, covariance=0.2):
        """Statistical distance metric for conjunction assessment"""
        # Simplified: use Euclidean with uncertainty factor
        return state_vector / (1 + covariance)

# ============================================================================
#  🎯 RISK CLASSIFICATION ENGINE
# ============================================================================
class RiskClassifier:
    """Classifies collision risk into distinct categories"""
    
    # Risk thresholds (in normalized units, ~km)
    DANGER_LIMIT = 3.8      # HIGH risk
    WARNING_THRESHOLD = 6.0 # MEDIUM risk
    SAFE_LIMIT = 10.0       # LOW risk
    
    # Probability thresholds
    PC_CRITICAL = 1e-4
    PC_MODERATE = 1e-6
    PC_LOW = 1e-8
    
    @staticmethod
    def classify_risk(distance, probability, relative_velocity):
        """
        Risk Classification Logic:
        
        Distance > Safe Limit → LOW risk
        Distance ≈ Threshold → MEDIUM risk
        Distance < Danger Limit → HIGH risk
        """
        
        if distance < RiskClassifier.DANGER_LIMIT:
            risk_level = "HIGH"
            risk_code = "RED"
            risk_score = 9 + min(1, (RiskClassifier.DANGER_LIMIT - distance) / 0.5)
        elif distance < RiskClassifier.WARNING_THRESHOLD:
            risk_level = "MEDIUM"
            risk_code = "YELLOW"
            risk_score = 5 + (RiskClassifier.WARNING_THRESHOLD - distance) / RiskClassifier.WARNING_THRESHOLD * 4
        else:
            risk_level = "LOW"
            risk_code = "GREEN"
            risk_score = max(0, 5 - (distance - RiskClassifier.WARNING_THRESHOLD) / 2)
        
        # Adjust score based on collision probability
        if probability > RiskClassifier.PC_CRITICAL:
            risk_score = min(10, risk_score + 2)
        
        return {
            "level": risk_level,
            "code": risk_code,
            "score": round(risk_score, 2),
            "distance_km": round(distance * 140.5, 1),
            "probability": probability,
            "relative_velocity": round(relative_velocity, 3),
            "action_required": risk_level != "LOW"
        }

# ============================================================================
#  📊 SPACE SITUATIONAL AWARENESS (SSA) ENGINE - MAIN ORCHESTRATOR
# ============================================================================
class SSAEngine:
    """Main orchestrator combining all analysis modules"""
    
    def __init__(self):
        self.primary_asset = SpaceObject(
            "SENTINEL-X1", "MEO", 16, 0.004, 
            mass=2500, rcs=3.5, is_main=True
        )
        
        self.debris_field = []
        self.initialize_debris()
        
        self.orbit_engine = OrbitProcessingEngine()
        self.proximity_detector = ProximityDetector()
        self.risk_analyzer = CollisionRiskAnalyzer()
        self.risk_classifier = RiskClassifier()
        
        self.alert_history = []
        self.conjunction_events = []
        
        # Satellite selection support
        self.available_satellites = {}
        self.initialize_satellite_catalog()
        self.selected_satellite = "SENTINEL-X1"
    
    def initialize_satellite_catalog(self):
        """Create catalog of available satellites to monitor"""
        self.available_satellites = {
            "SENTINEL-X1": {"type": "MEO", "radius": 16, "speed": 0.004, "mass": 2500, "rcs": 3.5},
            "GPS-IIA-21": {"type": "MEO", "radius": 16, "speed": 0.004, "mass": 2000, "rcs": 2.5},
            "GLONASS-M": {"type": "MEO", "radius": 15, "speed": 0.0042, "mass": 1900, "rcs": 2.3},
            "GALILEO-SAT": {"type": "MEO", "radius": 16.5, "speed": 0.0038, "mass": 2150, "rcs": 2.8},
            "ISS-TRACKER": {"type": "LEO", "radius": 10, "speed": 0.008, "mass": 420000, "rcs": 110},
            "COPERNICUS-1": {"type": "LEO", "radius": 10.5, "speed": 0.0078, "mass": 5400, "rcs": 8},
            "NOAA-20": {"type": "LEO", "radius": 10.2, "speed": 0.0077, "mass": 3500, "rcs": 5},
            "HUBBLE-SPACE": {"type": "LEO", "radius": 10.4, "speed": 0.0076, "mass": 11600, "rcs": 12}
        }
    
    def set_selected_satellite(self, satellite_id):
        """Change the active satellite to monitor"""
        if satellite_id in self.available_satellites:
            self.selected_satellite = satellite_id
            sat_params = self.available_satellites[satellite_id]
            
            # Create new primary asset with selected satellite parameters
            self.primary_asset = SpaceObject(
                satellite_id,
                sat_params["type"],
                sat_params["radius"],
                sat_params["speed"],
                mass=sat_params["mass"],
                rcs=sat_params["rcs"],
                is_main=True
            )
            return True
        return False
    
    def get_available_satellites(self):
        """Return list of available satellites with their parameters"""
        return [
            {
                "id": sat_id,
                "name": sat_id,
                "type": params["type"],
                "mass": params["mass"],
                "rcs": params["rcs"]
            }
            for sat_id, params in self.available_satellites.items()
        ]
    
    def initialize_debris(self):
        """Populate debris field with realistic distribution"""
        orbit_specs = {
            'LEO': [10, 0.008],
            'MEO': [16, 0.004],
            'HEO': [24, 0.002],
            'GEO': [32, 0.001]
        }
        
        for i in range(80):
            orbit_type = random.choice(list(orbit_specs.keys()))
            radius, speed = orbit_specs[orbit_type]
            
            self.debris_field.append(
                SpaceObject(
                    f"DEB-{random.randint(1000, 9999)}",
                    orbit_type,
                    radius + random.uniform(-1, 1),
                    speed * random.uniform(0.8, 1.2)
                )
            )
    
    def run_complete_analysis(self):
        """Execute full analysis pipeline"""
        
        # Step 1: Update primary asset position
        primary_data = self.primary_asset.update_position()
        primary_elements = self.orbit_engine.calculate_orbital_elements(primary_data)
        
        # Step 2-4: Process all debris and perform proximity detection
        analysis_results = {
            "timestamp": datetime.now().isoformat(),
            "primary": {
                "id": primary_data['id'],
                "elements": primary_elements,
                "data": primary_data
            },
            "conjunctions": [],
            "risk_summary": {"red": 0, "yellow": 0, "green": 0},
            "minimum_miss_distance": 999.0,
            "nearest_object": None,
            "alerts": [],
            "all_traffic": []
        }
        
        # Analyze each debris object
        for debris in self.debris_field:
            debris_data = debris.update_position()
            debris_elements = self.orbit_engine.calculate_orbital_elements(debris_data)
            
            # Proximity Detection
            distance = self.proximity_detector.calculate_distance(primary_data, debris_data)
            rel_velocity = self.proximity_detector.calculate_relative_velocity(primary_data, debris_data)
            tca = self.proximity_detector.predict_closest_approach(primary_data, debris_data)
            
            # Risk Analysis
            collision_prob = self.risk_analyzer.calculate_probability_of_collision(distance)
            
            # Risk Classification
            risk_class = self.risk_classifier.classify_risk(distance, collision_prob, rel_velocity)
            
            # Update counters
            analysis_results["risk_summary"][risk_class["code"].lower()] += 1
            
            # Track minimum distance
            if distance < analysis_results["minimum_miss_distance"]:
                analysis_results["minimum_miss_distance"] = distance
                analysis_results["nearest_object"] = {
                    "id": debris.id,
                    "distance": distance,
                    "probability": collision_prob,
                    "class": risk_class
                }
            
            # Generate alerts for HIGH risk
            if risk_class["level"] == "HIGH":
                alert = {
                    "timestamp": analysis_results["timestamp"],
                    "debris_id": debris.id,
                    "distance": risk_class["distance_km"],
                    "probability": risk_class["probability"],
                    "message": f"⚠️ COLLISION WARNING: {debris.id} at {risk_class['distance_km']} km"
                }
                analysis_results["alerts"].append(alert)
                self.alert_history.append(alert)
            
            # Store traffic data
            analysis_results["all_traffic"].append({
                "id": debris_data['id'],
                "data": debris_data,
                "risk": risk_class,
                "elements": debris_elements
            })
        
        # Step 5-6: Prepare visualization & dashboard data
        analysis_results["visualization"] = {
            "primary_position": primary_data,
            "traffic_positions": [t['data'] for t in analysis_results["all_traffic"]],
            "high_risk_objects": [
                t for t in analysis_results["all_traffic"] 
                if t['risk']['code'] == 'RED'
            ]
        }
        
        return analysis_results

# Initialize the SSA Engine
ssa_engine = SSAEngine()

# ============================================================================
#  🌐 REST API ENDPOINTS
# ============================================================================

@app.route('/')
def index():
    """Serve main dashboard"""
    return render_template('index.html')

@app.route('/api/health', methods=['GET'])
def health():
    """Health check endpoint"""
    return jsonify({
        "status": "operational",
        "version": "1.0.0",
        "timestamp": datetime.now().isoformat()
    })

@app.route('/api/ssa/analysis', methods=['GET'])
def get_ssa_analysis():
    """Get current SSA analysis snapshot"""
    result = ssa_engine.run_complete_analysis()
    
    # Clean response for API
    return jsonify({
        "status": "success",
        "data": {
            "timestamp": result["timestamp"],
            "primary_asset": result["primary"]["id"],
            "min_miss_distance_km": round(result["minimum_miss_distance"] * 140.5, 1),
            "nearest_object": result["nearest_object"],
            "risk_counts": result["risk_summary"],
            "active_alerts": result["alerts"][:5],  # Last 5 alerts
            "traffic_count": len(result["all_traffic"])
        }
    })

@app.route('/api/ssa/conjunction', methods=['GET'])
def get_conjunctions():
    """Get current conjunction events"""
    result = ssa_engine.run_complete_analysis()
    
    conjunctions = [
        {
            "debris_id": t['id'],
            "distance_km": t['risk']['distance_km'],
            "relative_velocity": t['risk']['relative_velocity'],
            "probability": t['risk']['probability'],
            "risk_level": t['risk']['level']
        }
        for t in result["all_traffic"]
        if t['risk']['level'] in ['HIGH', 'MEDIUM']
    ]
    
    return jsonify({
        "status": "success",
        "conjunction_events": sorted(
            conjunctions, 
            key=lambda x: x['distance_km']
        )[:10]  # Top 10 closest approaches
    })

@app.route('/api/ssa/alerts', methods=['GET'])
def get_alerts():
    """Get alert history"""
    return jsonify({
        "status": "success",
        "total_alerts": len(ssa_engine.alert_history),
        "recent_alerts": ssa_engine.alert_history[-20:]  # Last 20
    })

@app.route('/api/ssa/primary', methods=['GET'])
def get_primary_asset():
    """Get primary satellite telemetry"""
    result = ssa_engine.run_complete_analysis()
    
    return jsonify({
        "status": "success",
        "primary_asset": result["primary"]
    })

# ============================================================================
#  SATELLITE SELECTION ENDPOINTS
# ============================================================================

@app.route('/api/satellites', methods=['GET'])
def get_satellites():
    """Get list of available satellites to monitor"""
    return jsonify({
        "status": "success",
        "satellites": ssa_engine.get_available_satellites(),
        "current_selection": ssa_engine.selected_satellite,
        "total_available": len(ssa_engine.available_satellites)
    })

@app.route('/api/satellites/search', methods=['GET'])
def search_satellites():
    """Search satellites by name/id"""
    query = request.args.get('q', '').upper()
    
    if not query:
        return jsonify({
            "status": "error",
            "message": "Search query required"
        }), 400
    
    results = [
        {
            "id": sat_id,
            "name": sat_id,
            "type": params["type"],
            "mass": params["mass"],
            "rcs": params["rcs"]
        }
        for sat_id, params in ssa_engine.available_satellites.items()
        if query in sat_id.upper()
    ]
    
    return jsonify({
        "status": "success",
        "query": query,
        "results": results,
        "count": len(results)
    })

@app.route('/api/satellites/select', methods=['POST'])
def select_satellite():
    """Select a satellite to monitor"""
    data = request.get_json()
    satellite_id = data.get('satellite_id', '').upper()
    
    if not satellite_id:
        return jsonify({
            "status": "error",
            "message": "Satellite ID required"
        }), 400
    
    if ssa_engine.set_selected_satellite(satellite_id):
        return jsonify({
            "status": "success",
            "message": f"Now monitoring {satellite_id}",
            "selected_satellite": ssa_engine.selected_satellite,
            "satellite_info": ssa_engine.available_satellites.get(satellite_id)
        })
    else:
        return jsonify({
            "status": "error",
            "message": f"Satellite {satellite_id} not found",
            "available": list(ssa_engine.available_satellites.keys())
        }), 404

@app.route('/api/satellites/current', methods=['GET'])
def get_current_satellite():
    """Get currently selected satellite"""
    sat_id = ssa_engine.selected_satellite
    return jsonify({
        "status": "success",
        "current_satellite": sat_id,
        "info": ssa_engine.available_satellites.get(sat_id)
    })

# ============================================================================
#  🔌 WEBSOCKET EVENTS (Real-time Streaming)
# ============================================================================

@socketio.on('connect')
def handle_connect():
    """Client connected - start streaming telemetry"""
    print(f"Client connected: {request.sid}")
    emit('connection_response', {'data': 'Connected to SSA Engine'})

@socketio.on('disconnect')
def handle_disconnect():
    """Client disconnected"""
    print(f"Client disconnected: {request.sid}")

@socketio.on('request_update')
def handle_update_request():
    """Client requested telemetry update"""
    result = ssa_engine.run_complete_analysis()
    
    emit('ssa_update', {
        "primary": result["primary"],
        "traffic": [t['data'] for t in result["all_traffic"]],
        "analysis": {
            "distance_km": round(result["minimum_miss_distance"] * 140.5, 1),
            "nearest_id": result["nearest_object"]["id"] if result["nearest_object"] else "N/A",
            "counts": result["risk_summary"],
            "timestamp": result["timestamp"],
            "alerts": result["alerts"]
        }
    })

# ============================================================================
#  🎬 BACKGROUND TELEMETRY STREAMING
# ============================================================================

def background_telemetry_stream():
    """Continuous telemetry broadcast at 20Hz"""
    while True:
        result = ssa_engine.run_complete_analysis()
        
        socketio.emit('ssa_update', {
            "primary": result["primary"],
            "traffic": [t['data'] for t in result["all_traffic"]],
            "analysis": {
                "distance_km": round(result["minimum_miss_distance"] * 140.5, 1),
                "nearest_id": result["nearest_object"]["id"] if result["nearest_object"] else "N/A",
                "counts": result["risk_summary"],
                "timestamp": result["timestamp"],
                "alerts": result["alerts"]
            },
            "risk_details": [
                {
                    "id": t['id'],
                    "distance": t['risk']['distance_km'],
                    "probability": t['risk']['probability'],
                    "code": t['risk']['code']
                }
                for t in result["all_traffic"]
            ]
        }, namespace='/')
        
        socketio.sleep(0.05)  # 20Hz update rate

# ============================================================================
#  🚀 APPLICATION ENTRY POINT
# ============================================================================

if __name__ == '__main__':
    print("[STMS] Space Traffic Management System v1.0.0")
    print("[STMS] Initialization Complete:")
    print("[STMS] - SSA Engine Online")
    print("[STMS] - Proximity Detector Active")
    print("[STMS] - Risk Analyzer Ready")
    print("[STMS] - Classification System Initialized")
    print("[STMS] - Telemetry Streaming @ 20Hz")
    print("[STMS] - Satellite Selection Enabled")
    print()
    print("Dashboard: http://localhost:5000")
    
    # Start background telemetry streaming
    socketio.start_background_task(background_telemetry_stream)
    
    # Run Flask-SocketIO server
    socketio.run(app, host='0.0.0.0', port=5000, debug=True, use_reloader=False)