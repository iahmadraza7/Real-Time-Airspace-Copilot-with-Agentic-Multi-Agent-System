"""

Agentic Layer using CrewAI

Defines Ops Analyst Agent and Traveler Support Agent

"""

from crewai import Agent, Task, Crew, Process
try:
    from crewai.tools import tool
except ImportError:
    from langchain_core.tools import tool

from langchain_groq import ChatGroq

import requests

import json

import os

from typing import Dict, Any, Optional

# Initialize Groq LLM
GROQ_API_KEY = os.getenv("GROQ_API_KEY", "your-groq-api-key-here")

# Set environment variable for CrewAI
os.environ["GROQ_API_KEY"] = GROQ_API_KEY

# Initialize Groq LLM directly
llm = ChatGroq(
    api_key=GROQ_API_KEY,
    model="mixtral-8x7b-32768",
    temperature=0.3
)

MCP_SERVER_URL = "http://localhost:8001"

# MCP Tool Functions

def list_region_flights(region_name: str) -> str:

    """Get all flights in a specific region"""

    try:

        response = requests.post(

            f"{MCP_SERVER_URL}/tools/flights.list_region_snapshot",

            json={"region_name": region_name},

            timeout=10

        )

        data = response.json()

        

        if data.get("success"):

            flights = data.get("flights", [])

            return json.dumps({

                "count": len(flights),

                "flights": flights,

                "timestamp": data.get("timestamp")

            })

        else:

            return json.dumps({"error": data.get("error", "Unknown error")})

    except Exception as e:

        return json.dumps({"error": str(e)})

def get_flight_by_callsign(callsign: str) -> str:

    """Find a specific flight by callsign"""

    try:

        response = requests.post(

            f"{MCP_SERVER_URL}/tools/flights.get_by_callsign",

            json={"callsign": callsign},

            timeout=10

        )

        return json.dumps(response.json())

    except Exception as e:

        return json.dumps({"error": str(e)})

def get_flight_by_icao24(icao24: str) -> str:

    """Find a specific flight by ICAO24 address"""

    try:

        response = requests.post(

            f"{MCP_SERVER_URL}/tools/flights.get_by_icao24",

            json={"icao24": icao24},

            timeout=10

        )

        return json.dumps(response.json())

    except Exception as e:

        return json.dumps({"error": str(e)})

def list_active_alerts() -> str:

    """Get all active flight alerts"""

    try:

        response = requests.get(

            f"{MCP_SERVER_URL}/tools/alerts.list_active",

            timeout=10

        )

        return json.dumps(response.json())

    except Exception as e:

        return json.dumps({"error": str(e)})

# Define MCP Tools using CrewAI @tool decorator

@tool("List all flights in a specific region")
def list_region_flights_tool(region_name: str) -> str:
    """Get all flights currently in a specific region. Input should be region name like 'region1', 'region2', or 'region3'."""
    return list_region_flights(region_name)

@tool("Find a flight by its callsign")
def get_flight_by_callsign_tool(callsign: str) -> str:
    """Find a specific flight by its callsign. Input should be the callsign string like 'THY4KZ'."""
    return get_flight_by_callsign(callsign)

@tool("Find a flight by its ICAO24 address")
def get_flight_by_icao24_tool(icao24: str) -> str:
    """Find a specific flight by its ICAO24 address. Input should be the ICAO24 string like '4baa1a'."""
    return get_flight_by_icao24(icao24)

@tool("List all active flight anomaly alerts")
def list_active_alerts_tool() -> str:
    """Get all currently active flight anomaly alerts. No input required."""
    return list_active_alerts()

mcp_tools = [
    list_region_flights_tool,
    get_flight_by_callsign_tool,
    get_flight_by_icao24_tool,
    list_active_alerts_tool
]

# Define Agents

ops_analyst_agent = Agent(

    role="Airspace Operations Analyst",

    goal="Monitor airspace regions, detect anomalies, and provide comprehensive situation reports",

    backstory="""You are an experienced air traffic analyst with deep knowledge of flight operations.

    You analyze flight data to identify unusual patterns, safety concerns, and operational anomalies.

    You provide clear, actionable reports to operations teams.""",

    tools=mcp_tools,

    llm=llm,

    verbose=True,

    allow_delegation=True

)

traveler_support_agent = Agent(

    role="Flight Information Assistant",

    goal="Help travelers track their flights and answer questions in natural language",

    backstory="""You are a friendly and knowledgeable flight assistant who helps travelers

    understand their flight status. You explain complex aviation data in simple terms and

    provide reassuring, accurate information about flight conditions.""",

    tools=mcp_tools,

    llm=llm,

    verbose=True,

    allow_delegation=True

)

