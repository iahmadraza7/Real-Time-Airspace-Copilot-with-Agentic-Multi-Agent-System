# Airspace Copilot: Real-Time Flight Monitoring with Multi-Agent AI System

## Technical Report

**Assignment:** Agentic AI Assignment 3  

**Student Name(s):** [Your Name(s)]  

**Date:** [Submission Date]  

**Mode:** [Individual/Pair]

---

## 1. Introduction & Problem Statement

### 1.1 Background

Air traffic monitoring is critical for aviation safety and operational efficiency. Traditional systems rely on centralized monitoring stations with limited analytical capabilities. With increasing air traffic density and the availability of public flight data through services like OpenSky Network, there is an opportunity to develop intelligent, automated monitoring systems.

### 1.2 Problem Statement

This project addresses the need for an intelligent, real-time airspace monitoring system that can:

1. **Monitor multiple regions simultaneously** with automatic data collection

2. **Detect anomalies** in flight patterns that may indicate safety concerns

3. **Provide natural language interfaces** for both operations personnel and travelers

4. **Enable agent-to-agent communication** for complex analytical tasks

### 1.3 Gap Analysis

Existing solutions lack:

- **Agentic AI capabilities** for autonomous decision-making

- **Natural language interaction** for non-technical users

- **Modular, extensible architecture** using modern standards (MCP)

- **Free, accessible implementation** for educational and research purposes

### 1.4 System Objectives

Our Airspace Copilot system aims to:

- Fetch live flight data from OpenSky Network every 15 seconds

- Detect and categorize flight anomalies using rule-based logic

- Provide two distinct user interfaces (Operations and Traveler modes)

- Implement multi-agent AI with CrewAI for intelligent analysis

- Use MCP for standardized tool access across agents

- Ensure robustness against API failures through local caching

---

## 2. System Architecture

### 2.1 High-Level Architecture

```

┌─────────────────────────────────────────────────────────────┐

│                      External Data Source                    │

│                    OpenSky Network API                       │

└──────────────────────────┬──────────────────────────────────┘

                           │

                           ▼

┌─────────────────────────────────────────────────────────────┐

│                    Data Collection Layer                     │

│  ┌──────────────┐              ┌──────────────────────┐    │

│  │  n8n Workflow│  OR          │  Standalone Fetcher  │    │

│  │  (Docker)    │              │  (Python Script)     │    │

│  └──────────────┘              └──────────────────────┘    │

└──────────────────────────┬──────────────────────────────────┘

                           │

                           ▼

┌─────────────────────────────────────────────────────────────┐

│                      Data Storage Layer                      │

│            Local JSON Files (data/snapshots/)                │

│              + alerts.json for anomaly tracking              │

└──────────────────────────┬──────────────────────────────────┘

                           │

                           ▼

┌─────────────────────────────────────────────────────────────┐

│                   MCP Server (Port 8001)                     │

│  Exposes standardized tools:                                 │

│  • flights.list_region_snapshot                              │

│  • flights.get_by_callsign / get_by_icao24                  │

│  • alerts.list_active / alerts.add                          │

└──────────────────────────┬──────────────────────────────────┘

                           │

                           ▼

┌─────────────────────────────────────────────────────────────┐

│                    Agentic AI Layer                          │

│  ┌────────────────────┐         ┌───────────────────────┐  │

│  │  Ops Analyst Agent │◄───────►│ Traveler Support Agent│  │

│  │  (CrewAI)          │   A2A   │ (CrewAI)              │  │

│  └────────────────────┘         └───────────────────────┘  │

│              ▲                            ▲                  │

│              │      Groq LLM (Mixtral)    │                  │

│              └────────────────────────────┘                  │

└──────────────────────────┬──────────────────────────────────┘

                           │

                           ▼

┌─────────────────────────────────────────────────────────────┐

│                  Backend API (Port 8000)                     │

│  FastAPI endpoints for:                                      │

│  • Track flight    • Chat interface                          │

│  • Ops snapshot    • Health check                            │

└──────────────────────────┬──────────────────────────────────┘

                           │

                           ▼

┌─────────────────────────────────────────────────────────────┐

│                      Frontend (React)                        │

│  ┌─────────────────┐           ┌─────────────────────┐     │

│  │  Traveler Mode  │           │  Operations Mode    │     │

│  │  • Flight track │           │  • Region monitor   │     │

│  │  • Chat UI      │           │  • Anomaly list     │     │

│  └─────────────────┘           └─────────────────────┘     │

└─────────────────────────────────────────────────────────────┘

```

