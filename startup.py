#!/usr/bin/env python3

"""

Startup and testing utility for Airspace Copilot

"""

import subprocess

import time

import sys

import os

import requests

def check_port(port):

    """Check if a port is in use"""

    import socket

    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:

        return s.connect_ex(('localhost', port)) == 0

def wait_for_service(name, url, max_attempts=30):

    """Wait for a service to become available"""

    print(f"Waiting for {name} to start...", end='')

    for i in range(max_attempts):

        try:

            response = requests.get(url, timeout=2)

            if response.status_code == 200:

                print(" [OK]")

                return True

        except:

            pass

        print('.', end='', flush=True)

        time.sleep(1)

    print(" [FAIL]")

    return False

def start_services():

    """Start all services"""

    print("=" * 60)

    print("Starting Airspace Copilot Services")

    print("=" * 60)

    

    # Check Python version

    if sys.version_info < (3, 9):

        print("[ERROR] Python 3.9+ required")

        return False

    

    # Check if .env exists

    if not os.path.exists('.env'):

        print("[WARN] Warning: .env file not found")

        print("Creating template .env file...")

        with open('.env', 'w') as f:

            f.write("GROQ_API_KEY=your_groq_api_key_here\n")

            f.write("N8N_WEBHOOK_BASE=http://localhost:5678/webhook\n")

            f.write("MCP_SERVER_URL=http://localhost:8001\n")

        print("[OK] Created .env file. Please add your Groq API key.")

        return False

    

    # Create data directory

    os.makedirs("data/snapshots", exist_ok=True)

    print("[OK] Data directories created")

    

    processes = {}

    

    # Start MCP Server

    print("\n1. Starting MCP Server (port 8001)...")

    if check_port(8001):

        print("[WARN] Port 8001 already in use. Skipping MCP server.")

    else:

        processes['mcp'] = subprocess.Popen(

            [sys.executable, 'mcp_server.py'],

            stdout=subprocess.PIPE,

            stderr=subprocess.PIPE

        )

        if wait_for_service("MCP Server", "http://localhost:8001"):

            print("[OK] MCP Server running")

        else:

            print("[ERROR] MCP Server failed to start")

            return False

    

    # Start Data Fetcher

    print("\n2. Starting Data Fetcher...")

    processes['fetcher'] = subprocess.Popen(

        [sys.executable, 'data_fetcher.py'],

        stdout=subprocess.PIPE,

        stderr=subprocess.PIPE

    )

    print("[OK] Data Fetcher running")

    time.sleep(2)

    

    # Start Backend API

    print("\n3. Starting Backend API (port 8000)...")

    if check_port(8000):

        print("[WARN] Port 8000 already in use. Skipping backend.")

    else:

        processes['backend'] = subprocess.Popen(

            [sys.executable, 'backend_api.py'],

            stdout=subprocess.PIPE,

            stderr=subprocess.PIPE

        )

        if wait_for_service("Backend API", "http://localhost:8000"):

            print("[OK] Backend API running")

        else:

            print("[ERROR] Backend API failed to start")

            return False

    

    print("\n" + "=" * 60)

    print("[OK] All services started successfully!")

    print("=" * 60)

    print("\nService URLs:")

    print("  • MCP Server:    http://localhost:8001")

    print("  • Backend API:   http://localhost:8000")

    print("  • Health Check:  http://localhost:8000/api/health")

    print("\nPress Ctrl+C to stop all services")

    print("=" * 60)

    

    # Keep running until interrupted

    try:

        while True:

            time.sleep(1)

    except KeyboardInterrupt:

        print("\n\nStopping services...")

        for name, proc in processes.items():

            proc.terminate()

            print(f"[OK] Stopped {name}")

        print("Goodbye!")

    

    return True

