"""
🛰️ STMS API Test Suite
Test the Space Traffic Management System endpoints
"""

import requests
import json
import time
from datetime import datetime

BASE_URL = "http://localhost:5000"

class Colors:
    GREEN = '\033[92m'
    RED = '\033[91m'
    YELLOW = '\033[93m'
    BLUE = '\033[94m'
    END = '\033[0m'

def test_health_check():
    """Test health check endpoint"""
    print(f"\n{Colors.BLUE}[TEST] Health Check{Colors.END}")
    try:
        response = requests.get(f"{BASE_URL}/api/health")
        data = response.json()
        
        if response.status_code == 200 and data['status'] == 'operational':
            print(f"{Colors.GREEN}✓ PASS{Colors.END}: System is operational")
            print(f"  Version: {data['version']}")
            print(f"  Timestamp: {data['timestamp']}")
        else:
            print(f"{Colors.RED}✗ FAIL{Colors.END}: Unexpected response")
    except Exception as e:
        print(f"{Colors.RED}✗ ERROR{Colors.END}: {str(e)}")

def test_ssa_analysis():
    """Test SSA analysis endpoint"""
    print(f"\n{Colors.BLUE}[TEST] SSA Analysis{Colors.END}")
    try:
        response = requests.get(f"{BASE_URL}/api/ssa/analysis")
        data = response.json()
        
        if response.status_code == 200 and data['status'] == 'success':
            print(f"{Colors.GREEN}✓ PASS{Colors.END}: Analysis retrieved")
            analysis = data['data']
            
            print(f"  Primary Asset: {analysis['primary_asset']}")
            print(f"  Min Miss Distance: {analysis['min_miss_distance_km']} km")
            print(f"  Risk Counts - RED: {analysis['risk_counts']['red']}, " +
                  f"YELLOW: {analysis['risk_counts']['yellow']}, " +
                  f"GREEN: {analysis['risk_counts']['green']}")
            
            if analysis['nearest_object']:
                nearest = analysis['nearest_object']
                print(f"  Nearest Object: {nearest['id']} at {nearest['distance']} km")
                print(f"  Risk Level: {nearest['class']['level']}")
                print(f"  Collision Probability: {nearest['class']['probability']}")
            
            if analysis['active_alerts']:
                print(f"  Active Alerts: {len(analysis['active_alerts'])}")
                for alert in analysis['active_alerts'][:2]:
                    print(f"    - {alert['message']}")
        else:
            print(f"{Colors.RED}✗ FAIL{Colors.END}: {data}")
    except Exception as e:
        print(f"{Colors.RED}✗ ERROR{Colors.END}: {str(e)}")

def test_conjunctions():
    """Test conjunction events endpoint"""
    print(f"\n{Colors.BLUE}[TEST] Conjunction Events{Colors.END}")
    try:
        response = requests.get(f"{BASE_URL}/api/ssa/conjunction")
        data = response.json()
        
        if response.status_code == 200 and data['status'] == 'success':
            print(f"{Colors.GREEN}✓ PASS{Colors.END}: Conjunctions retrieved")
            events = data['conjunction_events']
            
            print(f"  Total Conjunction Events: {len(events)}")
            print(f"  Showing top 5 closest approaches:")
            
            for i, event in enumerate(events[:5], 1):
                print(f"    {i}. {event['debris_id']}")
                print(f"       Distance: {event['distance_km']} km")
                print(f"       Risk Level: {event['risk_level']}")
                print(f"       Probability: {event['probability']}")
        else:
            print(f"{Colors.RED}✗ FAIL{Colors.END}: {data}")
    except Exception as e:
        print(f"{Colors.RED}✗ ERROR{Colors.END}: {str(e)}")

def test_alerts():
    """Test alerts endpoint"""
    print(f"\n{Colors.BLUE}[TEST] Alert History{Colors.END}")
    try:
        response = requests.get(f"{BASE_URL}/api/ssa/alerts")
        data = response.json()
        
        if response.status_code == 200 and data['status'] == 'success':
            print(f"{Colors.GREEN}✓ PASS{Colors.END}: Alerts retrieved")
            print(f"  Total Alerts: {data['total_alerts']}")
            print(f"  Recent Alerts Count: {len(data['recent_alerts'])}")
            
            if data['recent_alerts']:
                print(f"  Latest Alert:")
                latest = data['recent_alerts'][0]
                print(f"    - {latest['message']}")
                print(f"    - Distance: {latest['distance']} km")
                print(f"    - Timestamp: {latest['timestamp']}")
        else:
            print(f"{Colors.RED}✗ FAIL{Colors.END}: {data}")
    except Exception as e:
        print(f"{Colors.RED}✗ ERROR{Colors.END}: {str(e)}")