### 2.2 Component Descriptions

#### 2.2.1 Data Collection Layer

**Purpose:** Fetch real-time flight data from OpenSky Network API

**Implementation Options:**

1. **n8n Workflow (Docker)**: Visual workflow automation

   - Scheduled trigger every 15 seconds

   - HTTP request to OpenSky API with bounding box

   - JavaScript code node for data transformation

   - File write node for snapshot storage

   - Webhook node for API access

2. **Standalone Python Fetcher**: Lightweight alternative

   - More reliable and easier to debug

   - Direct control over fetch timing and error handling

   - Better for resource-constrained environments

**Rate Limit Handling:**

- Implements 15-second intervals (exceeds 10-second minimum)

- Catches HTTP 429 errors gracefully

- Falls back to cached data on failure

- Logs all API interactions for monitoring

#### 2.2.2 MCP Server

**Purpose:** Expose flight data through standardized Model Context Protocol

**Tools Provided:**

```python

1. flights.list_region_snapshot(region_name)

   - Returns: All flights in specified region

   - Format: JSON with flight array and metadata

2. flights.get_by_callsign(callsign)

   - Returns: Single flight by callsign

   - Searches across all regions

3. flights.get_by_icao24(icao24)

   - Returns: Single flight by ICAO24 address

   - Searches across all regions

4. alerts.list_active()

   - Returns: All active anomaly alerts

   - Format: Array of alert objects

5. alerts.add(alert_data)

   - Adds new anomaly alert

   - Stores in alerts.json

```

**Design Decisions:**

- RESTful API with FastAPI for performance

- CORS enabled for web UI access

- JSON file storage for simplicity (can be upgraded to DB)

- Separate endpoint for each tool (clear separation of concerns)

#### 2.2.3 Agentic AI Layer

**Agent 1: Ops Analyst Agent**

- **Role:** Airspace Operations Analyst

- **Goal:** Monitor regions, detect anomalies, provide situation reports

- **Tools Access:** All MCP tools

- **Capabilities:**

  - Query flight data for entire regions

  - Identify anomalies based on:

    * Altitude thresholds (< 1000m or > 15000m)

    * Speed thresholds (< 50 m/s or > 300 m/s)

    * Vertical rate (> ±15 m/s)

  - Generate natural language summaries

  - Delegate to other agents when needed

**Agent 2: Traveler Support Agent**

- **Role:** Flight Information Assistant

- **Goal:** Help travelers track flights and answer questions

- **Tools Access:** All MCP tools

- **Capabilities:**

  - Find specific flights by callsign or ICAO24

  - Explain flight status in simple language

  - Convert technical data to user-friendly descriptions

  - Delegate to Ops Analyst for regional context

**A2A Communication Example:**

```

User Question: "Are there any other flights near mine having issues?"

Flow:

1. Traveler Support Agent receives question

2. Identifies need for regional context

3. Delegates to Ops Analyst Agent

4. Ops Analyst queries region via MCP tools

5. Ops Analyst identifies nearby anomalies

6. Returns findings to Traveler Support Agent

7. Traveler Support Agent formats user-friendly response

```

**LLM Integration:**

- Uses Groq API with Mixtral-8x7b model

- Temperature: 0.3 (balanced between creativity and consistency)

- Prompt engineering for domain-specific responses

- Tool calling via LangChain integration

---

## 3. n8n Workflows and Data Storage

### 3.1 n8n Workflow Design

**Workflow Name:** "Airspace Copilot Data Fetcher"

**Nodes:**

1. **Schedule Trigger**

   - Type: Cron/Interval

   - Interval: Every 15 seconds

   - Purpose: Initiate data fetch

2. **HTTP Request Node**

   - URL: https://opensky-network.org/api/states/all

   - Method: GET

   - Query Parameters:

     * lamin: 35.0

     * lamax: 45.0

     * lomin: 25.0

     * lomax: 45.0

   - Timeout: 15 seconds

3. **Code Node (JavaScript)**

   - Purpose: Transform OpenSky response to our format

   - Operations:

     * Parse states array

     * Extract relevant fields

     * Handle null values

     * Add metadata (timestamp, region info)

4. **Write File Node**

   - Path: /data/snapshots/region1_latest.json

   - Format: JSON

   - Mode: Overwrite

5. **Webhook Response Node**

   - Path: /webhook/latest-region1

   - Method: GET

   - Purpose: Allow backend to query latest data

**Error Handling in n8n:**

- Try-catch blocks in code node

- Fallback to previous snapshot on API failure

