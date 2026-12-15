""" Modules import """

import threading
import platform
import sys
import argparse
import logging
import logging.config
import datetime
import time
import signal
import configparser
import binascii
import socket
import subprocess
import json
import inspect
import os
from dataclasses import dataclass
import requests

from ogn.client import AprsClient  # pylint: disable=import-error # type: ignore
from ogn.parser import parse, AprsParseError  # pylint: disable=import-error # type: ignore

from gdl90py.enums import (
    Accuracy,
    AddressType,
    EmergencyPriorityCode,
    EmitterCategory,
    Integrity,
    TrackType,
)

# from gdl90py.exceptions import DataTooLong, InvalidCallsign
from gdl90py.messages.heartbeat import HeartbeatMessage
from gdl90py.messages.traffic_report import TrafficReportMessage

VERSION = "@@VERSION@@"
SCRIPTNAME = sys.argv[0]

@dataclass
class MonitorSnapshot:
    """Monitor snapsho variables"""
    gps: bool
    ogn_connected: bool
    softrf_connected: bool
    softrf_recieved: int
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

class RuntimeMonitor:
    """Thread-safe container for runtime status, area position, and counters."""

    def __init__(self, area_lat: float, area_lon: float, area_radius: float) -> None:
        self._lock = threading.Lock()
        self._gps = False
        self._ogn_connected = False
        self._softrf_connected = False
        self._softrf_recieved = 0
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

    def set_softrf_connected(self, connected: bool) -> None:
        """Set SoftRF state"""
        with self._lock:
            self._softrf_connected = connected

    def update_area(self, lat: float, lon: float) -> None:
        """Update area center coordinates"""
        with self._lock:
            self._area_lat = lat
            self._area_lon = lon

    def get_area(self) -> tuple[float, float, float]:
        """Returns aread lat lon and raduis"""
        with self._lock:
            return self._area_lat, self._area_lon, self._area_radius

    def inc_softrf_recieved(self) -> None:
        """Increments softrf recieved packets"""
        with self._lock:
            self._softrf_recieved += 1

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
                softrf_connected=self._softrf_connected,
                softrf_recieved=self._softrf_recieved,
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

class TokenManager:
    """ TokenMAnager dedicated to opensky """

    def __init__(self, client_id, client_secret):
        self.token = None
        self.expires_at = None
        self.client_id = client_id
        self.client_secret = client_secret

    def get_token(self):
        """Return a valid access token, refreshing automatically if needed."""
        if self.token and self.expires_at and datetime.datetime.now() < self.expires_at:
            return self.token
        return self._refresh()

    def _refresh(self):
        """Fetch a new access token from the OpenSky authentication server."""
        r = requests.post(
            "https://auth.opensky-network.org/"
            + "auth/realms/opensky-network/protocol/openid-connect/token",
            data={
                "grant_type": "client_credentials",
                "client_id": self.client_id,
                "client_secret": self.client_secret,
            },
            timeout=2,
        )
        r.raise_for_status()

        data = r.json()
        self.token = data["access_token"]
        expires_in = data.get("expires_in", 1800)
        self.expires_at = datetime.datetime.now() + datetime.timedelta(seconds=expires_in - 30)
        return self.token

    def headers(self):
        """Return request headers with a valid Bearer token."""
        return {"Authorization": f"Bearer {self.get_token()}"}


logger = logging.getLogger(__name__)
FORMAT = "[%(filename)s:%(lineno)s - %(funcName)20s() ] %(message)s"
logging.basicConfig(format=FORMAT)
logging.getLogger("ogn").setLevel(logging.CRITICAL)
logging.getLogger("ogn.client").setLevel(logging.CRITICAL)
logging.getLogger("urllib3").setLevel(logging.WARNING)

# Manage command line
parser = argparse.ArgumentParser(
    description='Publish traffic from networks (OGN and Opensky) to UDP socket on lical device',
    epilog='''Configuration is made in parameters.conf and logging is done in logging.conf.
        Developped with python 3.14.10 and Termux. See envrionment installation instruction in README.md.
    ''',
)

parser.add_argument(
    '-v',
    '--version',
    action='version',
    version=str(VERSION),
)

parser.add_argument(
    '--no-softrf',
    action="store_true",
    help='''Deacivate SoftRF input flow''',
)

parser.add_argument(
    '--no-ogn',
    action="store_true",
    help='''Deacivate Open Glider Network input flow''',
)

