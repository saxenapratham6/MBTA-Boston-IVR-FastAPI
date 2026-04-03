import { useState, useCallback, useRef, useEffect } from "react";

// ============================================================================
// MBTA V3 API — AI TOOL DEFINITIONS
// These tool definitions can be used with Claude's tool_use / function calling
// to let an AI assistant query the MBTA V3 API via HTTP.
// Base URL: https://api-v3.mbta.com
// No API key required for experimentation (20 req/min without key).
// ============================================================================

const MBTA_TOOLS = [
  {
    name: "mbta_get_predictions",
    description:
      "Get real-time arrival/departure predictions for MBTA transit. A filter (stop, route, or trip) MUST be provided. Returns predicted times, status, direction, and relationships to stops/routes/trips/vehicles. Use this to answer questions like 'When is the next Red Line train at Park Street?' or 'What trains are coming to South Station?'",
    input_schema: {
      type: "object",
      properties: {
        "filter[stop]": {
          type: "string",
          description:
            "Filter by stop ID (e.g. 'place-sstat' for South Station, 'place-pktrm' for Park Street). Use parent station IDs to include all child stops. Multiple IDs comma-separated.",
        },
        "filter[route]": {
          type: "string",
          description:
            "Filter by route ID (e.g. 'Red', 'Orange', 'Green-B', 'CR-Worcester', '1'). Multiple IDs comma-separated.",
        },
        "filter[route_type]": {
          type: "string",
          description:
            "Filter by route type: 0=Light Rail (Green Line), 1=Heavy Rail (Red/Orange/Blue), 2=Commuter Rail, 3=Bus, 4=Ferry. Multiple comma-separated.",
        },
        "filter[trip]": {
          type: "string",
          description: "Filter by trip ID.",
        },
        "filter[direction_id]": {
          type: "string",
          description:
            "Filter by direction: 0 or 1. Meaning varies by route (e.g. 0=Outbound, 1=Inbound). Must be used with filter[route].",
        },
        include: {
          type: "string",
          description:
            "Comma-separated relationships to include: stop, route, trip, vehicle, schedule, alerts. Example: 'stop,route,vehicle'",
        },
        "page[limit]": {
          type: "integer",
          description: "Max number of results to return. Default 20.",
        },
        sort: {
          type: "string",
          description:
            "Sort results. e.g. 'arrival_time', '-arrival_time', 'departure_time'. Prefix with '-' for descending.",
        },
      },
      required: [],
    },
  },
  {
    name: "mbta_get_routes",
    description:
      "List MBTA transit routes. Returns route names, colors, descriptions, directions, and fare classes. Use to find route IDs, explore available lines, or answer questions like 'What bus routes are there?' or 'Show me all subway lines.'",
    input_schema: {
      type: "object",
      properties: {
        "filter[type]": {
          type: "string",
          description:
            "Filter by route type: 0=Light Rail, 1=Heavy Rail, 2=Commuter Rail, 3=Bus, 4=Ferry. Multiple comma-separated.",
        },
        "filter[stop]": {
          type: "string",
          description: "Filter to routes serving a specific stop ID.",
        },
        "filter[id]": {
          type: "string",
          description:
            "Filter by route ID(s). Multiple comma-separated. e.g. 'Red,Orange,Blue'",
        },
        "filter[direction_id]": {
          type: "string",
          description: "Filter by direction_id (0 or 1).",
        },
        include: {
          type: "string",
          description: "Include related resources: stop, line, route_patterns.",
        },
        sort: {
          type: "string",
          description:
            "Sort by field: 'long_name', 'short_name', 'type', etc.",
        },
      },
      required: [],
    },
  },
  {
    name: "mbta_get_stops",
    description:
      "List MBTA stops and stations. Returns stop names, coordinates, accessibility info, and parent station relationships. Use to find stop IDs, search for stations, or answer 'What stops are on the Red Line?' or 'Find the closest T station.'",
    input_schema: {
      type: "object",
      properties: {
        "filter[route]": {
          type: "string",
          description:
            "Filter stops by route ID. e.g. 'Red' for Red Line stops.",
        },
        "filter[route_type]": {
          type: "string",
          description:
            "Filter by route type: 0=Light Rail, 1=Heavy Rail, 2=Commuter Rail, 3=Bus, 4=Ferry.",
        },
        "filter[id]": {
          type: "string",
          description:
            "Filter by stop ID(s). e.g. 'place-sstat,place-north'",
        },
        "filter[latitude]": {
          type: "number",
          description:
            "Latitude for distance-based filtering. Requires filter[longitude] and filter[radius].",
        },
        "filter[longitude]": {
          type: "number",
          description: "Longitude for distance-based filtering.",
        },
        "filter[radius]": {
          type: "string",
          description:
            "Radius in degrees for distance filter. 0.01 ≈ 0.7 miles.",
        },
        "filter[location_type]": {
          type: "string",
          description:
            "0=stop/platform, 1=station, 2=entrance/exit, 3=generic node.",
        },
        include: {
          type: "string",
          description:
            "Include related resources: parent_station, child_stops, route, facilities.",
        },
        sort: {
          type: "string",
          description: "Sort by field: 'name', 'distance', etc.",
        },
      },
      required: [],
    },
  },
  {
    name: "mbta_get_schedules",
    description:
      "Get scheduled arrival/departure times for MBTA transit. Unlike predictions, these are the planned timetable. A filter (stop, route, or trip) is required. Use for questions like 'What is the Red Line schedule?' or 'When does the last commuter rail leave?'",
    input_schema: {
      type: "object",
      properties: {
        "filter[stop]": {
          type: "string",
          description: "Filter by stop ID. Required unless other filter used.",
        },
        "filter[route]": {
          type: "string",
          description: "Filter by route ID.",
        },
        "filter[trip]": {
          type: "string",
          description: "Filter by trip ID.",
        },
        "filter[direction_id]": {
          type: "string",
          description: "Filter by direction (0 or 1). Use with filter[route].",
        },
        "filter[date]": {
          type: "string",
          description: "Filter by date in YYYY-MM-DD format.",
        },
        "filter[min_time]": {
          type: "string",
          description: "Filter by minimum time in HH:MM format.",
        },
        "filter[max_time]": {
          type: "string",
          description: "Filter by maximum time in HH:MM format.",
        },
        include: {
          type: "string",
          description:
            "Include relationships: stop, route, trip, prediction.",
        },
        sort: {
          type: "string",
          description: "Sort by: 'arrival_time', 'departure_time', etc.",
        },
        "page[limit]": {
          type: "integer",
          description: "Max results to return.",
        },
      },
      required: [],
    },
  },
  {
    name: "mbta_get_alerts",
    description:
      "Get current MBTA service alerts, delays, and disruptions. Returns alert messages, affected routes/stops, severity, and active periods. Use for 'Are there any delays on the Orange Line?' or 'What service alerts are active right now?'",
    input_schema: {
      type: "object",
      properties: {
        "filter[route]": {
          type: "string",
          description: "Filter alerts by route ID. e.g. 'Red,Orange'",
        },
        "filter[stop]": {
          type: "string",
          description: "Filter alerts by stop ID.",
        },
        "filter[route_type]": {
          type: "string",
          description: "Filter by route type (0-4).",
        },
        "filter[activity]": {
          type: "string",
          description:
            "Filter by activity: BOARD, EXIT, RIDE, USING_WHEELCHAIR, etc. Multiple comma-separated.",
        },
        "filter[datetime]": {
          type: "string",
          description:
            "Filter to alerts active at a specific time. 'NOW' for current.",
        },
        "filter[severity]": {
          type: "string",
          description:
            "Filter by severity: 0-10. Higher = more severe. Multiple comma-separated.",
        },
        "filter[lifecycle]": {
          type: "string",
          description:
            "Filter by lifecycle: NEW, ONGOING, ONGOING_UPCOMING, UPCOMING.",
        },
        include: {
          type: "string",
          description: "Include: stops, routes, trips, facilities.",
        },
        sort: {
          type: "string",
          description: "Sort: 'severity', '-severity', 'updated_at', etc.",
        },
      },
      required: [],
    },
  },
  {
    name: "mbta_get_vehicles",
    description:
      "Get real-time vehicle positions on MBTA transit. Returns GPS coordinates, bearing, speed, current status, and associated route/trip/stop. Use for 'Where is my bus?' or 'Track the Red Line trains.'",
    input_schema: {
      type: "object",
      properties: {
        "filter[route]": {
          type: "string",
          description: "Filter by route ID. e.g. 'Red' or '1'",
        },
        "filter[id]": {
          type: "string",
          description: "Filter by vehicle ID(s).",
        },
        "filter[trip]": {
          type: "string",
          description: "Filter by trip ID.",
        },
        "filter[route_type]": {
          type: "string",
          description: "Filter by route type (0-4).",
        },
        "filter[direction_id]": {
          type: "string",
          description: "Filter by direction (0 or 1).",
        },
        "filter[label]": {
          type: "string",
          description: "Filter by vehicle label (car number).",
        },
        include: {
          type: "string",
          description: "Include: stop, route, trip.",
        },
      },
      required: [],
    },
  },
  {
    name: "mbta_get_facilities",
    description:
      "Get MBTA facilities info: elevators, escalators, parking lots, bike storage. Use to check 'Is the elevator at Park Street working?' or 'Which stations have parking?'",
    input_schema: {
      type: "object",
      properties: {
        "filter[stop]": {
          type: "string",
          description: "Filter facilities by stop/station ID.",
        },
        "filter[type]": {
          type: "string",
          description:
            "Filter by facility type: ELEVATOR, ESCALATOR, PARKING_AREA, BIKE_STORAGE, etc.",
        },
        "filter[id]": {
          type: "string",
          description: "Filter by facility ID(s).",
        },
        include: {
          type: "string",
          description: "Include: stop.",
        },
      },
      required: [],
    },
  },
];

