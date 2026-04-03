"""
MBTA V3 API Integration Module
Provides Python functions to query the MBTA V3 API for real-time transit data.
Base URL: https://api-v3.mbta.com
"""

import httpx
from typing import Optional, Dict, Any, List
from datetime import datetime

MBTA_BASE_URL = "https://api-v3.mbta.com"

class MBTAAPIClient:
    """Client for interacting with the MBTA V3 API"""
    
    def __init__(self, api_key: Optional[str] = None):
        """
        Initialize MBTA API client.
        
        Args:
            api_key: Optional API key for higher rate limits (1000 req/min vs 20 req/min)
        """
        self.api_key = api_key
        self.base_url = MBTA_BASE_URL
    
    def _build_headers(self) -> Dict[str, str]:
        """Build request headers"""
        headers = {"Accept": "application/vnd.api+json"}
        if self.api_key:
            headers["x-api-key"] = self.api_key
        return headers
    
    def _build_url(self, endpoint: str, params: Dict[str, Any]) -> str:
        """Build full URL with query parameters"""
        filtered_params = {k: str(v) for k, v in params.items() if v is not None and v != ""}
        if filtered_params:
            query_string = "&".join([f"{k}={v}" for k, v in filtered_params.items()])
            return f"{self.base_url}{endpoint}?{query_string}"
        return f"{self.base_url}{endpoint}"
    
    async def _make_request(self, endpoint: str, params: Dict[str, Any]) -> Dict[str, Any]:
        """Make async HTTP request to MBTA API"""
        url = self._build_url(endpoint, params)
        headers = self._build_headers()
        
        async with httpx.AsyncClient(timeout=10.0) as client:
            response = await client.get(url, headers=headers)
            response.raise_for_status()
            return response.json()
    
    async def get_predictions(
        self,
        stop: Optional[str] = None,
        route: Optional[str] = None,
        trip: Optional[str] = None,
        route_type: Optional[str] = None,
        direction_id: Optional[str] = None,
        include: Optional[str] = None,
        limit: Optional[int] = None,
        sort: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Get real-time arrival/departure predictions.
        
        Args:
            stop: Filter by stop ID (e.g., 'place-pktrm' for Park Street)
            route: Filter by route ID (e.g., 'Red', 'Orange', 'Green-B')
            trip: Filter by trip ID
            route_type: Filter by route type (0=Light Rail, 1=Heavy Rail, 2=CR, 3=Bus, 4=Ferry)
            direction_id: Filter by direction (0 or 1)
            include: Comma-separated relationships (stop, route, trip, vehicle, schedule, alerts)
            limit: Max number of results
            sort: Sort field (e.g., 'arrival_time', '-arrival_time')
        
        Returns:
            API response with predictions data
        """
        params = {
            "filter[stop]": stop,
            "filter[route]": route,
            "filter[trip]": trip,
            "filter[route_type]": route_type,
            "filter[direction_id]": direction_id,
            "include": include,
            "page[limit]": limit,
            "sort": sort
        }
        return await self._make_request("/predictions", params)
    
    async def get_schedules(
        self,
        stop: Optional[str] = None,
        route: Optional[str] = None,
        trip: Optional[str] = None,
        direction_id: Optional[str] = None,
        date: Optional[str] = None,
        min_time: Optional[str] = None,
        max_time: Optional[str] = None,
        include: Optional[str] = None,
        limit: Optional[int] = None,
        sort: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Get scheduled arrival/departure times.
        
        Args:
            stop: Filter by stop ID
            route: Filter by route ID
            trip: Filter by trip ID
            direction_id: Filter by direction (0 or 1)
            date: Filter by date (YYYY-MM-DD format)
            min_time: Filter by minimum time (HH:MM format)
            max_time: Filter by maximum time (HH:MM format)
            include: Comma-separated relationships (stop, route, trip, prediction)
            limit: Max number of results
            sort: Sort field (e.g., 'arrival_time', 'departure_time')
        
        Returns:
            API response with schedule data
        """
        params = {
            "filter[stop]": stop,
            "filter[route]": route,
            "filter[trip]": trip,
            "filter[direction_id]": direction_id,
            "filter[date]": date,
            "filter[min_time]": min_time,
            "filter[max_time]": max_time,
            "include": include,
            "page[limit]": limit,
            "sort": sort
        }
        return await self._make_request("/schedules", params)
    
    async def get_routes(
        self,
        route_type: Optional[str] = None,
        stop: Optional[str] = None,
        route_id: Optional[str] = None,
        direction_id: Optional[str] = None,
        include: Optional[str] = None,
        sort: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Get MBTA routes.
        
        Args:
            route_type: Filter by type (0=Light Rail, 1=Heavy Rail, 2=CR, 3=Bus, 4=Ferry)
            stop: Filter to routes serving a specific stop
            route_id: Filter by route ID(s) (comma-separated)
            direction_id: Filter by direction (0 or 1)
            include: Comma-separated relationships (stop, line, route_patterns)
            sort: Sort field
        
        Returns:
            API response with routes data
        """
        params = {
            "filter[type]": route_type,
            "filter[stop]": stop,
            "filter[id]": route_id,
            "filter[direction_id]": direction_id,
            "include": include,
            "sort": sort
        }
        return await self._make_request("/routes", params)
    
    async def get_stops(
        self,
        route: Optional[str] = None,
        route_type: Optional[str] = None,
        stop_id: Optional[str] = None,
        latitude: Optional[float] = None,
        longitude: Optional[float] = None,
        radius: Optional[str] = None,
        location_type: Optional[str] = None,
        include: Optional[str] = None,
        sort: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Get MBTA stops and stations.
        
        Args:
            route: Filter by route ID
            route_type: Filter by route type
            stop_id: Filter by stop ID(s) (comma-separated)
            latitude: Latitude for distance filtering
            longitude: Longitude for distance filtering
            radius: Radius in degrees (0.01 ≈ 0.7 miles)
            location_type: 0=stop/platform, 1=station, 2=entrance/exit, 3=generic node
            include: Comma-separated relationships (parent_station, child_stops, route, facilities)
            sort: Sort field
        
        Returns:
            API response with stops data
        """
        params = {
            "filter[route]": route,
            "filter[route_type]": route_type,
            "filter[id]": stop_id,
            "filter[latitude]": latitude,
            "filter[longitude]": longitude,
            "filter[radius]": radius,
            "filter[location_type]": location_type,
            "include": include,
            "sort": sort
        }
        return await self._make_request("/stops", params)
    
    async def get_alerts(
        self,
        route: Optional[str] = None,
        stop: Optional[str] = None,
        route_type: Optional[str] = None,
        activity: Optional[str] = None,
        datetime_filter: Optional[str] = None,
        severity: Optional[str] = None,
        lifecycle: Optional[str] = None,
        include: Optional[str] = None,
        sort: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Get current MBTA service alerts.
        
        Args:
            route: Filter by route ID
            stop: Filter by stop ID
            route_type: Filter by route type
            activity: Filter by activity (BOARD, EXIT, RIDE, USING_WHEELCHAIR, etc.)
            datetime_filter: Filter to alerts active at time ('NOW' for current)
            severity: Filter by severity (0-10, higher = more severe)
            lifecycle: Filter by lifecycle (NEW, ONGOING, ONGOING_UPCOMING, UPCOMING)
            include: Comma-separated relationships (stops, routes, trips, facilities)
            sort: Sort field (e.g., 'severity', '-severity')
        
        Returns:
            API response with alerts data
        """
        params = {
            "filter[route]": route,
            "filter[stop]": stop,
            "filter[route_type]": route_type,
            "filter[activity]": activity,
            "filter[datetime]": datetime_filter,
            "filter[severity]": severity,
            "filter[lifecycle]": lifecycle,
            "include": include,
            "sort": sort
        }
        return await self._make_request("/alerts", params)
    
    async def get_vehicles(
        self,
        route: Optional[str] = None,
        vehicle_id: Optional[str] = None,
        trip: Optional[str] = None,
        route_type: Optional[str] = None,
        direction_id: Optional[str] = None,
        label: Optional[str] = None,
        include: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Get real-time vehicle positions.
        
        Args:
            route: Filter by route ID
            vehicle_id: Filter by vehicle ID(s)
            trip: Filter by trip ID
            route_type: Filter by route type
            direction_id: Filter by direction (0 or 1)
            label: Filter by vehicle label (car number)
            include: Comma-separated relationships (stop, route, trip)
        
        Returns:
            API response with vehicle data
        """
        params = {
            "filter[route]": route,
            "filter[id]": vehicle_id,
            "filter[trip]": trip,
            "filter[route_type]": route_type,
            "filter[direction_id]": direction_id,
            "filter[label]": label,
            "include": include
        }
        return await self._make_request("/vehicles", params)
    
    async def get_facilities(
        self,
        stop: Optional[str] = None,
        facility_type: Optional[str] = None,
        facility_id: Optional[str] = None,
        include: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Get MBTA facilities info (elevators, escalators, parking, bike storage).
        
        Args:
            stop: Filter by stop/station ID
            facility_type: Filter by type (ELEVATOR, ESCALATOR, PARKING_AREA, BIKE_STORAGE)
            facility_id: Filter by facility ID(s)
            include: Comma-separated relationships (stop)
        
        Returns:
            API response with facilities data
        """
        params = {
            "filter[stop]": stop,
            "filter[type]": facility_type,
            "filter[id]": facility_id,
            "include": include
        }
        return await self._make_request("/facilities", params)


# Helper functions for formatting MBTA data for IVR

def format_prediction_for_speech(prediction: Dict[str, Any], included: List[Dict[str, Any]] = None) -> str:
    """Format a prediction for natural speech output"""
    attrs = prediction.get("attributes", {})
    relationships = prediction.get("relationships", {})
    
    # Get route and stop info from included data
    route_name = "the train"
    stop_name = "this stop"
    
    if included:
        route_id = relationships.get("route", {}).get("data", {}).get("id")
        stop_id = relationships.get("stop", {}).get("data", {}).get("id")
        
        for item in included:
            if item.get("type") == "route" and item.get("id") == route_id:
                route_name = item.get("attributes", {}).get("long_name") or item.get("attributes", {}).get("short_name", "the train")
            if item.get("type") == "stop" and item.get("id") == stop_id:
                stop_name = item.get("attributes", {}).get("name", "this stop")
    
    # Calculate time until arrival
    arrival_time = attrs.get("arrival_time")
    if arrival_time:
        try:
            arrival_dt = datetime.fromisoformat(arrival_time.replace('Z', '+00:00'))
            now = datetime.now(arrival_dt.tzinfo)
            minutes_away = int((arrival_dt - now).total_seconds() / 60)
            
            if minutes_away <= 0:
                time_str = "arriving now"
            elif minutes_away == 1:
                time_str = "arriving in 1 minute"
            else:
                time_str = f"arriving in {minutes_away} minutes"
            
            return f"{route_name} at {stop_name} is {time_str}"
        except:
            pass
    
    status = attrs.get("status")
    if status:
        return f"{route_name} at {stop_name} is {status}"
    
    return f"{route_name} at {stop_name}"


def format_alert_for_speech(alert: Dict[str, Any]) -> str:
    """Format an alert for natural speech output"""
    attrs = alert.get("attributes", {})
    header = attrs.get("header", "Service alert")
    severity = attrs.get("severity", 0)
    
    severity_text = ""
    if severity >= 7:
        severity_text = "High priority alert: "
    elif severity >= 4:
        severity_text = "Alert: "
    
    return f"{severity_text}{header}"


def format_schedule_for_speech(schedule: Dict[str, Any], included: List[Dict[str, Any]] = None) -> str:
    """Format a schedule entry for natural speech output"""
    attrs = schedule.get("attributes", {})
    relationships = schedule.get("relationships", {})
    
    route_name = "the train"
    
    if included:
        route_id = relationships.get("route", {}).get("data", {}).get("id")
        for item in included:
            if item.get("type") == "route" and item.get("id") == route_id:
                route_name = item.get("attributes", {}).get("long_name") or item.get("attributes", {}).get("short_name", "the train")
    
    departure_time = attrs.get("departure_time")
    if departure_time:
        try:
            dt = datetime.fromisoformat(departure_time.replace('Z', '+00:00'))
            time_str = dt.strftime("%I:%M %p").lstrip('0')
            return f"{route_name} departs at {time_str}"
        except:
            pass
    
    return f"{route_name}"


# Common stop IDs reference
POPULAR_STOPS = {
    "south station": "place-sstat",
    "north station": "place-north",
    "park street": "place-pktrm",
    "downtown crossing": "place-dwnxg",
    "government center": "place-gover",
    "state": "place-state",
    "harvard": "place-harsq",
    "kendall": "place-knncl",
    "kendall mit": "place-knncl",
    "porter": "place-portr",
    "davis": "place-davis",
    "alewife": "place-alfcl",
    "haymarket": "place-haecl",
    "back bay": "place-bbsta",
    "ruggles": "place-ruggl",
    "oak grove": "place-ogmnl",
    "forest hills": "place-forhl",
    "wonderland": "place-wondl",
    "bowdoin": "place-bomnl",
}

# Route IDs reference
ROUTE_IDS = {
    "red line": "Red",
    "red": "Red",
    "orange line": "Orange",
    "orange": "Orange",
    "blue line": "Blue",
    "blue": "Blue",
    "green line b": "Green-B",
    "green b": "Green-B",
    "green line c": "Green-C",
    "green c": "Green-C",
    "green line d": "Green-D",
    "green d": "Green-D",
    "green line e": "Green-E",
    "green e": "Green-E",
}
