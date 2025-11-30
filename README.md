# Airspace Copilot - Real-Time Flight Monitoring System

A multi-agent AI system for monitoring live flight traffic using OpenSky Network API, featuring intelligent anomaly detection and natural language interactions.

## 🏗️ Architecture Overview

```
┌─────────────┐      ┌──────────────┐      ┌─────────────────┐
│  OpenSky    │─────▶│  n8n / Data  │─────▶│  MCP Server     │
│  Network    │      │  Fetcher     │      │  (Port 8001)    │
│  API        │      │              │      │                 │
└─────────────┘      └──────────────┘      └─────────────────┘
                                                    │
                                                    ▼
                                            ┌─────────────────┐
                                            │  Agentic Layer  │
                                            │  (CrewAI)       │
                                            │  - Ops Agent    │
                                            │  - Traveler     │
                                            │    Agent        │
                                            └─────────────────┘
                                                    │
                                                    ▼
┌─────────────┐      ┌──────────────┐      ┌─────────────────┐
│  React UI   │◀────▶│  Backend API │◀────▶│  Groq LLM API   │
│  (Frontend) │      │  (Port 8000) │      │                 │
└─────────────┘      └──────────────┘      └─────────────────┘
```

## 📋 Prerequisites

- Python 3.9+
- Node.js 16+ (for React UI)
- Docker (for n8n) OR use the standalone data fetcher
- Groq API Key (free tier available at https://console.groq.com)

## 🚀 Quick Start

### Step 1: Clone and Setup

```bash
# Create project directory
mkdir airspace-copilot
cd airspace-copilot

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### Step 2: Configure Environment

Create a `.env` file:

```bash
GROQ_API_KEY=your_groq_api_key_here
N8N_WEBHOOK_BASE=http://localhost:5678/webhook
MCP_SERVER_URL=http://localhost:8001
```

Get your Groq API key from: https://console.groq.com/keys

### Step 3: Start the Components

#### Option A: Using the Standalone Data Fetcher (Recommended for Quick Start)

```bash
# Terminal 1: Start MCP Server
python mcp_server.py

# Terminal 2: Start Data Fetcher
python data_fetcher.py

# Terminal 3: Start Backend API
python backend_api.py

# Terminal 4: Start Frontend (if using React)
# See Frontend Setup section
```

#### Option B: Using Docker n8n

```bash
# Start n8n
docker run -it --rm \
  --name n8n \
  -p 5678:5678 \
  -v ~/.n8n:/home/node/.n8n \
  n8nio/n8n

# Import the workflow from n8n_workflow.json
# Access n8n at http://localhost:5678
```

### Step 4: Test the System

1. **Check Health:**

   ```bash
   curl http://localhost:8000/api/health
   ```

2. **Fetch Operations Data:**

   ```bash
   curl http://localhost:8000/api/ops-snapshot?region=region1
   ```

3. **Track a Flight:**

   ```bash
   curl -X POST http://localhost:8000/api/track-flight \
     -H "Content-Type: application/json" \
     -d '{"flight_id": "THY4KZ", "label": "My Flight"}'
   ```

## 📁 Project Structure

```
airspace-copilot/
├── backend_api.py           # Main FastAPI backend
├── mcp_server.py            # MCP Server exposing flight data tools
├── agentic_layer.py         # CrewAI agents (Ops Analyst & Traveler Support)
├── data_fetcher.py          # Standalone data fetcher (alternative to n8n)
├── opensky_starter.py       # Original starter code
├── requirements.txt         # Python dependencies
├── .env                     # Environment variables
├── data/
│   ├── snapshots/          # Flight data snapshots
│   └── alerts.json         # Active alerts
├── frontend/               # React UI (optional)
│   ├── src/
│   │   └── App.jsx        # Main React component
│   ├── package.json
│   └── ...
└── README.md
```

## 🎯 Core Features

### 1. Traveler Mode (Personal Flight Watchdog)

- Track specific flights by callsign or ICAO24
- Natural language chat interface
- Real-time flight status updates
- AI-generated summaries

### 2. Operations Mode (Airspace Ops Copilot)

- Monitor multiple flights in predefined regions
- Automatic anomaly detection:
  - Low altitude warnings (< 1000m)
  - High altitude alerts (> 15000m)
  - Speed anomalies (< 50 m/s or > 300 m/s)
  - Rapid vertical rate changes (> ±15 m/s)
- AI-generated situation reports

## 🤖 Agentic System

### Agents

1. **Ops Analyst Agent**
   - Role: Monitor airspace and detect anomalies
   - Tools: Access to regional flight data via MCP
   - Output: Comprehensive situation reports

2. **Traveler Support Agent**
   - Role: Answer traveler questions in natural language
   - Tools: Flight lookup and status checking via MCP
   - Output: Friendly, informative responses

### A2A Communication Example

When a traveler asks: *"Are there any other flights near mine that are having issues?"*

1. Traveler Support Agent receives the question
2. Delegates to Ops Analyst Agent to check for nearby anomalies
3. Ops Analyst queries regional data via MCP tools
4. Returns findings to Traveler Support Agent
5. Traveler Support Agent formulates a user-friendly response

## 🛠️ MCP Server Tools

The MCP server exposes these tools to AI agents:

```python
# 1. List all flights in a region
POST /tools/flights.list_region_snapshot
Body: {"region_name": "region1"}

# 2. Get flight by callsign
POST /tools/flights.get_by_callsign
Body: {"callsign": "THY4KZ"}

# 3. Get flight by ICAO24
POST /tools/flights.get_by_icao24
Body: {"icao24": "4baa1a"}

# 4. List active alerts
GET /tools/alerts.list_active

# 5. Add new alert
POST /tools/alerts.add
Body: {
  "icao24": "4baa1a",
  "callsign": "THY4KZ",
  "reason": "Rapid descent",
  "severity": "high"
}
```

## 🌍 Configured Regions

```python
Region 1: Turkey Region
  Bounds: 35°N-45°N, 25°E-45°E

Region 2: Europe Central
  Bounds: 45°N-55°N, 0°E-20°E

Region 3: Mediterranean
  Bounds: 30°N-40°N, 0°E-30°E
```

You can modify these in `data_fetcher.py` or n8n workflow.

## 📊 API Endpoints

### Backend API (Port 8000)

```
GET  /                          # API info
GET  /api/health               # Health check
GET  /api/ops-snapshot         # Get regional snapshot
POST /api/track-flight         # Track specific flight
POST /api/chat                 # Chat with AI assistant
```

### MCP Server (Port 8001)

```
GET  /                          # Server info
POST /tools/flights.list_region_snapshot
POST /tools/flights.get_by_callsign
POST /tools/flights.get_by_icao24
GET  /tools/alerts.list_active
POST /tools/alerts.add
```

## 🚨 Handling OpenSky API Rate Limits

The OpenSky anonymous API has strict rate limits:
- Max 100 requests per day per IP
- Recommended minimum 10 seconds between requests

**Our Solution:**

1. Data fetcher respects 15-second intervals
2. Snapshots are cached locally in `data/snapshots/`
3. System continues to work with cached data if API is unavailable
4. UI shows "Last updated" timestamp
5. Graceful fallback handling in all components

## 🧪 Testing the System

### Test Scenario 1: Track a Flight

```bash
# Start all services
# Then send a request:

curl -X POST http://localhost:8000/api/track-flight \
  -H "Content-Type: application/json" \
  -d '{
    "flight_id": "THY4KZ",
    "label": "Test Flight"
  }'