parser.add_argument(
    '--no-opensky',
    action="store_true",
    help='''Deacivate OpenSky input flow''',
)

parser.add_argument(
    '-e',
    '--exclude',
    type=str,
    help='''Exclude transponder code (6 hexadecimal characters) to avoid proximity alert with
        onboard transponder. Enter your transponder, visit https://hexdb.io/ to get your code.
    ''',
)

parser.add_argument(
    '-l',
    '--loglevel',
    choices=['DEBUG', 'INFO', 'WARN', 'ERROR'],
    help='''set logger level, default value is configured in parameters.conf.
        DEBUG shows all incomming and outgoing messages, while INFO shows outgoing.
        Upper levels does not display messages.
    ''',
)

args = parser.parse_args()

_exclude = None
if args.exclude is not None:
    _exclude = args.exclude

if args.loglevel is not None:
    logger.setLevel(args.loglevel)

config = configparser.ConfigParser()
prefix = "" if (os.getenv("PREFIX") is None) else os.getenv("PREFIX")
if not os.path.exists(prefix + "/etc/net2gdl90.conf"):
    print("Cannot find configuration file at ", prefix + "/etc/net2gdl90.conf")
    print("Stop")
    exit(1)
config.read(prefix + "/etc/net2gdl90.conf")

stop_event = threading.Event()

monitor = RuntimeMonitor(
    area_lat=float(config['area']['lat']),
    area_lon=float(config['area']['lon']),
    area_radius=float(config['area']['radius'])
)

""" Global UDP socket """
UDPSock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)

""" Mapping between OGN aircraft_type and GDL90 emitter_category """
EMITTER_CATEGORY = {
    "0": 0,  "1": 9, "2": 1,  "3": 7,
    "4": 11, "5": 1, "6": 12, "7": 12,
    "8": 1,  "9": 5, "A": 0,  "B": 10,
    "C": 10, "D": 0, "E": 18, "F": 19,
}

""" Global statistics """
gdl90_last_sent = 0
time_last = time.monotonic()

_ogn_client_ref = None

def _stop_ogn_client(client) -> None:
    if client is None:
        return
    try:
        client.disconnect()
    except Exception:
        pass
    # Certains clients APRS/OGN gardent un socket ouvert : on tente de le fermer si présent
    for attr in ("sock", "_sock", "socket", "_socket", "client"):
        obj = getattr(client, attr, None)
        if obj is not None and hasattr(obj, "close"):
            try:
                obj.close()
            except Exception:
                pass


def _handle_stop_signal(_signum, _frame) -> None:
    """Signal handler to trigger graceful shutdown."""
    stop_event.set()
    _stop_ogn_client(_ogn_client_ref)