def test_primary_asset():
    """Test primary asset endpoint"""
    print(f"\n{Colors.BLUE}[TEST] Primary Asset Telemetry{Colors.END}")
    try:
        response = requests.get(f"{BASE_URL}/api/ssa/primary")
        data = response.json()
        
        if response.status_code == 200 and data['status'] == 'success':
            print(f"{Colors.GREEN}✓ PASS{Colors.END}: Primary asset data retrieved")
            primary = data['primary_asset']
            
            print(f"  Asset ID: {primary['id']}")
            elements = primary['elements']
            print(f"  Position: ({elements['position']['x']:.2f}, " +
                  f"{elements['position']['y']:.2f}, " +
                  f"{elements['position']['z']:.2f})")
            print(f"  Range: {elements['range']:.2f} km")
            print(f"  Velocity: {elements['velocity_magnitude']:.4f} km/s")
        else:
            print(f"{Colors.RED}✗ FAIL{Colors.END}: {data}")
    except Exception as e:
        print(f"{Colors.RED}✗ ERROR{Colors.END}: {str(e)}")

def test_performance():
    """Test API response times"""
    print(f"\n{Colors.BLUE}[TEST] Performance Analysis{Colors.END}")
    endpoints = [
        '/api/health',
        '/api/ssa/analysis',
        '/api/ssa/conjunction',
        '/api/ssa/alerts',
        '/api/ssa/primary'
    ]
    
    print(f"  Measuring response times (10 requests each):")
    
    for endpoint in endpoints:
        times = []
        for _ in range(10):
            start = time.time()
            try:
                requests.get(f"{BASE_URL}{endpoint}")
                elapsed = (time.time() - start) * 1000  # ms
                times.append(elapsed)
            except:
                pass
        
        if times:
            avg_time = sum(times) / len(times)
            min_time = min(times)
            max_time = max(times)
            
            status = Colors.GREEN if avg_time < 100 else Colors.YELLOW
            print(f"  {status}{endpoint:25} Avg: {avg_time:6.2f}ms " +
                  f"Min: {min_time:6.2f}ms Max: {max_time:6.2f}ms{Colors.END}")

def test_data_quality():
    """Test data quality and consistency"""
    print(f"\n{Colors.BLUE}[TEST] Data Quality Check{Colors.END}")
    
    try:
        response = requests.get(f"{BASE_URL}/api/ssa/analysis")
        data = response.json()['data']
        
        print(f"  Validation Checks:")
        
        # Check 1: Risk counts sum to traffic count
        total_risk = (data['risk_counts']['red'] + 
                     data['risk_counts']['yellow'] + 
                     data['risk_counts']['green'])
        expected = data['traffic_count']
        
        if total_risk == expected:
            print(f"  {Colors.GREEN}✓{Colors.END} Risk counts valid (sum: {total_risk})")
        else:
            print(f"  {Colors.RED}✗{Colors.END} Risk count mismatch ({total_risk} vs {expected})")
        
        # Check 2: Minimum distance is positive
        if data['min_miss_distance_km'] > 0:
            print(f"  {Colors.GREEN}✓{Colors.END} Minimum distance valid ({data['min_miss_distance_km']} km)")
        else:
            print(f"  {Colors.RED}✗{Colors.END} Invalid minimum distance")
        
        # Check 3: Timestamp format
        try:
            datetime.fromisoformat(data['timestamp'].replace('Z', '+00:00'))
            print(f"  {Colors.GREEN}✓{Colors.END} Timestamp format valid")
        except:
            print(f"  {Colors.RED}✗{Colors.END} Invalid timestamp format")
        
        # Check 4: Probability values
        if data['nearest_object'] and 0 <= data['nearest_object']['probability'] <= 1:
            print(f"  {Colors.GREEN}✓{Colors.END} Probability values valid")
        else:
            print(f"  {Colors.YELLOW}~{Colors.END} Probability check inconclusive")
            
    except Exception as e:
        print(f"  {Colors.RED}✗ ERROR{Colors.END}: {str(e)}")

def run_all_tests():
    """Run all tests"""
    print(f"\n{Colors.BLUE}{'='*60}")
    print(f"🛰️  STMS API Test Suite")
    print(f"{'='*60}{Colors.END}")
    
    try:
        # Check if server is running
        requests.get(f"{BASE_URL}/api/health", timeout=2)
    except:
        print(f"\n{Colors.RED}✗ ERROR: Server not running at {BASE_URL}{Colors.END}")
        print(f"  Start the server with: python app.py")
        return
    
    test_health_check()
    test_ssa_analysis()
    test_conjunctions()
    test_alerts()
    test_primary_asset()
    test_performance()
    test_data_quality()
    
    print(f"\n{Colors.BLUE}{'='*60}")
    print(f"✓ Test Suite Complete")
    print(f"{'='*60}{Colors.END}\n")

if __name__ == '__main__':
    run_all_tests()