```

### Test Scenario 2: Get Operations View

```bash
curl http://localhost:8000/api/ops-snapshot?region=region1
```

### Test Scenario 3: Chat Interaction

```bash
curl -X POST http://localhost:8000/api/chat \
  -H "Content-Type: application/json" \
  -d '{
    "message": "Is my flight climbing or descending?",
    "flight_id": "THY4KZ"
  }'
```

## 🎨 Frontend Setup (Optional)

If you want to run the React UI:

```bash
# Create React app
npx create-react-app frontend
cd frontend

# Install dependencies
npm install lucide-react

# Copy the UI component from artifacts into src/App.jsx

# Start development server
npm start
```

Access the UI at http://localhost:3000

## 📝 Limitations and Future Work

### Current Limitations

1. **No persistence:** Data is stored in JSON files, not a database
2. **Simple anomaly detection:** Rule-based thresholds only
3. **No authentication:** All endpoints are public
4. **Limited regions:** Only 3 predefined regions
5. **No historical analysis:** Only current snapshots

### Future Improvements

1. Add PostgreSQL or MongoDB for data persistence
2. Implement machine learning for anomaly detection
3. Add user authentication and authorization
4. Support custom region definitions
5. Add historical trend analysis
6. Implement real-time WebSocket updates
7. Add weather data integration
8. Support flight plan analysis
9. Add email/SMS notifications for alerts
10. Deploy to cloud infrastructure

## 🐛 Troubleshooting

### Issue: "Connection refused" errors

**Solution:** Ensure all services are running:

```bash
ps aux | grep python  # Check running Python processes
```

### Issue: No flights returned

**Solution:** 

1. Check if OpenSky API is accessible
2. Verify region coordinates include active airspace
3. Run data fetcher manually: `python data_fetcher.py once`

### Issue: Groq API errors

**Solution:**

1. Verify API key in `.env` file
2. Check Groq API status: https://status.groq.com
3. Ensure you're within free tier limits

### Issue: n8n workflow not working

**Solution:** Use the standalone data fetcher instead:

```bash
python data_fetcher.py
```

## 📄 License

This is an educational project for academic purposes.

## 🤝 Contributing

This is an assignment project. For your own implementation:

1. Fork the repository
2. Implement the required features
3. Test thoroughly
4. Document your changes
5. Submit as per assignment requirements

## 📧 Support

For questions about this assignment implementation:

- Review the assignment document (`as3_agentic(2).pdf`)
- Check the architecture diagram
- Verify all components are running
- Check log outputs for errors

---

**Note:** This implementation prioritizes clarity and educational value over production-readiness. It demonstrates all required concepts: n8n/data fetching, MCP integration, multi-agent system with A2A communication, anomaly detection, and dual UI modes.