// ============================================================================
// HELPER: Build URL from tool name + input params
// ============================================================================
const ENDPOINT_MAP = {
  mbta_get_predictions: "/predictions",
  mbta_get_routes: "/routes",
  mbta_get_stops: "/stops",
  mbta_get_schedules: "/schedules",
  mbta_get_alerts: "/alerts",
  mbta_get_vehicles: "/vehicles",
  mbta_get_facilities: "/facilities",
};

function buildMbtaUrl(toolName, params) {
  const base = "https://api-v3.mbta.com" + ENDPOINT_MAP[toolName];
  const query = new URLSearchParams();
  Object.entries(params || {}).forEach(([k, v]) => {
    if (v !== undefined && v !== null && v !== "") query.append(k, String(v));
  });
  return query.toString() ? `${base}?${query}` : base;
}

// ============================================================================
// COMMON STOP IDS REFERENCE
// ============================================================================
const POPULAR_STOPS = [
  { id: "place-sstat", name: "South Station", lines: "Red, CR" },
  { id: "place-north", name: "North Station", lines: "Orange, Green, CR" },
  { id: "place-pktrm", name: "Park Street", lines: "Red, Green" },
  { id: "place-dwnxg", name: "Downtown Crossing", lines: "Red, Orange" },
  { id: "place-gover", name: "Government Center", lines: "Blue, Green" },
  { id: "place-state", name: "State", lines: "Blue, Orange" },
  { id: "place-harsq", name: "Harvard", lines: "Red" },
  { id: "place-knncl", name: "Kendall/MIT", lines: "Red" },
  { id: "place-portr", name: "Porter", lines: "Red, CR" },
  { id: "place-davis", name: "Davis", lines: "Red" },
  { id: "place-alfcl", name: "Alewife", lines: "Red" },
  { id: "place-haecl", name: "Haymarket", lines: "Orange, Green" },
  { id: "place-bbsta", name: "Back Bay", lines: "Orange, CR" },
  { id: "place-ruMDl", name: "Ruggles", lines: "Orange, CR" },
  { id: "place-ogmnl", name: "Oak Grove", lines: "Orange" },
  { id: "place-forhl", name: "Forest Hills", lines: "Orange" },
  { id: "place-wondl", name: "Wonderland", lines: "Blue" },
  { id: "place-bomnl", name: "Bowdoin", lines: "Blue" },
];