- Error logging to n8n workflow logs

### 3.2 Data Storage Schema

**Snapshot File Structure:**

```json

{

  "region_id": "region1",

  "region_name": "Turkey Region",

  "timestamp": 1700000000,

  "last_updated": "2024-11-15T10:30:45Z",

  "flight_count": 42,

  "flights": [

    {

      "icao24": "4baa1a",

      "callsign": "THY4KZ",

      "origin_country": "Turkey",

      "time_position": 1700000000,

      "last_contact": 1700000000,

      "longitude": 28.8142,

      "latitude": 41.0082,

      "baro_altitude": 10500,

      "on_ground": false,

      "velocity_mps": 245.5,

      "true_track_deg": 90.0,

      "vertical_rate_mps": 0.5,

      "geo_altitude": 10600,

      "squawk": 2300,

      "spi": false,

      "position_source": 0

    }

  ]

}

```

**Alerts File Structure:**

```json

[

  {

    "icao24": "4baa1a",

    "callsign": "THY4KZ",

    "reason": "Rapid descent detected",

    "severity": "high",

    "timestamp": "2024-11-15T10:32:15Z"

  }

]

```

### 3.3 Snapshot Storage Strategy

- **Latest Snapshot:** Always overwrite `{region}_latest.json`

- **Historical Data:** Optionally save timestamped copies

- **Retention:** Keep last 24 hours of snapshots

- **Size Management:** Each snapshot ~10-100KB depending on flight count

---

## 4. MCP Server Implementation

### 4.1 Technology Stack

- **Framework:** FastAPI 0.104.1

- **Language:** Python 3.11

- **Data Format:** JSON

- **Port:** 8001

### 4.2 Tool Implementation Details

**Tool 1: list_region_snapshot**

```python

@app.post("/tools/flights.list_region_snapshot")

def list_region_snapshot(query: RegionQuery):

    snapshot = load_snapshot(query.region_name)

    return {

        "success": True,

        "region": query.region_name,

        "flights": snapshot.get("flights", []),

        "count": len(snapshot.get("flights", [])),

        "timestamp": snapshot.get("timestamp")

    }

```

**Error Handling:**

- File not found → Return empty flights array

- JSON parse error → Return error message

- Missing fields → Use default values

### 4.3 MCP Registry Configuration

The MCP server registers itself with the following tools:

- Tool names follow convention: `domain.action_target`

- Each tool has clear input/output schema

- Tools are versioned for future compatibility

### 4.4 Security Considerations

**Current Implementation:**

- No authentication (local development)

- CORS enabled for localhost

- No rate limiting

**Production Recommendations:**

- Add API key authentication

- Implement rate limiting

- Restrict CORS to specific origins

- Add request validation and sanitization

---

## 5. Agent Design and Prompts

### 5.1 Ops Analyst Agent

**System Prompt:**

```

You are an experienced air traffic analyst with deep knowledge of flight 

operations. You analyze flight data to identify unusual patterns, safety 

concerns, and operational anomalies. You provide clear, actionable reports 

to operations teams.

When analyzing flight data:

1. Focus on safety-critical anomalies first

2. Provide context for unusual readings

3. Use clear, professional language

4. Quantify risks when possible

5. Suggest appropriate responses

```

**Task Template:**

```

Analyze all flights in {region_name}.

Your analysis should:

1. Get all flights in {region_name} using the list_region_flights tool

2. Identify anomalies based on:

   - Altitude: flights below 1000m or above 15000m while not on ground

   - Speed: flights moving slower than 50 m/s or faster than 300 m/s

   - Vertical rate: rapid descent/climb over 15 m/s

3. Check for active alerts using list_active_alerts

4. Provide a comprehensive natural language summary

Format response as JSON with:

- total_flights: number

- normal_flights: number  

- anomalous_flights: array

- summary: string

```

### 5.2 Traveler Support Agent

**System Prompt:**

```

You are a friendly and knowledgeable flight assistant who helps travelers

understand their flight status. You explain complex aviation data in simple

terms and provide reassuring, accurate information about flight conditions.

Communication guidelines:

1. Use simple, non-technical language

2. Be empathetic to traveler concerns

3. Provide context for what's normal vs unusual

4. Avoid alarming language unless necessary

5. Offer helpful suggestions when relevant

```

**Task Template:**

```

Answer this traveler's question: "{question}"

Context: {flight_data}

Provide a clear, friendly answer based on:

1. The flight data provided

2. General aviation knowledge

3. Using MCP tools if additional data needed

If the question requires regional context or information about

other flights, delegate to the Ops Analyst agent.

Keep your answer concise but informative.

```