def run_tests():

    """Run basic system tests"""

    print("=" * 60)

    print("Running System Tests")

    print("=" * 60)

    

    tests_passed = 0

    tests_failed = 0

    

    # Test 1: MCP Server Health

    print("\n1. Testing MCP Server...")

    try:

        response = requests.get("http://localhost:8001/", timeout=5)

        if response.status_code == 200:

            print("[OK] MCP Server is responding")

            tests_passed += 1

        else:

            print(f"[FAIL] MCP Server returned status {response.status_code}")

            tests_failed += 1

    except Exception as e:

        print(f"[FAIL] MCP Server not reachable: {e}")

        tests_failed += 1

    

    # Test 2: Backend Health

    print("\n2. Testing Backend API...")

    try:

        response = requests.get("http://localhost:8000/api/health", timeout=5)

        if response.status_code == 200:

            data = response.json()

            print(f"[OK] Backend is healthy: {data}")

            tests_passed += 1

        else:

            print(f"[FAIL] Backend returned status {response.status_code}")

            tests_failed += 1

    except Exception as e:

        print(f"[FAIL] Backend not reachable: {e}")

        tests_failed += 1

    

    # Test 3: Data Availability

    print("\n3. Testing Data Availability...")

    try:

        response = requests.post(

            "http://localhost:8001/tools/flights.list_region_snapshot",

            json={"region_name": "region1"},

            timeout=5

        )

        if response.status_code == 200:

            data = response.json()

            flight_count = data.get('count', 0)

            print(f"[OK] Data available: {flight_count} flights in region1")

            tests_passed += 1

        else:

            print(f"[FAIL] Data fetch failed with status {response.status_code}")

            tests_failed += 1

    except Exception as e:

        print(f"[FAIL] Data fetch error: {e}")

        tests_failed += 1

    

    # Test 4: Flight Tracking

    print("\n4. Testing Flight Tracking...")

    try:

        response = requests.post(

            "http://localhost:8000/api/track-flight",

            json={"flight_id": "TEST123", "label": "Test Flight"},

            timeout=10

        )

        if response.status_code == 200:

            print("[OK] Flight tracking endpoint working")

            tests_passed += 1

        else:

            print(f"[FAIL] Flight tracking returned status {response.status_code}")

            tests_failed += 1

    except Exception as e:

        print(f"[FAIL] Flight tracking error: {e}")

        tests_failed += 1

    

    # Test 5: Operations Snapshot

    print("\n5. Testing Operations Snapshot...")

    try:

        response = requests.get(

            "http://localhost:8000/api/ops-snapshot?region=region1",

            timeout=10

        )

        if response.status_code == 200:

            data = response.json()

            print(f"[OK] Operations snapshot: {data.get('total_flights', 0)} flights")

            tests_passed += 1

        else:

            print(f"[FAIL] Ops snapshot returned status {response.status_code}")

            tests_failed += 1

    except Exception as e:

        print(f"[FAIL] Ops snapshot error: {e}")

        tests_failed += 1

    

    print("\n" + "=" * 60)

    print(f"Tests Passed: {tests_passed}/{tests_passed + tests_failed}")

    print("=" * 60)

    

    return tests_failed == 0

def show_status():

    """Show status of all services"""

    print("=" * 60)

    print("Service Status")

    print("=" * 60)

    

    services = [

        ("MCP Server", "http://localhost:8001/", 8001),

        ("Backend API", "http://localhost:8000/", 8000),

    ]

    

    for name, url, port in services:

        if check_port(port):

            try:

                response = requests.get(url, timeout=2)

                print(f"[OK] {name:20s} RUNNING (port {port})")

            except:

                print(f"[WARN] {name:20s} PORT IN USE but not responding (port {port})")

        else:

            print(f"[OFF] {name:20s} NOT RUNNING (port {port})")

    

    # Check data files

    print("\nData Files:")

    snapshot_dir = "data/snapshots"

    if os.path.exists(snapshot_dir):

        files = os.listdir(snapshot_dir)

        print(f"[OK] {len(files)} snapshot files found")

        for f in files[:5]:  # Show first 5

            print(f"  - {f}")

    else:

        print("[FAIL] No snapshot directory found")

def main():

    """Main entry point"""

    if len(sys.argv) < 2:

        print("Usage:")

        print("  python startup.py start   - Start all services")

        print("  python startup.py test    - Run system tests")

        print("  python startup.py status  - Show service status")

        sys.exit(1)

    

    command = sys.argv[1]

    

    if command == "start":

        start_services()

    elif command == "test":

        if not run_tests():

            sys.exit(1)

    elif command == "status":

        show_status()

    else:

        print(f"Unknown command: {command}")

        sys.exit(1)

if __name__ == "__main__":

    main()