const SUBWAY_ROUTES = [
  { id: "Red", name: "Red Line", color: "#DA291C" },
  { id: "Orange", name: "Orange Line", color: "#ED8B00" },
  { id: "Blue", name: "Blue Line", color: "#003DA5" },
  { id: "Green-B", name: "Green Line B", color: "#00843D" },
  { id: "Green-C", name: "Green Line C", color: "#00843D" },
  { id: "Green-D", name: "Green Line D", color: "#00843D" },
  { id: "Green-E", name: "Green Line E", color: "#00843D" },
];

// ============================================================================
// REACT DEMO APP
// ============================================================================

const fonts = `
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:ital,opsz,wght@0,9..40,300;0,9..40,500;0,9..40,700;1,9..40,400&family=JetBrains+Mono:wght@400;500&display=swap');
`;

export default function MBTAToolDemo() {
  const [activeTab, setActiveTab] = useState("demo");
  const [selectedTool, setSelectedTool] = useState("mbta_get_predictions");
  const [params, setParams] = useState({ "filter[stop]": "place-pktrm", include: "stop,route", "page[limit]": 5 });
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const resultRef = useRef(null);

  const currentTool = MBTA_TOOLS.find((t) => t.name === selectedTool);

  const handleToolChange = (name) => {
    setSelectedTool(name);
    setResult(null);
    setError(null);
    const defaults = {
      mbta_get_predictions: { "filter[stop]": "place-pktrm", include: "stop,route", "page[limit]": 5 },
      mbta_get_routes: { "filter[type]": "0,1" },
      mbta_get_stops: { "filter[route]": "Red", "filter[location_type]": "1" },
      mbta_get_schedules: { "filter[stop]": "place-sstat", "filter[route]": "Red", "page[limit]": 5 },
      mbta_get_alerts: { "filter[route_type]": "0,1", "filter[datetime]": "NOW" },
      mbta_get_vehicles: { "filter[route]": "Red", include: "stop,trip" },
      mbta_get_facilities: { "filter[stop]": "place-pktrm", "filter[type]": "ELEVATOR,ESCALATOR" },
    };
    setParams(defaults[name] || {});
  };

  const executeCall = useCallback(async () => {
    setLoading(true);
    setError(null);
    setResult(null);
    try {
      const url = buildMbtaUrl(selectedTool, params);
      const res = await fetch(url, { headers: { Accept: "application/vnd.api+json" } });
      if (!res.ok) throw new Error(`HTTP ${res.status}: ${res.statusText}`);
      const data = await res.json();
      setResult(data);
      setTimeout(() => resultRef.current?.scrollIntoView({ behavior: "smooth", block: "start" }), 100);
    } catch (e) {
      setError(e.message);
    } finally {
      setLoading(false);
    }
  }, [selectedTool, params]);

  const formatTime = (iso) => {
    if (!iso) return "—";
    return new Date(iso).toLocaleTimeString("en-US", { hour: "numeric", minute: "2-digit" });
  };

  const getIncluded = (type, id) => {
    if (!result?.included) return null;
    return result.included.find((i) => i.type === type && i.id === id);
  };

  // Render nicely formatted results based on tool type
  const renderResults = () => {
    if (!result?.data) return null;
    const data = Array.isArray(result.data) ? result.data : [result.data];
    if (data.length === 0) return <div style={s.emptyState}>No results found for this query.</div>;

    if (selectedTool === "mbta_get_predictions") {
      return (
        <div style={s.cardGrid}>
          {data.slice(0, 15).map((p, i) => {
            const route = getIncluded("route", p.relationships?.route?.data?.id);
            const stop = getIncluded("stop", p.relationships?.stop?.data?.id);
            const routeColor = route?.attributes?.color ? `#${route.attributes.color}` : "#666";
            const arr = p.attributes.arrival_time;
            const dep = p.attributes.departure_time;
            const status = p.attributes.status;
            const minsAway = arr ? Math.max(0, Math.round((new Date(arr) - Date.now()) / 60000)) : null;
            return (
              <div key={p.id || i} style={{ ...s.card, borderLeft: `4px solid ${routeColor}` }}>
                <div style={s.cardHeader}>
                  <span style={{ ...s.routeBadge, background: routeColor }}>
                    {route?.attributes?.short_name || p.relationships?.route?.data?.id || "?"}
                  </span>
                  <span style={s.directionLabel}>
                    {p.attributes.direction_id === 0 ? "Outbound" : "Inbound"}
                  </span>
                </div>
                <div style={s.stationName}>{stop?.attributes?.name || p.relationships?.stop?.data?.id || "Unknown"}</div>
                <div style={s.timeRow}>
                  {status ? (
                    <span style={s.statusBadge}>{status}</span>
                  ) : minsAway !== null ? (
                    <span style={s.countdown}>{minsAway === 0 ? "Now" : `${minsAway} min`}</span>
                  ) : (
                    <span style={s.countdown}>—</span>
                  )}
                  <span style={s.timeDetail}>
                    {arr && `Arr ${formatTime(arr)}`}
                    {arr && dep && " · "}
                    {dep && `Dep ${formatTime(dep)}`}
                  </span>
                </div>
              </div>
            );
          })}
        </div>
      );
    }

    if (selectedTool === "mbta_get_routes") {
      return (
        <div style={s.cardGrid}>
          {data.map((r, i) => {
            const color = r.attributes.color ? `#${r.attributes.color}` : "#666";
            return (
              <div key={r.id || i} style={{ ...s.card, borderLeft: `4px solid ${color}` }}>
                <div style={s.cardHeader}>
                  <span style={{ ...s.routeBadge, background: color }}>{r.attributes.short_name || r.id}</span>
                  <span style={s.directionLabel}>Type {r.attributes.type}</span>
                </div>
                <div style={s.stationName}>{r.attributes.long_name}</div>
                <div style={{ ...s.timeDetail, marginTop: 4 }}>{r.attributes.description}</div>
                <div style={{ ...s.timeDetail, marginTop: 2, fontSize: 11 }}>
                  Directions: {r.attributes.direction_names?.join(" / ")}
                </div>
              </div>
            );
          })}
        </div>
      );
    }

    if (selectedTool === "mbta_get_alerts") {
      return (
        <div style={s.cardGrid}>
          {data.slice(0, 10).map((a, i) => {
            const sev = a.attributes.severity;
            const sevColor = sev >= 7 ? "#DA291C" : sev >= 4 ? "#ED8B00" : "#00843D";
            return (
              <div key={a.id || i} style={{ ...s.card, borderLeft: `4px solid ${sevColor}` }}>
                <div style={s.cardHeader}>
                  <span style={{ ...s.routeBadge, background: sevColor, fontSize: 10 }}>SEV {sev}</span>
                  <span style={s.directionLabel}>{a.attributes.lifecycle}</span>
                </div>
                <div style={s.stationName}>{a.attributes.header}</div>
                <div style={{ ...s.timeDetail, marginTop: 4, maxHeight: 60, overflow: "hidden" }}>
                  {a.attributes.description?.slice(0, 200)}
                </div>
                <div style={{ ...s.timeDetail, marginTop: 4, fontSize: 10, opacity: 0.6 }}>
                  Updated: {formatTime(a.attributes.updated_at)}
                </div>
              </div>
            );
          })}
        </div>
      );
    }

    // Fallback: raw JSON
    return (
      <pre style={s.rawJson}>{JSON.stringify(result, null, 2).slice(0, 6000)}</pre>
    );
  };

  return (
    <div style={s.wrapper}>
      <style>{fonts}</style>
      <div style={s.header}>
        <div style={s.logoRow}>
          <div style={s.logoMark}>T</div>
          <div>
            <h1 style={s.title}>MBTA V3 API Tools</h1>
            <p style={s.subtitle}>AI-ready tool definitions for Claude function calling</p>
          </div>
        </div>
        <div style={s.tabBar}>
          {[
            { id: "demo", label: "Live Explorer" },
            { id: "tools", label: "Tool Definitions" },
            { id: "ref", label: "Quick Reference" },
          ].map((t) => (
            <button
              key={t.id}
              onClick={() => setActiveTab(t.id)}
              style={activeTab === t.id ? { ...s.tab, ...s.tabActive } : s.tab}
            >
              {t.label}
            </button>
          ))}
        </div>
      </div>

      <div style={s.body}>
        {/* ===== LIVE EXPLORER TAB ===== */}
        {activeTab === "demo" && (
          <div>
            <div style={s.toolSelector}>
              {MBTA_TOOLS.map((t) => (
                <button
                  key={t.name}
                  onClick={() => handleToolChange(t.name)}
                  style={selectedTool === t.name ? { ...s.toolBtn, ...s.toolBtnActive } : s.toolBtn}
                >
                  {t.name.replace("mbta_get_", "")}
                </button>
              ))}
            </div>

            <div style={s.descBox}>
              <strong style={{ color: "#1a1a2e" }}>{currentTool.name}</strong>
              <p style={{ margin: "4px 0 0", fontSize: 13, opacity: 0.8 }}>{currentTool.description}</p>
            </div>

            <div style={s.paramsSection}>
              <h3 style={s.sectionTitle}>Parameters</h3>
              <div style={s.paramsGrid}>
                {Object.entries(currentTool.input_schema.properties).map(([key, schema]) => (
                  <div key={key} style={s.paramRow}>
                    <label style={s.paramLabel}>{key}</label>
                    <input
                      style={s.paramInput}
                      placeholder={schema.description?.slice(0, 60)}
                      value={params[key] || ""}
                      onChange={(e) =>
                        setParams((p) => {
                          const next = { ...p };
                          if (e.target.value) next[key] = e.target.value;
                          else delete next[key];
                          return next;
                        })
                      }
                    />
                  </div>
                ))}
              </div>
            </div>

            <div style={{ display: "flex", alignItems: "center", gap: 12, marginBottom: 16 }}>
              <button onClick={executeCall} disabled={loading} style={s.runBtn}>
                {loading ? "Fetching..." : "Execute API Call"}
              </button>
              <code style={s.urlPreview}>{buildMbtaUrl(selectedTool, params)}</code>
            </div>

            {error && <div style={s.errorBox}>Error: {error}</div>}

            <div ref={resultRef}>
              {result && (
                <div>
                  <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: 8 }}>
                    <h3 style={s.sectionTitle}>Results ({Array.isArray(result.data) ? result.data.length : 1})</h3>
                  </div>
                  {renderResults()}
                  <details style={{ marginTop: 16 }}>
                    <summary style={{ cursor: "pointer", fontSize: 13, color: "#666", fontFamily: "DM Sans" }}>
                      Raw JSON Response
                    </summary>
                    <pre style={s.rawJson}>{JSON.stringify(result, null, 2).slice(0, 8000)}</pre>
                  </details>
                </div>
              )}
            </div>
          </div>
        )}

        {/* ===== TOOL DEFINITIONS TAB ===== */}
        {activeTab === "tools" && (
          <div>
            <p style={{ fontFamily: "DM Sans", fontSize: 14, color: "#555", marginBottom: 16 }}>
              Copy these tool definitions into your Claude API <code>tools</code> parameter or system prompt. Each tool maps to an MBTA V3 API endpoint via HTTP GET.
            </p>
            <h3 style={s.sectionTitle}>System Prompt Snippet</h3>
            <pre style={s.rawJson}>{`You have access to the MBTA V3 API tools to get real-time Boston transit data.
Base URL: https://api-v3.mbta.com
All requests are GET with query parameters. No auth required (20 req/min).

When using these tools:
- Predictions REQUIRE at least one filter (stop, route, or trip)
- Use parent station IDs like "place-sstat" (South Station) for stop filters
- Include related data with the "include" parameter (e.g. "stop,route,vehicle")
- Route types: 0=Light Rail, 1=Heavy Rail, 2=Commuter Rail, 3=Bus, 4=Ferry
- Direction IDs: 0 and 1 (meaning varies per route, check route.direction_names)

To execute: GET {base_url}{endpoint}?{params}
Parse the JSON:API response — data[] has resources, included[] has related resources.`}</pre>

            <h3 style={{ ...s.sectionTitle, marginTop: 24 }}>Tool Definitions (JSON)</h3>
            <pre style={s.rawJson}>{JSON.stringify(MBTA_TOOLS, null, 2)}</pre>

            <h3 style={{ ...s.sectionTitle, marginTop: 24 }}>HTTP Execution Function</h3>
            <pre style={s.rawJson}>{`// Handler for executing MBTA tool calls from Claude
async function executeMbtaTool(toolName, toolInput) {
  const endpoints = {
    mbta_get_predictions: "/predictions",
    mbta_get_routes: "/routes",
    mbta_get_stops: "/stops",
    mbta_get_schedules: "/schedules",
    mbta_get_alerts: "/alerts",
    mbta_get_vehicles: "/vehicles",
    mbta_get_facilities: "/facilities",
  };

  const base = "https://api-v3.mbta.com" + endpoints[toolName];
  const query = new URLSearchParams();
  
  // Optional: add your API key for 1000 req/min
  // query.append("api_key", "YOUR_API_KEY");
  
  for (const [key, val] of Object.entries(toolInput)) {
    if (val !== undefined && val !== null && val !== "") {
      query.append(key, String(val));
    }
  }

  const url = query.toString() ? base + "?" + query : base;
  const res = await fetch(url, {
    headers: { "Accept": "application/vnd.api+json" }
  });

  if (!res.ok) {
    return { error: \`HTTP \${res.status}: \${res.statusText}\` };
  }

  return await res.json();
}`}</pre>

            <h3 style={{ ...s.sectionTitle, marginTop: 24 }}>Claude API Integration Example</h3>
            <pre style={s.rawJson}>{`const response = await fetch("https://api.anthropic.com/v1/messages", {
  method: "POST",
  headers: { "Content-Type": "application/json" },
  body: JSON.stringify({
    model: "claude-sonnet-4-20250514",
    max_tokens: 1024,
    system: "You are an MBTA transit assistant. Use the MBTA tools to answer rider questions with real-time data.",
    tools: ${JSON.stringify(MBTA_TOOLS.slice(0, 1), null, 2).split('\n').map((l, i) => i === 0 ? l : '    ' + l).join('\n')}
    // ... include all MBTA_TOOLS here
    ,
    messages: [
      { role: "user", content: "When is the next Red Line train at Park Street?" }
    ]
  })
});

// When Claude responds with a tool_use block:
// 1. Extract tool name and input
// 2. Call executeMbtaTool(name, input)
// 3. Send result back as tool_result message`}</pre>
          </div>
        )}

        {/* ===== QUICK REFERENCE TAB ===== */}
        {activeTab === "ref" && (
          <div>
            <h3 style={s.sectionTitle}>Popular Station IDs</h3>
            <div style={{ ...s.cardGrid, gridTemplateColumns: "repeat(auto-fill, minmax(220px, 1fr))" }}>
              {POPULAR_STOPS.map((st) => (
                <div key={st.id} style={{ ...s.card, borderLeft: "4px solid #003DA5", padding: "10px 14px" }}>
                  <div style={{ fontWeight: 700, fontSize: 14, color: "#1a1a2e" }}>{st.name}</div>
                  <code style={{ fontSize: 12, color: "#003DA5" }}>{st.id}</code>
                  <div style={{ fontSize: 11, color: "#888", marginTop: 2 }}>{st.lines}</div>
                </div>
              ))}
            </div>

            <h3 style={{ ...s.sectionTitle, marginTop: 24 }}>Subway Route IDs</h3>
            <div style={{ display: "flex", flexWrap: "wrap", gap: 8 }}>
              {SUBWAY_ROUTES.map((r) => (
                <div key={r.id} style={{ ...s.routeBadge, background: r.color, fontSize: 13, padding: "6px 14px" }}>
                  {r.id} — {r.name}
                </div>
              ))}
            </div>

            <h3 style={{ ...s.sectionTitle, marginTop: 24 }}>Route Types</h3>
            <div style={{ fontFamily: "DM Sans", fontSize: 14, lineHeight: 1.8, color: "#444" }}>
              <div><code style={s.inlineCode}>0</code> — Light Rail (Green Line, Mattapan)</div>
              <div><code style={s.inlineCode}>1</code> — Heavy Rail (Red, Orange, Blue)</div>
              <div><code style={s.inlineCode}>2</code> — Commuter Rail</div>
              <div><code style={s.inlineCode}>3</code> — Bus</div>
              <div><code style={s.inlineCode}>4</code> — Ferry</div>
            </div>

            <h3 style={{ ...s.sectionTitle, marginTop: 24 }}>Example API Calls</h3>
            <pre style={s.rawJson}>{`# Predictions at Park Street with stop and route info
GET https://api-v3.mbta.com/predictions?filter[stop]=place-pktrm&include=stop,route&page[limit]=5

# All subway routes
GET https://api-v3.mbta.com/routes?filter[type]=0,1

# Red Line stops (stations only)
GET https://api-v3.mbta.com/stops?filter[route]=Red&filter[location_type]=1

# Current alerts for subway
GET https://api-v3.mbta.com/alerts?filter[route_type]=0,1&filter[datetime]=NOW

# Live vehicle positions on Orange Line
GET https://api-v3.mbta.com/vehicles?filter[route]=Orange&include=stop,trip

# Schedule at South Station for Commuter Rail
GET https://api-v3.mbta.com/schedules?filter[stop]=place-sstat&filter[route_type]=2&page[limit]=10

# Elevators and escalators at Downtown Crossing
GET https://api-v3.mbta.com/facilities?filter[stop]=place-dwnxg&filter[type]=ELEVATOR,ESCALATOR`}</pre>

            <h3 style={{ ...s.sectionTitle, marginTop: 24 }}>Rate Limits</h3>
            <div style={{ fontFamily: "DM Sans", fontSize: 14, color: "#444", lineHeight: 1.8 }}>
              <div><strong>Without API key:</strong> 20 requests/minute</div>
              <div><strong>With API key:</strong> 1,000 requests/minute</div>
              <div style={{ marginTop: 4, fontSize: 12, color: "#888" }}>
                Free API keys at <code style={s.inlineCode}>api-v3.mbta.com</code>
              </div>
            </div>
          </div>
        )}
      </div>
    </div>
  );
}