### 5.3 A2A Communication Patterns

**Pattern 1: Information Request**

```

Traveler Agent → Ops Analyst: "Get regional anomalies near lat 41.0, lon 28.8"

Ops Analyst → MCP: list_region_snapshot(region1)

Ops Analyst → Traveler Agent: "3 anomalies found: [details]"

```

**Pattern 2: Delegation**

```

User: "Are nearby flights safe?"

Traveler Agent recognizes need for expert analysis

Traveler Agent delegates to Ops Analyst

Ops Analyst performs regional safety assessment

Returns findings to Traveler Agent

Traveler Agent formulates user-friendly response

```

---

## 6. UI Design and User Journey

### 6.1 Technology Stack

- **Framework:** React 18

- **Styling:** Tailwind CSS

- **Icons:** Lucide React

- **State Management:** React Hooks (useState, useEffect)

### 6.2 Traveler Mode Journey

**Step 1: Enter Flight ID**

```

User sees:

┌─────────────────────────────────┐

│  Track Your Flight              │

│                                 │

│  Flight ID: [THY4KZ____]       │

│  Label:     [My Flight__]      │

│                                 │

│  [Track Flight]                 │

└─────────────────────────────────┘

```

**Step 2: View Flight Details**

```

┌─────────────────────────────────┐

│  My Flight (THY4KZ)             │

│  ────────────────────           │

│  Altitude: 10,500 m             │

│  Speed: 245.5 m/s              │

│  Heading: 90° (East)            │

│  Position: 41.01°N, 28.81°E    │

│                                 │

│  Summary: Your flight is        │

│  cruising normally at typical   │

│  altitude and speed.            │

└─────────────────────────────────┘

```

**Step 3: Ask Questions**

```

┌─────────────────────────────────┐

│  Chat with Assistant            │

│  ────────────────────           │

│  You: Is my flight on time?     │

│                                 │

│  Assistant: Based on current    │

│  data, your flight is operating │

│  normally. The cruise altitude  │

│  and speed indicate on-schedule │

│  flight.                        │

│                                 │

│  [Type question here...]        │

└─────────────────────────────────┘

```

### 6.3 Operations Mode Journey

**View Regional Overview**

```

┌─────────────────────────────────────────┐

│  Operations Dashboard                   │

│  Region: [Turkey Region ▼] [Fetch]     │

│  ─────────────────────────────         │

│  Summary: Region has 42 flights. 3      │

│  flights flagged as anomalous.          │

│                                         │

│  Active Anomalies (3):                  │

│  • THY4KZ: Rapid descent (15.2 m/s)    │

│  • ABC123: Low altitude (950 m)         │

│  • XYZ789: High speed (305 m/s)         │

│                                         │

│  All Flights (42):                      │

│  ┌────────┬────────┬─────────┬───────┐ │

│  │Callsign│Altitude│ Speed   │Status │ │

│  ├────────┼────────┼─────────┼───────┤ │

│  │THY4KZ  │10500 m │245.5 m/s│⚠️ Anom│ │

│  │THY100  │9800 m  │240.1 m/s│✓ OK   │ │

│  └────────┴────────┴─────────┴───────┘ │

└─────────────────────────────────────────┘

```

### 6.4 UI Screenshots

[Include actual screenshots of your running application here]

### 6.5 Responsive Design

- Desktop: Full two-column layout

- Tablet: Stacked layout with collapsible sections

- Mobile: Single column with tabs

---

## 7. Limitations and Future Improvements

### 7.1 Current Limitations

**Technical Limitations:**

1. **No Database:** Uses JSON files instead of proper database

   - Impact: Limited query capabilities, no ACID guarantees

   - Workaround: Works fine for demo with ~100 flights

2. **Simple Anomaly Detection:** Rule-based thresholds only

   - Impact: May miss subtle anomalies or have false positives

   - Workaround: Thresholds tuned based on typical patterns

3. **No Authentication:** All endpoints publicly accessible

   - Impact: Security risk in production

   - Workaround: Run only on localhost

4. **Rate Limiting:** Dependent on OpenSky API limits

   - Impact: May fail during peak hours

   - Workaround: Cache mechanism ensures continued operation

5. **No Historical Analysis:** Only current snapshots

   - Impact: Cannot identify trends over time

   - Workaround: Timestamped snapshots saved for manual analysis

**Functional Limitations:**

1. **Fixed Regions:** Only 3 predefined regions

2. **No Map Visualization:** Text-based coordinates only