def main() -> None:
    """ Main function """
    global _ogn_client_ref

    signal.signal(signal.SIGINT, _handle_stop_signal)
    if hasattr(signal, "SIGTERM"):
        signal.signal(signal.SIGTERM, _handle_stop_signal)

    print(f"{SCRIPTNAME} v{VERSION}")
    print("-----------------")
    print(platform.system(), "running python", platform.python_version())

    if _exclude is not None:
        print("Exclude address: ", _exclude)

    print("\rStop by pressing Ctrl+C            ")
    print()
    print("GPS SoftRF OpGlN OpSky rem GDL90st rate")

    softrf_thread = None
    opensky_thread = None
    ogn_thread = None
    ogn_client = None

    statistics_thread = threading.Thread(
        target=statistics,
        kwargs={"interval": 1.0},
        name="statisticsThread",
        daemon=True,
    )
    statistics_thread.start()  # Start statistics

    update_position()  # Initialize current position at startup

    gdl90_keepalive_thread = threading.Thread(
        target=gdl90_keepalive,
        kwargs={"interval": float(config['gdl90']['keepalive_interval'])},
        name="GDL90KeepaliveThread",
        daemon=True,
    )
    gdl90_keepalive_thread.start()  # Start heartbeat

    if not args.no_softrf:
        softrf_thread = threading.Thread(
            target=process_softrf_flow,
            name="softrfThread",
            daemon=True,
        )
        softrf_thread.start()  # Start softrf collector

    if not args.no_opensky:
        opensky_thread = threading.Thread(
            target=process_opensky_requests,
            kwargs={"interval": float(config['opensky']['request_interval'])},
            name="openskyThread",
            daemon=True,
        )
        opensky_thread.start()  # Start opensky collector

    if not args.no_ogn:
        def _build_ogn_client() -> AprsClient:
            snap = monitor.snapshot()
            aprs_filter="r/" + str(snap.area_lat) \
                + "/" + str(snap.area_lon) + "/" + str(snap.area_radius)
            client = AprsClient(
                aprs_user=config['ogn']['aprs_user'],
                aprs_filter=aprs_filter,
            )
            logger.debug("Starting OGN client %s", aprs_filter)
            client.connect()
            return client

        def _run_ogn() -> None:
            global _ogn_client_ref
            client = None

            while not stop_event.is_set():
                try:
                    if client is None:
                        client = _build_ogn_client()
                        _ogn_client_ref = client
                        monitor.set_ogn_connected(True)

                    client.run(
                        callback=process_ogn_beacon,
                        autoreconnect=False,
                    )
                except Exception as exc:
                    if stop_event.is_set():
                        break
                    logger.debug("OGN client loop interrupted: %s", exc)
                finally:
                    monitor.set_ogn_connected(False)
                    _stop_ogn_client(client)
                    client = None
                    _ogn_client_ref = None

                if stop_event.is_set():
                    break

                logger.info("OGN connection closed, reconnecting in 3s...")
                stop_event.wait(timeout=3.0)

        logger.info("Starting thread Open Glider Network client")
        ogn_thread = threading.Thread(
            target=_run_ogn,
            name="ognThread",
            daemon=True,
        )
        ogn_thread.start()

    try:
        while not stop_event.is_set():
            stop_event.wait(timeout=0.5)
    except KeyboardInterrupt:
        stop_event.set()
    finally:
        stop_event.set()
        _stop_ogn_client(ogn_client)

        for thread in (
            ogn_thread,
            opensky_thread,
            softrf_thread,
            statistics_thread,
            gdl90_keepalive_thread
            ):
            if thread is not None and thread.is_alive():
                thread.join(timeout=2.0)

        try:
            UDPSock.close()
        except OSError:
            pass

        print()
        print("Stop by keyboard Ctrl+C")


def statistics(interval: float = 1.0) -> None:
    """ Display statistics and control board on one line

        Parameters
        ----------

        interval
            Refresh intervan, in seconds
        
        Returns
        -------

        None
    """
    global gdl90_last_sent
    global time_last

    # Colors codes
    err = "\033[0;37;41m"
    ok = "\033[0;37;42m"
    inact = "\033[30m"
    normal = "\033[0m"

    while not stop_event.is_set():
        snap = monitor.snapshot()
        gps_state = f"{ok} OK{normal}" if snap.gps else f"{err}ERR{normal}"

        if args.no_ogn:
            ogn_state = f"{inact}-OFF-{normal}"
        elif snap.ogn_connected:
            ogn_state = f"{ok}{snap.ogn_recieved:5}{normal}"
        else:
            ogn_state = f"{err}{snap.ogn_recieved:5}{normal}"

        if args.no_softrf:
            softrf_state = f"{inact}-OFF--{normal}"
        elif snap.softrf_connected:
            softrf_state = f"{ok}{snap.softrf_recieved:6}{normal}"
        else:
            softrf_state = f"{err}{snap.softrf_recieved:6}{normal}"

        if args.no_opensky:
            opensky_state = f"{inact}-------OFF{normal}"
        elif snap.opensky_connected:
            opensky_state = f"{ok}{snap.opensky_recieved:4} {snap.opensky_api_credits_remaining:4}\
                {normal}"
        else:
            opensky_state = f"{err}{snap.opensky_recieved:4} {snap.opensky_api_credits_remaining:4}\
                {normal}"

        # Compute GDL90 rate
        now_mono = time.monotonic()
        elapsed = now_mono - time_last
        rate = round((snap.gdl90_sent - gdl90_last_sent) / elapsed, 1) if elapsed > 0 else 0.0
        time_last = now_mono
        gdl90_last_sent = snap.gdl90_sent
        if snap.gdl90_connected:
            gdl90_state = f"{ok}{snap.gdl90_sent:5} {rate:4}/s{normal}"
        else:
            gdl90_state = f"{err}{snap.gdl90_sent:5} {rate:4}/s{normal}"

        print(
            f"\r{gps_state} {softrf_state} {ogn_state} {opensky_state} {gdl90_state} ",
            end="",
            flush=True,
        )

        if stop_event.wait(timeout=interval):
            break


