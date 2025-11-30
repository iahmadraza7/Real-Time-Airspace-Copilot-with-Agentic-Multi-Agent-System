"""

MCP Server for Airspace Copilot

Exposes flight data through Model Context Protocol tools

"""

from fastapi import FastAPI, HTTPException

from fastapi.middleware.cors import CORSMiddleware

from pydantic import BaseModel

from typing import Optional, List, Dict, Any

import json

import os

from datetime import datetime

app = FastAPI(title="Airspace Copilot MCP Server")

# Enable CORS

app.add_middleware(

    CORSMiddleware,

    allow_origins=["*"],

    allow_credentials=True,

    allow_methods=["*"],

    allow_headers=["*"],

)

# Configuration

SNAPSHOTS_DIR = "data/snapshots"

ALERTS_FILE = "data/alerts.json"

os.makedirs(SNAPSHOTS_DIR, exist_ok=True)

os.makedirs("data", exist_ok=True)

# Request Models

class RegionQuery(BaseModel):

    region_name: str

class CallsignQuery(BaseModel):

    callsign: str

class ICAO24Query(BaseModel):

    icao24: str

class AlertData(BaseModel):

    icao24: str

    callsign: Optional[str] = None

    reason: str

    severity: str = "medium"

    timestamp: Optional[str] = None

# Helper Functions

def load_snapshot(region_name: str) -> Dict[str, Any]:

    """Load the latest snapshot for a region"""

    snapshot_path = f"{SNAPSHOTS_DIR}/{region_name}_latest.json"

    if os.path.exists(snapshot_path):

        try:

            with open(snapshot_path, 'r') as f:

                return json.load(f)

        except Exception as e:

            print(f"Error loading snapshot: {e}")

            return {"flights": [], "timestamp": None, "region_name": region_name}

    return {"flights": [], "timestamp": None, "region_name": region_name}

def load_all_snapshots() -> List[Dict[str, Any]]:

    """Load all available region snapshots"""

    snapshots = []

    for filename in os.listdir(SNAPSHOTS_DIR):

        if filename.endswith("_latest.json"):

            region_name = filename.replace("_latest.json", "")

            snapshots.append(load_snapshot(region_name))

    return snapshots

def load_alerts() -> List[Dict[str, Any]]:

    """Load active alerts from file"""

    if os.path.exists(ALERTS_FILE):

        try:

            with open(ALERTS_FILE, 'r') as f:

                return json.load(f)

        except:

            return []

    return []

def save_alert(alert: Dict[str, Any]):

    """Save a new alert to the alerts file"""

    alerts = load_alerts()

    alerts.append(alert)

    with open(ALERTS_FILE, 'w') as f:

        json.dump(alerts, f, indent=2)

# Root Endpoint

@app.get("/")

def root():

    return {

        "name": "Airspace Copilot MCP Server",

        "version": "1.0.0",

        "status": "operational",

        "tools": [

            "flights.list_region_snapshot",

            "flights.get_by_callsign",

            "flights.get_by_icao24",

            "alerts.list_active",

            "alerts.add"

        ]

    }

# MCP Tools

@app.post("/tools/flights.list_region_snapshot")

def list_region_snapshot(query: RegionQuery):

    """

    Get all flights in a specific region

    

    Args:

        query: RegionQuery with region_name (e.g., "region1", "region2", "region3")

    

    Returns:

        JSON with flights array and metadata

    """

    snapshot = load_snapshot(query.region_name)

    flights = snapshot.get("flights", [])

    return {

        "success": True,

        "region": query.region_name,

        "region_name": snapshot.get("region_name", query.region_name),

        "flights": flights,

        "count": len(flights),

        "timestamp": snapshot.get("timestamp"),

        "last_updated": snapshot.get("last_updated")

    }

@app.post("/tools/flights.get_by_callsign")

def get_by_callsign(query: CallsignQuery):

    """

    Find a flight by its callsign

    

    Args:

        query: CallsignQuery with callsign (e.g., "THY4KZ")

    

    Returns:

        Flight data if found, or error message

    """

    callsign = query.callsign.strip().upper()

    all_snapshots = load_all_snapshots()

    for snapshot in all_snapshots:

        flights = snapshot.get("flights", [])

        for flight in flights:

            if flight.get("callsign", "").strip().upper() == callsign:

                return {

                    "success": True,

                    "found": True,

                    "flight": flight,

                    "region": snapshot.get("region_id", "unknown"),

                    "timestamp": snapshot.get("timestamp")

                }

    return {

        "success": True,

        "found": False,

        "callsign": callsign,

        "message": f"Flight with callsign {callsign} not found in current snapshots"

    }

@app.post("/tools/flights.get_by_icao24")

def get_by_icao24(query: ICAO24Query):

    """

    Find a flight by its ICAO24 address

    

    Args:

        query: ICAO24Query with icao24 (e.g., "4baa1a")

    

    Returns:

        Flight data if found, or error message

    """

    icao24 = query.icao24.strip().lower()

    all_snapshots = load_all_snapshots()

    for snapshot in all_snapshots:

        flights = snapshot.get("flights", [])

        for flight in flights:

            if flight.get("icao24", "").strip().lower() == icao24:

                return {

                    "success": True,

                    "found": True,

                    "flight": flight,

                    "region": snapshot.get("region_id", "unknown"),

                    "timestamp": snapshot.get("timestamp")

                }

    return {

        "success": True,

        "found": False,

        "icao24": icao24,

        "message": f"Flight with ICAO24 {icao24} not found in current snapshots"

    }

@app.get("/tools/alerts.list_active")

def list_active_alerts():

    """

    Get all active flight anomaly alerts

    

    Returns:

        List of active alerts

    """

    alerts = load_alerts()

    return {

        "success": True,

        "alerts": alerts,

        "count": len(alerts),

        "timestamp": datetime.utcnow().isoformat()

    }

@app.post("/tools/alerts.add")

def add_alert(alert: AlertData):

    """

    Add a new anomaly alert

    

    Args:

        alert: AlertData with icao24, callsign, reason, severity

    

    Returns:

        Confirmation message

    """

    alert_dict = {

        "icao24": alert.icao24,

        "callsign": alert.callsign,

        "reason": alert.reason,

        "severity": alert.severity,

        "timestamp": alert.timestamp or datetime.utcnow().isoformat()

    }

    save_alert(alert_dict)

    return {

        "success": True,

        "message": "Alert added successfully",

        "alert": alert_dict

    }

# Health Check

@app.get("/health")

def health_check():

    """Health check endpoint"""

    snapshot_count = len([f for f in os.listdir(SNAPSHOTS_DIR) if f.endswith("_latest.json")])

    return {

        "status": "healthy",

        "snapshots_available": snapshot_count,

        "timestamp": datetime.utcnow().isoformat()

    }

if __name__ == "__main__":

    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8001)

