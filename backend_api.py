"""

Main Backend API for Airspace Copilot

Integrates n8n, MCP, and Agentic Layer

"""

from fastapi import FastAPI, HTTPException

from fastapi.middleware.cors import CORSMiddleware

from pydantic import BaseModel

from typing import Optional, Dict, Any, List, Tuple

import json

import os

import requests

from datetime import datetime

# Import the agentic layer

from agentic_layer import copilot_crew

app = FastAPI(title="Airspace Copilot Backend API")

# Enable CORS

app.add_middleware(

    CORSMiddleware,

    allow_origins=["*"],

    allow_credentials=True,

    allow_methods=["*"],

    allow_headers=["*"],

)

# Configuration

N8N_WEBHOOK_BASE = os.getenv("N8N_WEBHOOK_BASE", "http://localhost:5678/webhook")

MCP_SERVER_URL = "http://localhost:8001"

DATA_DIR = "data/snapshots"

os.makedirs(DATA_DIR, exist_ok=True)

class TrackFlightRequest(BaseModel):

    flight_id: str

    label: Optional[str] = None

class ChatRequest(BaseModel):

    message: str

    flight_id: Optional[str] = None

    context: Optional[Dict] = None

def load_cached_snapshot(region: str) -> Optional[Dict]:

    """Load cached snapshot if API fails"""

    snapshot_path = f"{DATA_DIR}/{region}_latest.json"

    if os.path.exists(snapshot_path):

        with open(snapshot_path, 'r') as f:

            return json.load(f)

    return None

def detect_anomalies(flights: List[Dict]) -> Tuple[List[Dict], List[Dict]]:

    """

    Detect anomalies in flight data

    

    Returns:

        Tuple of (annotated_flights, anomalies_list)

    """

    anomalies = []

    

    for flight in flights:

        flight['anomalous'] = False

        reasons = []

        

        # Skip if on ground

        if flight.get('on_ground'):

            continue

        

        # Check altitude anomalies

        altitude = flight.get('geo_altitude')

        if altitude is not None:

            if altitude < 1000:

                reasons.append("Flying dangerously low (below 1000m)")

            elif altitude > 15000:

                reasons.append("Unusually high altitude (above 15000m)")

        

        # Check speed anomalies

        velocity = flight.get('velocity_mps')

        if velocity is not None:

            if velocity < 50:

                reasons.append("Abnormally low speed for airborne flight")

            elif velocity > 300:

                reasons.append("Extremely high speed")

        

        # Check vertical rate

        v_rate = flight.get('vertical_rate_mps')

        if v_rate is not None:

            if abs(v_rate) > 15:

                direction = "descending" if v_rate < 0 else "climbing"

                reasons.append(f"Rapid {direction} ({abs(v_rate):.1f} m/s)")

        

        if reasons:

            flight['anomalous'] = True

            anomalies.append({

                'icao24': flight.get('icao24'),

                'callsign': flight.get('callsign'),

                'reason': '; '.join(reasons),

                'latitude': flight.get('latitude'),

                'longitude': flight.get('longitude'),

                'altitude': altitude,

                'velocity': velocity

            })

    

    return flights, anomalies

@app.get("/")

def root():

    return {

        "name": "Airspace Copilot API",

        "version": "1.0.0",

        "status": "operational"

    }

@app.post("/api/track-flight")

async def track_flight(request: TrackFlightRequest):

    """

    Track a specific flight using agentic system

    

    Args:

        flight_id: Callsign or ICAO24

        label: Optional label for display

    

    Returns:

        Flight tracking data with AI-generated summary

    """

    flight_id = request.flight_id.strip()

    

    # Determine if it's a callsign or ICAO24

    # Simple heuristic: ICAO24 is typically 6 hex characters

    is_callsign = not (len(flight_id) == 6 and all(c in '0123456789abcdefABCDEF' for c in flight_id))

    

    # First try to get flight data from MCP

    try:

        if is_callsign:

            response = requests.post(

                f"{MCP_SERVER_URL}/tools/flights.get_by_callsign",

                json={"callsign": flight_id},

                timeout=10

            )

        else:

            response = requests.post(

                f"{MCP_SERVER_URL}/tools/flights.get_by_icao24",

                json={"icao24": flight_id},

                timeout=10

            )

        

        mcp_data = response.json()

        

        if mcp_data.get("found"):

            flight = mcp_data.get("flight")

            

            # Use agentic layer for intelligent summary

            try:

                agent_result = copilot_crew.track_flight(flight_id, is_callsign)

                summary = agent_result.get("summary", "Flight tracked successfully.")

            except Exception as e:

                print(f"Agent error: {e}")

                # Fallback summary

                alt = flight.get('geo_altitude', 0)

                speed = flight.get('velocity_mps', 0)

                summary = f"Your flight is at {alt:.0f}m altitude, traveling at {speed:.1f} m/s."

            

            return {

                "success": True,

                "flight": flight,

                "label": request.label,

                "summary": summary,

                "timestamp": datetime.utcnow().isoformat()

            }

        else:

            return {

                "success": False,

                "error": f"Flight {flight_id} not found in current data",

                "suggestion": "The flight may not be in the monitored regions or not currently airborne"

            }

    

    except Exception as e:

        print(f"Error tracking flight: {e}")

        return {

            "success": False,

            "error": "Unable to track flight at this time",

            "details": str(e)

        }