def update_position() -> None:
    """ Requests position from Termux API, only for Android system

        Parameters
        ----------

        None
        
        Returns
        -------

        None
    """
    if platform.system() != "Android":
        return

    try:
        resultat = subprocess.run(
            ["termux-location", "-p", "gps", "-r", "last"],
            capture_output=True,
            text=True,
            check=True,
            timeout=20,
        )
        position = json.loads(resultat.stdout)
        lat = position.get('latitude')
        lon = position.get('longitude')
        if position.get('API_ERROR') is not None:
            logger.error(position.get('API_ERROR'))
        if lat is not None and lon is not None:
            monitor.update_area(float(lat),float(lon))
            monitor.set_gps(True)

    except subprocess.CalledProcessError as e:
        logger.error(
            "Unable to get GPS position, check if TermuxAPI is installed %s",
            format(e.output),
        )


def gdl90_keepalive(interval: float = 10.0) -> None:
    """ Send keepalive GDL90

        Parameters
        ----------

        interval : float
            Interval for heartbeat
        
        Returns
        -------

        None
    """
    while not stop_event.is_set():
        try:
            UDPSock.sendto(
                binascii.unhexlify(get_heartbeat_message()),
                (config['gdl90']['host'], int(config['gdl90']['port'])),
            )
            monitor.inc_gdl90_sent()
            monitor.set_gdl90_connected(True)

        except Exception as exc:
            logger.error("GDL90 keepalive rror : %s", exc)
            monitor.set_gdl90_connected(False)

        if stop_event.wait(timeout=interval):
            break


def process_ogn_beacon(raw_message):
    """ Process APRS fow from Open glider network

        Parameters
        ----------

        raw_message : 
            Message to parse
        
        Returns
        -------

        None
    """
    try:
        beacon = parse(raw_message)
    except AprsParseError:
        return

    try:
        if beacon["aprs_type"] == "position":
            try:
                logger.debug('OGN position Received %s', beacon)

                callsign = beacon["name"].replace(" ", "")
                if beacon.get("user_comment") is not None:
                    if beacon["user_comment"].startswith("A3:") \
                        or beacon["user_comment"].startswith("A1:"):
                        callsign = (
                            beacon["user_comment"][3:]
                            .split(" ", 1)[0]
                            .replace(" ", "")
                        )  # extract callsign else take name

                vspeed = 0 if (beacon.get("climb_rate") is None) \
                    else int(beacon["climb_rate"])

                hspeed = 0 if (beacon.get("ground_speed") is None) \
                    else int(int(beacon["ground_speed"]) / 2.3)  # convert m/s to knots

                address_type = 0 if (beacon.get("address_typed") is None) \
                    else int(beacon["address_type"])

                altitude = 0 if (beacon.get("altitude") is None) \
                    else int(beacon["altitude"]) * 3.28  # Convert meters to feet

                track = 0 if (beacon.get("track") is None) \
                    else int(beacon["track"])

                aircraft_type = 0 if (beacon.get("aircraft_type") is None) \
                    else beacon["aircraft_type"]

                address = "000000" if (beacon.get("address") is None) \
                    else beacon["address"]

                monitor.inc_ogn_recieved()

                udp_send(
                    callsign,
                    address_type,
                    address,
                    beacon["latitude"],
                    beacon["longitude"],
                    altitude,
                    hspeed,
                    vspeed,
                    track,
                    EMITTER_CATEGORY[str(aircraft_type)],
                )

            except KeyError as e:
                logger.warning('Missing Key %s for  %s, ignoring', format(e), beacon["name"])

    except AprsParseError as e:
        logger.error('AprsParseError, %s', format(e.message))