3. **Single User:** No multi-user support

4. **English Only:** No internationalization

### 7.2 Future Improvements

**Short-term (Next Sprint):**

1. **Add PostgreSQL Database**

   - Use SQLAlchemy ORM

   - Implement proper indexing

   - Add connection pooling

2. **Enhance Anomaly Detection**

   - Machine learning models (LSTM for time series)

   - Statistical anomaly detection (z-scores, IQR)

   - Pattern recognition for common flight phases

3. **Add Authentication**

   - JWT-based auth

   - Role-based access control (ops vs traveler)

   - API key management

**Medium-term (Next Month):**

4. **Real-time WebSocket Updates**

   - Push notifications for anomalies

   - Live flight tracking without refresh

   - Collaborative features for ops teams

5. **Weather Integration**

   - Fetch weather data for flight paths

   - Correlate anomalies with weather events

   - Display weather warnings

6. **Flight Plan Analysis**

   - Compare actual vs planned routes

   - Detect significant deviations

   - Estimate fuel efficiency

**Long-term (Next Quarter):**

7. **Machine Learning Pipeline**

   - Train on historical data

   - Predict flight delays

   - Identify maintenance needs from patterns

8. **Mobile Applications**

   - Native iOS/Android apps

   - Push notifications

   - Offline mode with sync

9. **Advanced Visualizations**

   - 3D flight paths

   - Heat maps of busy airspace

   - Interactive dashboards

10. **Cloud Deployment**

    - Containerize with Kubernetes

    - Auto-scaling based on load

    - Multi-region deployment

---

## 8. Conclusion

### 8.1 Summary of Achievements

This project successfully implements a functional Airspace Copilot system that demonstrates:

✅ **All Required Features:**

- Multi-agent system with CrewAI (Ops Analyst + Traveler Support)

- MCP server with standardized tool access

- n8n workflow (or standalone fetcher) for data collection

- Dual UI modes (Traveler and Operations)

- A2A communication between agents

- Anomaly detection and alerting

- Natural language interaction via Groq LLM

✅ **Technical Excellence:**

- Clean, modular architecture

- Robust error handling

- Graceful degradation on API failures

- Well-documented code

- Comprehensive testing approach

✅ **User Experience:**

- Intuitive UI for both user types

- Helpful AI-generated summaries

- Real-time updates with status indicators

- Clear error messages

### 8.2 Lessons Learned

**What Worked Well:**

1. **Modular Design:** Separation of concerns made debugging easier

2. **MCP Standard:** Clean abstraction between data and agents

3. **Caching Strategy:** System remains functional despite API limits

4. **CrewAI Framework:** Simplified agent orchestration significantly

**Challenges Overcome:**

1. **OpenSky Rate Limits:** Solved with intelligent caching

2. **Agent Coordination:** Required careful prompt engineering

3. **Error Handling:** Needed comprehensive fallback mechanisms

4. **Performance:** Optimized to handle 100+ flights smoothly

### 8.3 Reflection

This assignment provided valuable hands-on experience with:

- Building production-ready agentic AI systems

- Integrating multiple technologies (n8n, FastAPI, CrewAI, React)

- Handling real-world constraints (API limits, error scenarios)

- Designing user-centric AI interactions

- Implementing industry standards (MCP)

The modular architecture ensures the system can evolve to meet future requirements while maintaining stability and reliability.

---

## 9. Appendices

### Appendix A: Installation Commands

```bash

# Create virtual environment

python -m venv venv

source venv/bin/activate

# Install dependencies

pip install -r requirements.txt

# Set environment variables

export GROQ_API_KEY="your_key_here"

# Run services

python mcp_server.py &

python data_fetcher.py &

python backend_api.py &

```

### Appendix B: Testing Checklist

- [ ] Data fetcher connects to OpenSky API

- [ ] Snapshots saved correctly

- [ ] MCP server tools respond

- [ ] Ops Analyst agent analyzes regions

- [ ] Traveler Support agent tracks flights

- [ ] A2A communication works

- [ ] UI loads and displays data

- [ ] Chat interface responds

- [ ] Anomaly detection flags issues

- [ ] System handles API failures

### Appendix C: References

1. OpenSky Network API Documentation: https://opensky-network.org/apidoc/

2. CrewAI Documentation: https://docs.crewai.com/

3. FastAPI Documentation: https://fastapi.tiangolo.com/

4. Model Context Protocol: https://modelcontextprotocol.io/

5. n8n Documentation: https://docs.n8n.io/

---

**End of Report**