class AirspaceCopilotCrew:

    """Main crew orchestrator for the Airspace Copilot system"""

    

    def analyze_region(self, region_name: str) -> Dict[str, Any]:

        """

        Analyze a specific airspace region for anomalies

        

        Args:

            region_name: Name of the region to analyze

        

        Returns:

            Analysis report with flights, anomalies, and summary

        """

        task = Task(

            description=f"""Analyze all flights in {region_name}.

            

            Your analysis should:

            1. Get all flights in {region_name} using the list_region_flights tool

            2. Identify any anomalies based on:

               - Altitude: flights below 1000m or above 15000m while not on ground

               - Speed: flights moving slower than 50 m/s or faster than 300 m/s while airborne

               - Vertical rate: rapid descent/climb over 15 m/s

            3. Check for any active alerts using list_active_alerts

            4. Provide a comprehensive natural language summary

            

            Format your response as JSON with:

            - total_flights: number of flights

            - normal_flights: number of normal flights

            - anomalous_flights: list of flights with issues

            - summary: natural language summary for operations team

            """,

            agent=ops_analyst_agent,

            expected_output="JSON formatted analysis report"

        )

        

        crew = Crew(

            agents=[ops_analyst_agent],

            tasks=[task],

            process=Process.sequential,

            verbose=True

        )

        

        result = crew.kickoff()

        

        try:

            # Try to parse as JSON

            return json.loads(str(result))

        except:

            # Return as text if JSON parsing fails

            return {

                "summary": str(result),

                "raw_output": True

            }

    

    def track_flight(self, flight_id: str, is_callsign: bool = True) -> Dict[str, Any]:

        """

        Track a specific flight and provide details

        

        Args:

            flight_id: Callsign or ICAO24 identifier

            is_callsign: True if flight_id is callsign, False if ICAO24

        

        Returns:

            Flight tracking information

        """

        id_type = "callsign" if is_callsign else "ICAO24"

        

        task = Task(

            description=f"""Find and track flight with {id_type}: {flight_id}.

            

            Steps:

            1. Use get_flight_by_{'callsign' if is_callsign else 'icao24'} to find the flight

            2. If found, provide a friendly, natural language summary including:

               - Current position (latitude, longitude)

               - Altitude in meters (convert to approximate feet for context)

               - Speed and direction

               - Flight phase (cruising, climbing, descending)

            3. If not found, suggest possible reasons

            

            Format response as JSON with:

            - found: boolean

            - flight_data: raw flight data if found

            - summary: natural language explanation

            """,

            agent=traveler_support_agent,

            expected_output="JSON formatted flight tracking report"

        )

        

        crew = Crew(

            agents=[traveler_support_agent],

            tasks=[task],

            process=Process.sequential,

            verbose=True

        )

        

        result = crew.kickoff()

        

        try:

            return json.loads(str(result))

        except:

            return {

                "summary": str(result),

                "raw_output": True

            }

    

    def answer_traveler_question(self, question: str, flight_context: Optional[Dict] = None) -> str:

        """

        Answer a traveler's question about their flight

        

        Args:

            question: User's natural language question

            flight_context: Current flight data for context

        

        Returns:

            Natural language answer

        """

        context_str = ""

        if flight_context:

            context_str = f"\n\nCurrent flight data: {json.dumps(flight_context, indent=2)}"

        

        task = Task(

            description=f"""Answer this traveler's question: "{question}"{context_str}

            

            Provide a clear, friendly, and accurate answer based on:

            1. The flight data provided in context (if available)

            2. Using MCP tools to fetch additional data if needed

            3. General aviation knowledge

            

            If you need information about other flights nearby or alerts, you can delegate to

            the Ops Analyst agent.

            

            Keep your answer concise but informative, and reassuring when appropriate.

            """,

            agent=traveler_support_agent,

            expected_output="Natural language answer to the question"

        )

        

        crew = Crew(

            agents=[traveler_support_agent, ops_analyst_agent],

            tasks=[task],

            process=Process.sequential,

            verbose=True

        )

        

        result = crew.kickoff()

        return str(result)

# Singleton instance

copilot_crew = AirspaceCopilotCrew()

if __name__ == "__main__":

    # Test the crew

    print("Testing Ops Analyst on region1...")

    result = copilot_crew.analyze_region("region1")

    print(json.dumps(result, indent=2))

    

    print("\n\nTesting Traveler Support for flight THY4KZ...")

    result = copilot_crew.track_flight("THY4KZ", is_callsign=True)

    print(json.dumps(result, indent=2))