// ============================================================================
// STYLES
// ============================================================================
const s = {
  wrapper: {
    fontFamily: "'DM Sans', sans-serif",
    background: "#f5f5f0",
    minHeight: "100vh",
    color: "#1a1a2e",
  },
  header: {
    background: "linear-gradient(135deg, #1a1a2e 0%, #16213e 100%)",
    padding: "24px 24px 0",
  },
  logoRow: { display: "flex", alignItems: "center", gap: 14, marginBottom: 16 },
  logoMark: {
    width: 44,
    height: 44,
    borderRadius: 10,
    background: "#DA291C",
    color: "#fff",
    fontSize: 24,
    fontWeight: 700,
    display: "flex",
    alignItems: "center",
    justifyContent: "center",
    letterSpacing: -1,
  },
  title: { margin: 0, fontSize: 22, fontWeight: 700, color: "#fff", letterSpacing: -0.5 },
  subtitle: { margin: 0, fontSize: 13, color: "rgba(255,255,255,0.55)", fontWeight: 400 },
  tabBar: { display: "flex", gap: 2 },
  tab: {
    padding: "10px 20px",
    fontSize: 13,
    fontWeight: 500,
    fontFamily: "'DM Sans', sans-serif",
    background: "rgba(255,255,255,0.08)",
    color: "rgba(255,255,255,0.6)",
    border: "none",
    borderRadius: "8px 8px 0 0",
    cursor: "pointer",
    transition: "all 0.2s",
  },
  tabActive: {
    background: "#f5f5f0",
    color: "#1a1a2e",
  },
  body: { padding: 24, maxWidth: 960, margin: "0 auto" },
  toolSelector: { display: "flex", flexWrap: "wrap", gap: 6, marginBottom: 16 },
  toolBtn: {
    padding: "7px 14px",
    fontSize: 12,
    fontWeight: 500,
    fontFamily: "'DM Sans', sans-serif",
    background: "#fff",
    color: "#555",
    border: "1px solid #ddd",
    borderRadius: 6,
    cursor: "pointer",
    transition: "all 0.15s",
    textTransform: "capitalize",
  },
  toolBtnActive: {
    background: "#1a1a2e",
    color: "#fff",
    borderColor: "#1a1a2e",
  },
  descBox: {
    background: "#fff",
    border: "1px solid #e8e8e0",
    borderRadius: 8,
    padding: "12px 16px",
    marginBottom: 16,
    fontSize: 13,
    lineHeight: 1.5,
    color: "#444",
  },
  sectionTitle: {
    fontFamily: "'DM Sans', sans-serif",
    fontSize: 14,
    fontWeight: 700,
    color: "#1a1a2e",
    marginBottom: 10,
    marginTop: 0,
    textTransform: "uppercase",
    letterSpacing: 0.5,
  },
  paramsSection: { marginBottom: 16 },
  paramsGrid: { display: "grid", gridTemplateColumns: "repeat(auto-fill, minmax(280px, 1fr))", gap: 8 },
  paramRow: { display: "flex", flexDirection: "column", gap: 3 },
  paramLabel: {
    fontSize: 11,
    fontWeight: 500,
    color: "#888",
    fontFamily: "'JetBrains Mono', monospace",
  },
  paramInput: {
    padding: "7px 10px",
    fontSize: 13,
    fontFamily: "'JetBrains Mono', monospace",
    border: "1px solid #ddd",
    borderRadius: 6,
    background: "#fff",
    color: "#1a1a2e",
    outline: "none",
  },
  runBtn: {
    padding: "10px 24px",
    fontSize: 14,
    fontWeight: 700,
    fontFamily: "'DM Sans', sans-serif",
    background: "#DA291C",
    color: "#fff",
    border: "none",
    borderRadius: 8,
    cursor: "pointer",
    flexShrink: 0,
    transition: "opacity 0.15s",
  },
  urlPreview: {
    fontSize: 11,
    fontFamily: "'JetBrains Mono', monospace",
    color: "#888",
    wordBreak: "break-all",
    lineHeight: 1.4,
  },
  errorBox: {
    background: "#FFF0F0",
    border: "1px solid #FFCCCC",
    borderRadius: 8,
    padding: "10px 14px",
    color: "#DA291C",
    fontSize: 13,
    marginBottom: 16,
  },
  cardGrid: {
    display: "grid",
    gridTemplateColumns: "repeat(auto-fill, minmax(260px, 1fr))",
    gap: 10,
  },
  card: {
    background: "#fff",
    border: "1px solid #e8e8e0",
    borderRadius: 8,
    padding: "12px 16px",
    transition: "box-shadow 0.15s",
  },
  cardHeader: { display: "flex", alignItems: "center", gap: 8, marginBottom: 6 },
  routeBadge: {
    color: "#fff",
    fontSize: 12,
    fontWeight: 700,
    padding: "2px 8px",
    borderRadius: 4,
    fontFamily: "'DM Sans', sans-serif",
  },
  directionLabel: { fontSize: 11, color: "#999", fontWeight: 500 },
  stationName: { fontSize: 15, fontWeight: 700, color: "#1a1a2e", marginBottom: 4 },
  timeRow: { display: "flex", alignItems: "center", gap: 10 },
  countdown: { fontSize: 20, fontWeight: 700, color: "#DA291C", fontFamily: "'JetBrains Mono', monospace" },
  statusBadge: {
    fontSize: 12,
    fontWeight: 700,
    color: "#ED8B00",
    background: "#FFF8EE",
    padding: "2px 8px",
    borderRadius: 4,
  },
  timeDetail: { fontSize: 12, color: "#888", fontFamily: "'JetBrains Mono', monospace" },
  rawJson: {
    background: "#1a1a2e",
    color: "#a0d8b0",
    padding: 16,
    borderRadius: 8,
    fontSize: 12,
    lineHeight: 1.5,
    fontFamily: "'JetBrains Mono', monospace",
    overflow: "auto",
    maxHeight: 500,
    whiteSpace: "pre-wrap",
    wordBreak: "break-all",
  },
  emptyState: {
    textAlign: "center",
    padding: 40,
    color: "#999",
    fontSize: 14,
    fontStyle: "italic",
  },
  inlineCode: {
    background: "#eee",
    padding: "1px 6px",
    borderRadius: 4,
    fontSize: 12,
    fontFamily: "'JetBrains Mono', monospace",
    color: "#DA291C",
  },
};
