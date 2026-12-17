""" Runtime monitor utility"""

from dataclasses import dataclass
import threading


@dataclass
class MonitorSnapshot: # pylint: disable=too-many-instance-attributes # type: ignore
    """Monitor snapsho variables"""

    gps: bool
    ogn_connected: bool
    gdl90in1_connected: bool
    gdl90in1_recieved: int
    gdl90in2_connected: bool
    gdl90in2_recieved: int
    ogn_recieved: int
    opensky_connected: bool
    opensky_recieved: int
    gdl90_connected: bool
    gdl90_sent: int
    opensky_api_credits_plan: int
    opensky_api_credits_remaining: int | str
    area_lat: float
    area_lon: float
    area_radius: float


class RuntimeMonitor: # pylint: disable=too-many-instance-attributes # type: ignore
    """Thread-safe container for runtime status, area position, and counters."""

    def __init__(self, area_lat: float, area_lon: float, area_radius: float) -> None:
        self._lock = threading.Lock()
        self._gps = False
        self._ogn_connected = False
        self._gdl90in1_connected = False
        self._gdl90in1_recieved = 0
        self._gdl90in2_connected = False
        self._gdl90in2_recieved = 0
        self._ogn_recieved = 0
        self._opensky_connected = False
        self._opensky_recieved = 0
        self._gdl90_connected = False
        self._gdl90_sent = 0
        self._opensky_api_credits_plan = 0
        self._opensky_api_credits_remaining: int | str = 0
        self._area_lat = area_lat
        self._area_lon = area_lon
        self._area_radius = area_radius

    def set_gps(self, active: bool) -> None:
        """Set GPS state"""
        with self._lock:
            self._gps = active

    def set_gdl90_connected(self, active: bool) -> None:
        """Set GDL90 state"""
        with self._lock:
            self._gdl90_connected = active

    def set_ogn_connected(self, connected: bool) -> None:
        """Set OGN state"""
        with self._lock:
            self._ogn_connected = connected

    def set_opensky_connected(self, connected: bool) -> None:
        """Set Opensky state"""
        with self._lock:
            self._opensky_connected = connected

    def set_gdl90in1_connected(self, connected: bool) -> None:
        """Set SoftRF state"""
        with self._lock:
            self._gdl90in1_connected = connected
    
    def set_gdl90in2_connected(self, connected: bool) -> None:
        """Set ADB-B state"""
        with self._lock:
            self._gdl90in2_connected = connected

    def update_area(self, lat: float, lon: float) -> None:
        """Update area center coordinates"""
        with self._lock:
            self._area_lat = lat
            self._area_lon = lon

    def get_area(self) -> tuple[float, float, float]:
        """Returns aread lat lon and raduis"""
        with self._lock:
            return self._area_lat, self._area_lon, self._area_radius

    def inc_gdl90in1_recieved(self) -> None:
        """Increments gdl90in1 recieved packets"""
        with self._lock:
            self._gdl90in1_recieved += 1
    
    def inc_gdl90in2_recieved(self) -> None:
        """Increments gdl90in2 recieved packets"""
        with self._lock:
            self._gdl90in2_recieved += 1

    def inc_ogn_recieved(self) -> None:
        """Increments OGN recieved packets"""
        with self._lock:
            self._ogn_recieved += 1

    def inc_opensky_recieved(self) -> None:
        """Increments opensky recieved packets"""
        with self._lock:
            self._opensky_recieved += 1

    def inc_gdl90_sent(self, count: int = 1) -> None:
        """Increments GDL90 sent packets"""
        with self._lock:
            self._gdl90_sent += count

    def update_opensky_credits_plan(self, plan: int) -> None:
        """Update opensky credits plan"""
        with self._lock:
            self._opensky_api_credits_plan = plan

    def update_opensky_credits_remaining(self, remaining: int | str) -> None:
        """UPdate opensky credits remaining"""
        with self._lock:
            self._opensky_api_credits_remaining = remaining

    def snapshot(self) -> MonitorSnapshot:
        """Get snapshot of values"""
        with self._lock:
            return MonitorSnapshot(
                gps=self._gps,
                ogn_connected=self._ogn_connected,
                gdl90in1_connected=self._gdl90in1_connected,
                gdl90in1_recieved=self._gdl90in1_recieved,
                gdl90in2_connected=self._gdl90in2_connected,
                gdl90in2_recieved=self._gdl90in2_recieved,
                ogn_recieved=self._ogn_recieved,
                opensky_connected=self._opensky_connected,
                opensky_recieved=self._opensky_recieved,
                gdl90_connected=self._gdl90_connected,
                gdl90_sent=self._gdl90_sent,
                opensky_api_credits_plan=self._opensky_api_credits_plan,
                opensky_api_credits_remaining=self._opensky_api_credits_remaining,
                area_lat=self._area_lat,
                area_lon=self._area_lon,
                area_radius=self._area_radius,
            )
