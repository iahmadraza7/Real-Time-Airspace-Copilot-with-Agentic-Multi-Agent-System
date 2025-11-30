import React, { useState, useEffect } from 'react';
import { Plane, AlertTriangle, Radio, MessageSquare, RefreshCw } from 'lucide-react';

const AirspaceCopilot = () => {
  const [mode, setMode] = useState('traveler');
  const [flightId, setFlightId] = useState('');
  const [flightLabel, setFlightLabel] = useState('');
  const [region, setRegion] = useState('region1');
  const [chatMessages, setChatMessages] = useState([]);
  const [chatInput, setChatInput] = useState('');
  const [flightData, setFlightData] = useState(null);
  const [opsData, setOpsData] = useState(null);
  const [lastUpdate, setLastUpdate] = useState(null);
  const [loading, setLoading] = useState(false);

  const regions = {
    region1: { name: 'Turkey Region', bounds: [35.0, 45.0, 25.0, 45.0] },
    region2: { name: 'Europe Central', bounds: [45.0, 55.0, 0.0, 20.0] },
    region3: { name: 'Mediterranean', bounds: [30.0, 40.0, 0.0, 30.0] }
  };

  const trackFlight = async () => {
    setLoading(true);
    try {
      const response = await fetch('http://localhost:8000/api/track-flight', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ flight_id: flightId, label: flightLabel })
      });
      const data = await response.json();
      setFlightData(data);
      setLastUpdate(new Date().toLocaleTimeString());
      
      if (data.flight) {
        setChatMessages([{
          role: 'assistant',
          content: data.summary || 'Flight tracked successfully.'
        }]);
      }
    } catch (error) {
      console.error('Error tracking flight:', error);
      setChatMessages([{
        role: 'assistant',
        content: 'Unable to connect to backend. Using cached data if available.'
      }]);
    }
    setLoading(false);
  };

  const fetchOpsData = async () => {
    setLoading(true);
    try {
      const response = await fetch(`http://localhost:8000/api/ops-snapshot?region=${region}`);
      const data = await response.json();
      setOpsData(data);
      setLastUpdate(new Date().toLocaleTimeString());
    } catch (error) {
      console.error('Error fetching ops data:', error);
      setOpsData({
        region: regions[region].name,
        flights: [],
        summary: 'Unable to fetch data. Displaying cached snapshot.',
        anomalies: []
      });
    }
    setLoading(false);
  };

  const sendChatMessage = async () => {
    if (!chatInput.trim()) return;
    
    const userMessage = { role: 'user', content: chatInput };
    setChatMessages([...chatMessages, userMessage]);
    setChatInput('');
    
    try {
      const response = await fetch('http://localhost:8000/api/chat', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ 
          message: chatInput, 
          flight_id: flightId,
          context: flightData 
        })
      });
      const data = await response.json();
      setChatMessages(prev => [...prev, {
        role: 'assistant',
        content: data.response
      }]);
    } catch (error) {
      setChatMessages(prev => [...prev, {
        role: 'assistant',
        content: 'Unable to process your question at the moment.'
      }]);
    }
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 to-indigo-100 p-6">
      <div className="max-w-7xl mx-auto">
        <header className="bg-white rounded-lg shadow-lg p-6 mb-6">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-3">
              <Plane className="w-8 h-8 text-indigo-600" />
              <h1 className="text-3xl font-bold text-gray-800">Airspace Copilot</h1>
            </div>
            <div className="flex gap-2">
              <button
                onClick={() => setMode('traveler')}
                className={`px-4 py-2 rounded-lg font-medium transition ${
                  mode === 'traveler'
                    ? 'bg-indigo-600 text-white'
                    : 'bg-gray-200 text-gray-700 hover:bg-gray-300'
                }`}
              >
                Traveler Mode
              </button>
              <button
                onClick={() => setMode('ops')}
                className={`px-4 py-2 rounded-lg font-medium transition ${
                  mode === 'ops'
                    ? 'bg-indigo-600 text-white'
                    : 'bg-gray-200 text-gray-700 hover:bg-gray-300'
                }`}
              >
                Operations Mode
              </button>
            </div>
          </div>
          {lastUpdate && (
            <div className="mt-3 text-sm text-gray-600">
              Last updated: {lastUpdate}
            </div>
          )}
        </header>

        {mode === 'traveler' ? (
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
            <div className="bg-white rounded-lg shadow-lg p-6">
              <h2 className="text-xl font-bold text-gray-800 mb-4 flex items-center gap-2">
                <Radio className="w-5 h-5" />
                Track Your Flight
              </h2>
              
              <div className="space-y-4">
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-2">
                    Flight Identifier (Callsign or ICAO24)
                  </label>
                  <input
                    type="text"
                    value={flightId}
                    onChange={(e) => setFlightId(e.target.value.toUpperCase())}
                    placeholder="e.g., THY4KZ or 4baa1a"
                    className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-indigo-500 focus:border-transparent"
                  />
                </div>
                
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-2">
                    Label (Optional)
                  </label>
                  <input
                    type="text"
                    value={flightLabel}
                    onChange={(e) => setFlightLabel(e.target.value)}
                    placeholder="e.g., My flight"
                    className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-indigo-500 focus:border-transparent"
                  />
                </div>
                
                <button
                  onClick={trackFlight}
                  disabled={!flightId || loading}
                  className="w-full bg-indigo-600 text-white py-3 rounded-lg font-medium hover:bg-indigo-700 disabled:bg-gray-400 disabled:cursor-not-allowed flex items-center justify-center gap-2"
                >
                  {loading ? <RefreshCw className="w-5 h-5 animate-spin" /> : null}
                  Track Flight
                </button>
              </div>

              {flightData?.flight && (
                <div className="mt-6 p-4 bg-blue-50 rounded-lg">
                  <h3 className="font-semibold text-gray-800 mb-3">
                    {flightLabel || flightData.flight.callsign || 'Flight Details'}
                  </h3>
                  <div className="grid grid-cols-2 gap-2 text-sm">
                    <div className="text-gray-600">Callsign:</div>
                    <div className="font-medium">{flightData.flight.callsign || 'N/A'}</div>
                    
                    <div className="text-gray-600">ICAO24:</div>
                    <div className="font-medium">{flightData.flight.icao24}</div>
                    
                    <div className="text-gray-600">Altitude:</div>
                    <div className="font-medium">{flightData.flight.geo_altitude?.toFixed(0) || 'N/A'} m</div>
                    
                    <div className="text-gray-600">Speed:</div>
                    <div className="font-medium">{flightData.flight.velocity_mps?.toFixed(1) || 'N/A'} m/s</div>
                    
                    <div className="text-gray-600">Heading:</div>
                    <div className="font-medium">{flightData.flight.true_track_deg?.toFixed(0) || 'N/A'}°</div>
                    
                    <div className="text-gray-600">Position:</div>
                    <div className="font-medium text-xs">
                      {flightData.flight.latitude?.toFixed(4)}, {flightData.flight.longitude?.toFixed(4)}
                    </div>
                  </div>
                </div>
              )}
            </div>

            <div className="bg-white rounded-lg shadow-lg p-6 flex flex-col">
              <h2 className="text-xl font-bold text-gray-800 mb-4 flex items-center gap-2">
                <MessageSquare className="w-5 h-5" />
                Flight Assistant
              </h2>
              
              <div className="flex-1 overflow-y-auto mb-4 space-y-3 max-h-96">
                {chatMessages.length === 0 ? (
                  <div className="text-gray-500 text-center py-8">
                    Track a flight and ask questions like:<br/>
                    "Where is my flight now?"<br/>
                    "Is my flight climbing or descending?"
                  </div>
                ) : (
                  chatMessages.map((msg, idx) => (
                    <div
                      key={idx}
                      className={`p-3 rounded-lg ${
                        msg.role === 'user'
                          ? 'bg-indigo-100 ml-8'
                          : 'bg-gray-100 mr-8'
                      }`}
                    >
                      <div className="text-xs font-medium text-gray-600 mb-1">
                        {msg.role === 'user' ? 'You' : 'Assistant'}
                      </div>
                      <div className="text-gray-800">{msg.content}</div>
                    </div>
                  ))
                )}
              </div>
              
              <div className="flex gap-2">
                <input
                  type="text"
                  value={chatInput}
                  onChange={(e) => setChatInput(e.target.value)}
                  onKeyPress={(e) => e.key === 'Enter' && sendChatMessage()}
                  placeholder="Ask about your flight..."
                  className="flex-1 px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-indigo-500 focus:border-transparent"
                />
                <button
                  onClick={sendChatMessage}
                  disabled={!chatInput.trim()}
                  className="bg-indigo-600 text-white px-6 py-2 rounded-lg font-medium hover:bg-indigo-700 disabled:bg-gray-400"
                >
                  Send
                </button>
              </div>
            </div>
          </div>
        ) : (
          <div className="bg-white rounded-lg shadow-lg p-6">
            <div className="flex items-center justify-between mb-6">
              <h2 className="text-xl font-bold text-gray-800 flex items-center gap-2">
                <AlertTriangle className="w-5 h-5" />
                Operations Dashboard
              </h2>
              
              <div className="flex items-center gap-4">
                <select
                  value={region}
                  onChange={(e) => setRegion(e.target.value)}
                  className="px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-indigo-500"
                >
                  {Object.entries(regions).map(([key, val]) => (
                    <option key={key} value={key}>{val.name}</option>
                  ))}
                </select>
                
                <button
                  onClick={fetchOpsData}
                  disabled={loading}
                  className="bg-indigo-600 text-white px-6 py-2 rounded-lg font-medium hover:bg-indigo-700 disabled:bg-gray-400 flex items-center gap-2"
                >
                  {loading ? <RefreshCw className="w-5 h-5 animate-spin" /> : <RefreshCw className="w-5 h-5" />}
                  Fetch Latest
                </button>
              </div>
            </div>

            {opsData && (
              <>
                <div className="mb-6 p-4 bg-blue-50 rounded-lg">
                  <h3 className="font-semibold text-gray-800 mb-2">Region Summary</h3>
                  <p className="text-gray-700">{opsData.summary}</p>
                </div>

                {opsData.anomalies && opsData.anomalies.length > 0 && (
                  <div className="mb-6 p-4 bg-yellow-50 border border-yellow-200 rounded-lg">
                    <h3 className="font-semibold text-gray-800 mb-2 flex items-center gap-2">
                      <AlertTriangle className="w-5 h-5 text-yellow-600" />
                      Active Anomalies ({opsData.anomalies.length})
                    </h3>
                    <div className="space-y-2">
                      {opsData.anomalies.map((anomaly, idx) => (
                        <div key={idx} className="text-sm text-gray-700">
                          <span className="font-medium">{anomaly.callsign || anomaly.icao24}:</span> {anomaly.reason}
                        </div>
                      ))}
                    </div>
                  </div>
                )}

                <div className="overflow-x-auto">
                  <table className="w-full">
                    <thead className="bg-gray-50">
                      <tr>
                        <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase">Callsign</th>
                        <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase">ICAO24</th>
                        <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase">Altitude (m)</th>
                        <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase">Speed (m/s)</th>
                        <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase">Status</th>
                      </tr>
                    </thead>
                    <tbody className="divide-y divide-gray-200">
                      {opsData.flights && opsData.flights.length > 0 ? (
                        opsData.flights.map((flight, idx) => (
                          <tr key={idx} className={flight.anomalous ? 'bg-red-50' : ''}>
                            <td className="px-4 py-3 text-sm">{flight.callsign || 'N/A'}</td>
                            <td className="px-4 py-3 text-sm font-mono">{flight.icao24}</td>
                            <td className="px-4 py-3 text-sm">{flight.geo_altitude?.toFixed(0) || 'N/A'}</td>
                            <td className="px-4 py-3 text-sm">{flight.velocity_mps?.toFixed(1) || 'N/A'}</td>
                            <td className="px-4 py-3 text-sm">
                              <span className={`px-2 py-1 rounded-full text-xs ${
                                flight.anomalous 
                                  ? 'bg-red-100 text-red-800' 
                                  : 'bg-green-100 text-green-800'
                              }`}>
                                {flight.anomalous ? 'Anomalous' : 'Normal'}
                              </span>
                            </td>
                          </tr>
                        ))
                      ) : (
                        <tr>
                          <td colSpan="5" className="px-4 py-8 text-center text-gray-500">
                            No flights in this region. Click "Fetch Latest" to load data.
                          </td>
                        </tr>
                      )}
                    </tbody>
                  </table>
                </div>
              </>
            )}
          </div>
        )}
      </div>
    </div>
  );
};

export default AirspaceCopilot;