@app.get("/api/ops-snapshot")

async def get_ops_snapshot(region: str = "region1"):

    """

    Get operations view for a region with anomaly detection

    

    Args:

        region: Region identifier (region1, region2, region3)

    

    Returns:

        Region snapshot with flights and anomalies

    """

    # Try to get fresh data from n8n webhook

    try:

        webhook_url = f"{N8N_WEBHOOK_BASE}/latest-{region}"

        response = requests.get(webhook_url, timeout=5)

        

        if response.status_code == 200:

            data = response.json()

        else:

            # Fall back to cached data

            data = load_cached_snapshot(region)

            if not data:

                data = {"flights": [], "timestamp": None}

    except:

        # Use cached data

        data = load_cached_snapshot(region)

        if not data:

            data = {"flights": [], "timestamp": None}

    

    flights = data.get("flights", [])

    

    # Detect anomalies

    flights, anomalies = detect_anomalies(flights)

    

    # Use agentic layer for intelligent summary

    try:

        agent_result = copilot_crew.analyze_region(region)

        summary = agent_result.get("summary", 

            f"Region monitoring active. {len(flights)} flights detected, {len(anomalies)} anomalies.")

    except Exception as e:

        print(f"Agent error: {e}")

        summary = f"{region} has {len(flights)} flights. {len(anomalies)} flights flagged as anomalous."

    

    return {

        "region": region,

        "flights": flights,

        "anomalies": anomalies,

        "summary": summary,

        "total_flights": len(flights),

        "normal_flights": len([f for f in flights if not f.get('anomalous')]),

        "anomalous_flights": len(anomalies),

        "timestamp": data.get("timestamp"),

        "last_updated": datetime.utcnow().isoformat()

    }

@app.post("/api/chat")

async def chat_endpoint(request: ChatRequest):

    """

    Chat with the traveler support agent

    

    Args:

        message: User's question

        flight_id: Optional flight identifier for context

        context: Optional flight context data

    

    Returns:

        AI-generated response

    """

    try:

        # Use agentic layer to answer

        response = copilot_crew.answer_traveler_question(

            request.message,

            request.context

        )

        

        return {

            "success": True,

            "response": response,

            "timestamp": datetime.utcnow().isoformat()

        }

    

    except Exception as e:

        print(f"Chat error: {e}")

        return {

            "success": False,

            "response": "I'm having trouble processing your question right now. Please try again.",

            "error": str(e)

        }

@app.post("/api/save-snapshot")

def save_snapshot(data: Dict[str, Any]):

    """

    Save a snapshot from n8n workflow

    

    Expected format:

    {

        "region_id": "region1",

        "region_name": "Turkey Region",

        "flights": [...],

        ...

    }

    """

    try:

        region_id = data.get("region_id", "unknown")

        snapshot_path = f"{DATA_DIR}/{region_id}_latest.json"

        

        # Ensure directory exists

        os.makedirs(DATA_DIR, exist_ok=True)

        

        # Save snapshot

        with open(snapshot_path, 'w') as f:

            json.dump(data, f, indent=2)

        

        return {

            "success": True,

            "message": f"Snapshot saved for {region_id}",

            "path": snapshot_path

        }

    except Exception as e:

        raise HTTPException(status_code=500, detail=f"Error saving snapshot: {str(e)}")

@app.get("/api/health")

def health_check():

    """Health check endpoint"""

    # Check if MCP server is reachable

    mcp_status = "unknown"

    try:

        response = requests.get(f"{MCP_SERVER_URL}/", timeout=2)

        mcp_status = "online" if response.status_code == 200 else "offline"

    except:

        mcp_status = "offline"

    

    return {

        "status": "healthy",

        "timestamp": datetime.utcnow().isoformat(),

        "services": {

            "api": "online",

            "mcp_server": mcp_status

        }

    }

if __name__ == "__main__":

    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8000)