def process_opensky_requests(interval: float = 10.0) -> None:
    """ Requests OpenSky API

        Parameters
        ----------

        interval : float
            Interval for requesting API
        
        Returns
        -------

        None
    """
    logger.info(
        "Starting thread OpenSky, listen API with client_id %s",
        config['opensky']['client_id'],
    )
    while not stop_event.is_set():
        response = None
        snap = monitor.snapshot()
        try:
            url = (
                "https://opensky-network.org/api/states/all?lamin="
                + str(snap.area_lat - snap.area_radius / 60)
                + "&lomin="
                + str(snap.area_lon - snap.area_radius / 60)
                + "&lamax="
                + str(snap.area_lat + snap.area_radius / 60)
                + "&lomax="
                + str(snap.area_lon + snap.area_radius / 60)
            )

            if config['opensky']['client_id'] == "":  # Anonymous connection
                response = requests.get(url, timeout=2)
                monitor.update_opensky_credits_plan(400)
            else:  # Authentified user
                tokens = TokenManager(
                    config['opensky']['client_id'],
                    config['opensky']['client_secret'],
                )
                response = requests.get(url, headers=tokens.headers(), timeout=2)
                monitor.update_opensky_credits_plan(4000)

            if response.headers.get("X-Rate-Limit-Remaining") is not None:
                monitor.update_opensky_credits_remaining(response.headers["X-Rate-Limit-Remaining"])

            for state in response.json()['states']:
                if state[1] != '':
                    icao = state[0].upper()
                    callsign = state[1].replace(" ", "")
                    longitude = state[5]
                    latitude = state[6]
                    baro_altitude = 0 if (state[7] is None) \
                        else state[7] * 3.28  # convert meters to feet
                    velocity = 0 if (state[9] is None) \
                        else int(int(state[9]) / 0.7)  # convert velocity
                    true_track = 0 if (state[10] is None) \
                        else state[10]
                    vertical_rate = 0 if (state[11] is None) \
                        else state[11]
                    category = state[16]

                    monitor.inc_opensky_recieved()

                    udp_send(
                        callsign,
                        1,
                        icao,
                        latitude,
                        longitude,
                        baro_altitude,
                        velocity,
                        vertical_rate,
                        true_track,
                        EMITTER_CATEGORY[str(category)],
                    )
                    monitor.set_opensky_connected(True)

        except requests.RequestException as exc:
            if response is not None and response.headers.get(
                "X-Rate-Limit-Retry-After-Seconds") is not None:
                logger.error(
                    "OpenSky API credits are empty, retry after %f minutes",
                    int(response.headers["X-Rate-Limit-Retry-After-Seconds"]) / 60,
                )
            logger.error("OpenSky API call error : %s", exc)
            monitor.set_opensky_connected(False)

        if stop_event.wait(timeout=interval):
            break


def process_softrf_flow() -> None:
    """ Get SoftRF flow

        Parameters
        ----------

        None
        
        Returns
        -------

        None
    """
    logger.info(
        "Starting thread SoftRF, listen GDL90 on %s/%s",
        config['gdl90']['host'],
        config['softrf']['listen_port'],
    )
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as SoftRfSock:
        SoftRfSock.settimeout(1.0)
        SoftRfSock.bind(
            (config['gdl90']['host'], int(config['softrf']['listen_port']))
        )
        while not stop_event.is_set():
            try:
                data, _source = SoftRfSock.recvfrom(65535)
            except TimeoutError:
                monitor.set_softrf_connected(False)
                continue
            except OSError:
                monitor.set_softrf_connected(False)
                if stop_event.is_set():
                    break
                raise

            logger.debug("SoftRF recieved %i", len(data))
            monitor.inc_softrf_recieved()
            monitor.set_softrf_connected(True)
            if not stop_event.is_set():
                try:
                    UDPSock.sendto(
                        data,
                        (config['gdl90']['host'], int(config['gdl90']['port'])),
                    )
                    monitor.set_gdl90_connected(True)
                except OSError:
                    monitor.set_gdl90_connected(False)
                    if stop_event.is_set():
                        break
                    raise


def get_now():
    """ Format GDL90 now 
    
        Parameters
        ----------

        None

        Returns
        -------

        { hour, min, sec }
            now
    """
    return {
        "hour": int(datetime.datetime.now(datetime.UTC).strftime('%H')),
        "min": int(datetime.datetime.now(datetime.UTC).strftime('%M')),
        "sec": int(datetime.datetime.now(datetime.UTC).strftime('%S')),
    }


def get_heartbeat_message():
    """ Format GDL90 heartbeat message

        Parameters
        ----------

        None

        Returns
        -------

        binascii
            formatted message ready to be sent
    """
    now = get_now()
    hb = HeartbeatMessage(
        gps_position_valid=True,
        maintenance_required=False,
        ident_talkback=True,
        self_assigned_address_talkback=False,
        gps_battery_low=True,
        RATCS_talkback=False,
        UAT_initialized=True,
        CSA_requested=False,
        CSA_unavailable=True,
        UTC_timing_valid=False,
        timestamp=datetime.time(
            hour=now["hour"],
            minute=now["min"],
            second=now["sec"],
            tzinfo=datetime.timezone.utc,
        ),
        uplink_messages_count=234,
        basic_long_messages_count=678,
    )
    return binascii.hexlify(hb.serialize(outgoing_lsb=False)).decode("utf-8")


def get_traffic_report_message(
        callsign,
        address_type,
        address,
        lat,
        lon,
        alt,
        hspeed,
        vspeed,
        track,
        l_emitter_category
):
    """ format GDL90 traffic report

        Parameters
        ----------

        callsign : str
            Trafic callsign, 8 ASCII code

        address_type : int
            GDL90 address type
        
        address : int(16)
            Hexa address of emitter

        lat : float
            Latitude format XX.ddd

        lon : float
            Longitude format XX.ddd
        
        alt : float
            Altitude in feet, 1013.25 hpa
        
        hspeed : float
            Horizontal speed, in knots
        
        vpseed : float
            Vertical speed, in ft/min, can be positive or negative

        track : float
            True track in degrees
        
        l_emlitter_category : int
            GDL90 Emitter category

        Returns
        -------

        binascii
            formatted message ready to be sent    
    """

    tr = None
    try:
        tr = TrafficReportMessage(
            traffic_alert=True,
            address_type=AddressType(address_type),
            address=int(address, 16),
            latitude=lat,
            longitude=lon,
            pressure_altitude=alt,
            track_type=TrackType.true_track_angle,
            report_extrapolated=False,
            airborne=True,
            integrity=Integrity.less_than_25_m_hpl_and_37_5_m_vpl,
            accuracy=Accuracy.less_than_30_m_hfom_and_45_m_vfom,
            horizontal_velocity=hspeed,
            vertical_velocity=vspeed,
            track=track,
            emitter_category=EmitterCategory(l_emitter_category),
            callsign=callsign,
            emergency_priority_code=EmergencyPriorityCode.no_emergency,
        )
    except ValueError:
        logger.error("Wrong value %s", tr)
    else:
        logger.debug("GDL90 Convertion %s", tr)

    return binascii.hexlify(tr.serialize(outgoing_lsb=False)).decode("utf-8")


def udp_send(
        callsign,
        address_type,
        address,
        lat,
        lon,
        alt,
        hspeed,
        vspeed,
        track,
        l_emitter_category
):
    """ sends GDL90 traffic report to UDP, exclude address if configured
    
            Parameters
            ----------
    
            callsign : str
                Trafic callsign, 8 ASCII code
    
            address_type : int
                GDL90 address type
            
            address : int(16)
                Hexa address of emitter
    
            lat : float
                Latitude format XX.ddd
    
            lon : float
                Longitude format XX.ddd
            
            alt : float
                Altitude in feet, 1013.25 hpa
            
            hspeed : float
                Horizontal speed, in knots
            
            vpseed : float
                Vertical speed, in ft/min, can be positive or negative
    
            track : float
                True track in degrees
            
            l_emlitter_category : int
                GDL90 Emitter category
    
            Returns
            -------
    
            binascii
                formatted message ready to be sent    
        """
    # Does not send position if adsdress is exluded (your plane)
    if _exclude is not None and address == _exclude:
        return

    try:
        UDPSock.sendto(
            binascii.unhexlify(
                get_traffic_report_message(
                    callsign,
                    address_type,
                    address,
                    lat,
                    lon,
                    alt,
                    hspeed,
                    vspeed,
                    track,
                    l_emitter_category
                )
            ),
            (config['gdl90']['host'], int(config['gdl90']['port'])),
        )
        monitor.inc_gdl90_sent()
        monitor.set_gdl90_connected(True)

        logger.info(
            "UDP packet sent from %s %s %i %s %f %f %f %f %f %f %i",
            inspect.stack()[1].function,
            callsign,
            address_type,
            address,
            lat,
            lon,
            alt,
            hspeed,
            vspeed,
            track,
            l_emitter_category
        )
    except OSError as exc:
        monitor.set_gdl90_connected(False)
        logger.error("Unable to send UDP message %s", exc)

if __name__ == "__main__":
    main()
