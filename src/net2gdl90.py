"""Modules import"""

import threading
import platform
import sys
import argparse
import logging
import logging.config
from logging.handlers import MemoryHandler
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
import curses

from ogn.client import AprsClient  # pylint: disable=import-error # type: ignore
from ogn.parser import (
    parse,
    AprsParseError,
)  # pylint: disable=import-error # type: ignore

from conman import con_ogn
from conman import con_opensky
from monitor import runtime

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


class ListTargetHandler(logging.Handler):
    """Register log line during flush()."""

    def __init__(self) -> None:
        super().__init__()
        self.lines: list[str] = []

    def emit(self, record: logging.LogRecord) -> None:
        self.lines.append(self.format(record))


logger = logging.getLogger(__name__)

formatter = logging.Formatter(
    "%(asctime)s [%(levelname)s][%(filename)s:%(lineno)s-%(funcName)s()] %(message)s ",
    datefmt="%H:%M:%S",
)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s][%(filename)s:%(lineno)s-%(funcName)s()] %(message)s ",
    datefmt="%H:%M:%S",
)

# Write logs to memoryhandler
target = ListTargetHandler()
target.setFormatter(formatter)
memory_handler = MemoryHandler(capacity=100, target=target)
logger.addHandler(memory_handler)

logging.getLogger("ogn").setLevel(logging.CRITICAL)
logging.getLogger("ogn.client").setLevel(logging.CRITICAL)
logging.getLogger("urllib3").setLevel(logging.WARNING)

logger.info(f"Starting {SCRIPTNAME} {VERSION}")

# Manage command line
parser = argparse.ArgumentParser(
    description="""Publish traffic from networks (OGN and Opensky) or GDL90 inputs to UDP socket 
        on local device""",
    epilog="""Configuration is made in $PREFIX/etc/net2gdl90.conf. Developped with python 3.14.10 
        and Termux. See envrionment installation instruction in README.md.
    """,
)

parser.add_argument(
    "-v",
    "--version",
    action="version",
    version=str(VERSION),
)

parser.add_argument(
    "--no-gdl90in1",
    action="store_true",
    help="""Deacivate GDL90 input flow 1""",
)

parser.add_argument(
    "--no-gdl90in2",
    action="store_true",
    help="""Deacivate GDL90 input flow 2""",
)

parser.add_argument(
    "--no-ogn",
    action="store_true",
    help="""Deacivate Open Glider Network input flow""",
)

parser.add_argument(
    "--no-opensky",
    action="store_true",
    help="""Deacivate OpenSky input flow""",
)

parser.add_argument(
    "-e",
    "--exclude",
    type=str,
    help="""Exclude transponder code (6 hexadecimal characters) to avoid proximity alert with
        onboard transponder. Enter your transponder, visit https://hexdb.io/ to get your code.
    """,
)

parser.add_argument(
    "-l",
    "--loglevel",
    choices=["DEBUG", "INFO", "WARN", "ERROR"],
    help="""set logger level, default value is INFO.
        DEBUG shows all incomming and outgoing messages.
    """,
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
    logger.critical("Cannot find configuration file at %s/etc/net2gdl90.conf", prefix)
    logger.critical("Stop")
    sys.exit(1)
config.read(prefix + "/etc/net2gdl90.conf")

stop_event = threading.Event()

monitor = runtime.RuntimeMonitor(
    area_lat=float(config["conf"]["lat"]),
    area_lon=float(config["conf"]["lon"]),
    area_radius=float(config["conf"]["radius"]),
)

""" Global UDP socket """
UDPSock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)


@dataclass
class Position:  # pylint: disable=too-many-instance-attributes # type: ignore
    """Aircraft posiiton"""

    callsign: str
    address_type: str
    address: str
    lat: float
    lon: float
    alt: float
    hspeed: float
    vspeed: float
    track: int
    l_emitter_category: dict


# Mapping between OGN aircraft_type and GDL90 emitter_category
EMITTER_CATEGORY = {
    "0": 0,
    "1": 9,
    "2": 1,
    "3": 7,
    "4": 11,
    "5": 1,
    "6": 12,
    "7": 12,
    "8": 1,
    "9": 5,
    "A": 0,
    "B": 10,
    "C": 10,
    "D": 0,
    "E": 18,
    "F": 19,
}

""" Global statistics """
gdl90_last_sent = 0  # pylint: disable=invalid-name # type: ignore
time_last = time.monotonic()

_ogn_client_ref = None  # pylint: disable=invalid-name # type: ignore


def handle_stop_signal(_signum, _frame) -> None:
    """Signal handler to trigger graceful shutdown."""
    stop_event.set()
    con_ogn.stop_ogn_client(_ogn_client_ref)
    logger.info("Ctrl C stop")


def main(stdscr) -> None:  # pylint: disable=too-many-statements # type: ignore
    """Main function"""
    signal.signal(signal.SIGINT, handle_stop_signal)
    if hasattr(signal, "SIGTERM"):
        signal.signal(signal.SIGTERM, handle_stop_signal)

    # stop logging to console
    logger.propagate = False
    curses.curs_set(0)
    stdscr.nodelay(True)
    stdscr.timeout(150)

    logger.info("Platform: %s", platform.system())
    logger.info("Python version: %s", platform.python_version())

    softrf_thread = None
    adsb_thread = None
    opensky_thread = None
    ogn_thread = None
    ogn_client = None

    statistics_thread = threading.Thread(
        target=statistics,
        kwargs={"interval": 1.0, "stdscr": stdscr},
        name="statisticsThread",
        daemon=True,
    )
    statistics_thread.start()  # Start statistics

    update_position()  # Initialize current position at startup

    logger.info("Startind GDL90 send to UDP/%s", config["gdl90"]["out_port"])
    gdl90_keepalive_thread = threading.Thread(
        target=gdl90_keepalive,
        kwargs={"interval": float(config["gdl90"]["out_keepalive_interval"])},
        name="GDL90KeepaliveThread",
        daemon=True,
    )
    gdl90_keepalive_thread.start()  # Start heartbeat

    if not args.no_gdl90in1:
        gdl90in1_thread = threading.Thread(
            target=process_gdl90in1_flow,
            name="gdl90in1Thread",
            daemon=True,
        )
        gdl90in1_thread.start()  # Start gdl90in1 collector

    if not args.no_gdl90in2:
        gdl90in2_thread = threading.Thread(
            target=process_gdl90in2_flow,
            name="gdl90in2Thread",
            daemon=True,
        )
        gdl90in2_thread.start()  # Start ADS-B collector

    if not args.no_opensky:
        opensky_thread = threading.Thread(
            target=process_opensky_requests,
            kwargs={"interval": float(config["opensky"]["request_interval"])},
            name="openskyThread",
            daemon=True,
        )
        opensky_thread.start()  # Start opensky collector

    if not args.no_ogn:

        def _build_ogn_client() -> AprsClient:
            snap = monitor.snapshot()
            aprs_filter = (
                "r/"
                + str(snap.area_lat)
                + "/"
                + str(snap.area_lon)
                + "/"
                + str(snap.area_radius)
            )
            client = AprsClient(
                aprs_user=config["ogn"]["aprs_user"],
                aprs_filter=aprs_filter,
            )
            logger.debug("Starting OGN client %s", aprs_filter)
            client.connect()
            return client

        def _run_ogn() -> None:
            global _ogn_client_ref  # pylint: disable=global-statement # type: ignore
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
                except (socket.error, ConnectionError) as exc:
                    if stop_event.is_set():
                        break
                    logger.debug("OGN client loop interrupted: %s", exc)
                finally:
                    monitor.set_ogn_connected(False)
                    con_ogn.stop_ogn_client(client)
                    client = None
                    _ogn_client_ref = None

                if stop_event.is_set():
                    break

                logger.warning("OGN connection closed, reconnecting in 3s...")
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
        con_ogn.stop_ogn_client(ogn_client)

        for thread in (
            ogn_thread,
            opensky_thread,
            softrf_thread,
            adsb_thread,
            statistics_thread,
            gdl90_keepalive_thread,
        ):
            if thread is not None and thread.is_alive():
                thread.join(timeout=2.0)

        try:
            UDPSock.close()
        except OSError:
            pass


def statistics(
    interval: float = 1.0, stdscr: stdscr = None
) -> None:  # pylint: disable=too-many-branches # type: ignore
    """Display statistics and control board on one line

    Parameters
    ----------

    interval: float
        Refresh interval, in seconds

    stdsrc: stdsrc
        CURSES screen

    Returns
    -------

    None
    """
    global gdl90_last_sent  # pylint: disable=global-statement # type: ignore
    global time_last  # pylint: disable=global-statement # type: ignore

    while not stop_event.is_set():

        # Handle CURSES screen
        h, w = stdscr.getmaxyx()
        stdscr.erase()
        curses.init_pair(1, curses.COLOR_WHITE, curses.COLOR_RED)
        curses.init_pair(2, curses.COLOR_BLACK, curses.COLOR_GREEN)

        stdscr.addstr(0, 0, f"{SCRIPTNAME} v{VERSION}")
        stdscr.addstr(1, 31, "Stop with Ctrl+C")

        if _exclude is not None:
            stdscr.addstr(1, 0, f"Exclude XPDR address: {_exclude}")

        stdscr.addstr(
            3,
            0,
            "GPS {:^6} {:^6} OpGlN OpSky rem GDL90out rate".format(
                config["gdl90"]["in1_alias"].strip(),
                config["gdl90"]["in2_alias"].strip(),
            ),
        )

        snap = monitor.snapshot()
        if snap.gps:
            stdscr.addstr(4, 0, " OK", curses.color_pair(2))
        else:
            stdscr.addstr(4, 0, "---", curses.color_pair(1))

        if args.no_gdl90in1:
            stdscr.addstr(4, 4, "-OFF--")
        elif snap.gdl90in1_connected:
            stdscr.addstr(4, 4, f"{snap.gdl90in1_recieved:6}", curses.color_pair(2))
        else:
            stdscr.addstr(4, 4, f"{snap.gdl90in1_recieved:6}", curses.color_pair(1))

        if args.no_gdl90in2:
            stdscr.addstr(4, 11, "-OFF--")
        elif snap.gdl90in2_connected:
            stdscr.addstr(4, 11, f"{snap.gdl90in2_recieved:6}", curses.color_pair(2))
        else:
            stdscr.addstr(4, 11, f"{snap.gdl90in2_recieved:6}", curses.color_pair(1))

        if args.no_ogn:
            stdscr.addstr(4, 18, "-OFF-")
        elif snap.ogn_connected:
            stdscr.addstr(4, 18, f"{snap.ogn_recieved:5}", curses.color_pair(2))
        else:
            stdscr.addstr(4, 18, f"{snap.ogn_recieved:5}", curses.color_pair(1))

        if args.no_opensky:
            stdscr.addstr(4, 24, "-----OFF-")
        elif snap.opensky_connected:
            stdscr.addstr(
                4,
                24,
                f"{snap.opensky_recieved:4}" f" {snap.opensky_api_credits_remaining:4}",
                curses.color_pair(2),
            )
        else:
            stdscr.addstr(
                4,
                24,
                f"{snap.opensky_recieved:4}" f" {snap.opensky_api_credits_remaining:4}",
                curses.color_pair(1),
            )

        # Compute GDL90 rate
        now_mono = time.monotonic()
        elapsed = now_mono - time_last
        rate = (
            round((snap.gdl90_sent - gdl90_last_sent) / elapsed, 1)
            if elapsed > 0
            else 0.0
        )
        time_last = now_mono
        gdl90_last_sent = snap.gdl90_sent
        if snap.gdl90_connected:
            stdscr.addstr(
                4, 34, f"{snap.gdl90_sent:5} {rate:5}/s", curses.color_pair(2)
            )
        else:
            stdscr.addstr(
                4, 34, f"{snap.gdl90_sent:5} {rate:5}/s", curses.color_pair(1)
            )

        stdscr.hline(5, 0, curses.ACS_HLINE, w - 1)

        # Handle logs lines at the bottom of the screen
        memory_handler.flush()
        logs_variable: list[str] = target.lines
        top = 6
        zone_h = h - top
        visible = logs_variable[-zone_h:]
        max_len = w - 1
        for idx, line in enumerate(visible):
            # Remplace les retours à la ligne / tabulations qui cassent l'alignement
            clean = line.replace("\r", " ").replace("\n", " ")
            try:
                stdscr.addnstr(top + idx, 0, clean, max_len)
            except curses.error:
                pass

        stdscr.refresh()

        if stop_event.wait(timeout=interval):
            break


def update_position() -> None:
    """Requests position from Termux API, only for Android system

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
        lat = position.get("latitude")
        lon = position.get("longitude")
        if position.get("API_ERROR") is not None:
            logger.error(position.get("API_ERROR"))
        if lat is not None and lon is not None:
            logging.debug("Set GSP position %f %f", lat, lon)
            monitor.update_area(float(lat), float(lon))
            monitor.set_gps(True)

    except subprocess.CalledProcessError as e:
        logger.warning(
            "Unable to get GPS position, check if TermuxAPI is installed %s",
            format(e.output),
        )


def gdl90_keepalive(interval: float = 10.0) -> None:
    """Send keepalive GDL90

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
                (config["gdl90"]["host"], int(config["gdl90"]["out_port"])),
            )
            monitor.inc_gdl90_sent()
            monitor.set_gdl90_connected(True)

        except (socket.error, ConnectionError) as exc:
            logger.error("GDL90 keepalive error : %s", exc)
            monitor.set_gdl90_connected(False)

        if stop_event.wait(timeout=interval):
            break


def process_ogn_beacon(raw_message):
    """Process APRS fow from Open glider network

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
                logger.debug("OGN position Received %s", beacon)

                callsign = beacon["name"].replace(" ", "")
                if beacon.get("user_comment") is not None:
                    if beacon["user_comment"].startswith("A3:") or beacon[
                        "user_comment"
                    ].startswith("A1:"):
                        callsign = (
                            beacon["user_comment"][3:].split(" ", 1)[0].replace(" ", "")
                        )  # extract callsign else take name

                vspeed = (
                    0
                    if (beacon.get("climb_rate") is None)
                    else int(beacon["climb_rate"])
                )

                hspeed = (
                    0
                    if (beacon.get("ground_speed") is None)
                    else int(int(beacon["ground_speed"]) / 2.3)
                )  # convert m/s to knots

                address_type = (
                    0
                    if (beacon.get("address_typed") is None)
                    else int(beacon["address_type"])
                )

                altitude = (
                    0
                    if (beacon.get("altitude") is None)
                    else int(beacon["altitude"]) * 3.28
                )  # Convert meters to feet

                track = 0 if (beacon.get("track") is None) else int(beacon["track"])

                aircraft_type = (
                    0
                    if (beacon.get("aircraft_type") is None)
                    else beacon["aircraft_type"]
                )

                address = (
                    "000000" if (beacon.get("address") is None) else beacon["address"]
                )

                monitor.inc_ogn_recieved()

                udp_send(
                    Position(
                        callsign=callsign,
                        address_type=address_type,
                        address=address,
                        lat=beacon["latitude"],
                        lon=beacon["longitude"],
                        alt=altitude,
                        hspeed=hspeed,
                        vspeed=vspeed,
                        track=track,
                        l_emitter_category=EMITTER_CATEGORY[str(aircraft_type)],
                    )
                )

            except KeyError as e:
                logger.warning(
                    "Missing Key %s for  %s, ignoring", format(e), beacon["name"]
                )

    except AprsParseError as e:
        logger.warning("AprsParseError, %s", format(e.message))


def process_opensky_requests(interval: float = 10.0) -> None:
    """Requests OpenSky API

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
        config["opensky"]["client_id"],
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

            if config["opensky"]["client_id"] == "":  # Anonymous connection
                response = requests.get(url, timeout=2)
                monitor.update_opensky_credits_plan(400)
                logger.debug("Using anonymous plan with 400 credits")
            else:  # Authentified user
                tokens = con_opensky.TokenManager(
                    config["opensky"]["client_id"],
                    config["opensky"]["client_secret"],
                )
                response = requests.get(url, headers=tokens.headers(), timeout=2)
                monitor.update_opensky_credits_plan(4000)
                logger.debug("Using connected plan with 400 credits")

            if response.headers.get("X-Rate-Limit-Remaining") is not None:
                monitor.update_opensky_credits_remaining(
                    response.headers["X-Rate-Limit-Remaining"]
                )
                logger.debug(
                    "Opensky credits remaining: %s",
                    response.headers["X-Rate-Limit-Remaining"],
                )

            for state in response.json()["states"]:
                if state[1] != "":
                    callsign = state[1].replace(" ", "")
                    baro_altitude = (
                        0 if (state[7] is None) else state[7] * 3.28
                    )  # convert meters to feet
                    velocity = (
                        0 if (state[9] is None) else int(int(state[9]) / 0.7)
                    )  # convert velocity
                    true_track = 0 if (state[10] is None) else state[10]
                    vertical_rate = 0 if (state[11] is None) else state[11]

                    monitor.inc_opensky_recieved()

                    udp_send(
                        Position(
                            callsign=callsign,
                            address_type=1,
                            address=state[0].upper(),
                            lat=state[6],
                            lon=state[5],
                            alt=baro_altitude,
                            hspeed=velocity,
                            vspeed=vertical_rate,
                            track=true_track,
                            l_emitter_category=EMITTER_CATEGORY[str(state[16])],
                        )
                    )
                    monitor.set_opensky_connected(True)

        except requests.RequestException as exc:
            if (
                response is not None
                and response.headers.get("X-Rate-Limit-Retry-After-Seconds") is not None
            ):
                logger.error(
                    "OpenSky API credits are empty, retry after %f minutes",
                    int(response.headers["X-Rate-Limit-Retry-After-Seconds"]) / 60,
                )
            logger.error("OpenSky API call error : %s", exc)
            monitor.set_opensky_connected(False)

        if stop_event.wait(timeout=interval):
            break


def process_gdl90in1_flow() -> None:
    """Get first flow over GDL90

    Parameters
    ----------

    None

    Returns
    -------

    None
    """
    logger.info(
        "Starting thread GDL90 INPUT 1 (alias %s), listen on %s/%s",
        config["gdl90"]["in1_alias"],
        config["gdl90"]["host"],
        config["gdl90"]["in1_port"],
    )
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as gdl90in1sock:
        gdl90in1sock.settimeout(1.0)
        gdl90in1sock.bind((config["gdl90"]["host"], int(config["gdl90"]["in1_port"])))
        while not stop_event.is_set():
            try:
                data, _source = gdl90in1sock.recvfrom(65535)
            except TimeoutError:
                monitor.set_gdl90in1_connected(False)
                continue
            except OSError:
                monitor.set_gdl90in1_connected(False)
                if stop_event.is_set():
                    break
                raise

            logger.debug("%s recieved %i", config["gdl90"]["in1_alias"], len(data))
            monitor.inc_gdl90in1_recieved()
            monitor.set_gdl90in1_connected(True)
            if not stop_event.is_set():
                try:
                    UDPSock.sendto(
                        data,
                        (config["gdl90"]["host"], int(config["gdl90"]["out_port"])),
                    )
                    monitor.set_gdl90_connected(True)
                except OSError:
                    monitor.set_gdl90_connected(False)
                    if stop_event.is_set():
                        break
                    raise


def process_gdl90in2_flow() -> None:
    """Get second flow over GDL90

    Parameters
    ----------

    None

    Returns
    -------

    None
    """
    logger.info(
        "Starting thread GDL90 INPUT 2 (alias %s), listen on %s/%s",
        config["gdl90"]["in2_alias"],
        config["gdl90"]["host"],
        config["gdl90"]["in2_port"],
    )
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as gdl90in2sock:
        gdl90in2sock.settimeout(1.0)
        gdl90in2sock.bind((config["gdl90"]["host"], int(config["gdl90"]["in2_port"])))
        while not stop_event.is_set():
            try:
                data, _source = gdl90in2sock.recvfrom(65535)
            except TimeoutError:
                monitor.set_gdl90in2_connected(False)
                continue
            except OSError:
                monitor.set_gdl90in2_connected(False)
                if stop_event.is_set():
                    break
                raise

            logger.debug("%s recieved %i", config["gdl90"]["in2_alias"], len(data))
            monitor.inc_gdl90in2_recieved()
            monitor.set_gdl90in2_connected(True)
            if not stop_event.is_set():
                try:
                    UDPSock.sendto(
                        data,
                        (config["gdl90"]["host"], int(config["gdl90"]["out_port"])),
                    )
                    monitor.set_gdl90_connected(True)
                except OSError:
                    monitor.set_gdl90_connected(False)
                    if stop_event.is_set():
                        break
                    raise


def get_now():
    """Format GDL90 now

    Parameters
    ----------

    None

    Returns
    -------

    { hour, min, sec }
        now
    """
    return {
        "hour": int(datetime.datetime.now(datetime.UTC).strftime("%H")),
        "min": int(datetime.datetime.now(datetime.UTC).strftime("%M")),
        "sec": int(datetime.datetime.now(datetime.UTC).strftime("%S")),
    }


def get_heartbeat_message():
    """Format GDL90 heartbeat message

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


def get_traffic_report_message(position: Position):
    """format GDL90 traffic report

    Parameters
    ----------

    position: Position
        Aircraft Position dataclass

    Returns
    -------

    binascii
        formatted message ready to be sent
    """

    tr = None
    try:
        tr = TrafficReportMessage(
            traffic_alert=True,
            address_type=AddressType(position.address_type),
            address=int(position.address, 16),
            latitude=position.lat,
            longitude=position.lon,
            pressure_altitude=position.alt,
            track_type=TrackType.true_track_angle,
            report_extrapolated=False,
            airborne=True,
            integrity=Integrity.less_than_25_m_hpl_and_37_5_m_vpl,
            accuracy=Accuracy.less_than_30_m_hfom_and_45_m_vfom,
            horizontal_velocity=position.hspeed,
            vertical_velocity=position.vspeed,
            track=position.track,
            emitter_category=EmitterCategory(position.l_emitter_category),
            callsign=position.callsign,
            emergency_priority_code=EmergencyPriorityCode.no_emergency,
        )
    except ValueError:
        logger.error("Wrong value %s", tr)
    else:
        logger.debug("GDL90 Convertionis OK %s", tr)

    return binascii.hexlify(tr.serialize(outgoing_lsb=False)).decode("utf-8")


def udp_send(position: Position):
    """sends GDL90 traffic report to UDP, exclude address if configured

    Parameters
    ----------

    position : Position
        Trafic position dataclass

    Returns
    -------

    binascii
        formatted message ready to be sent
    """
    # Does not send position if adsdress is exluded (your plane)
    if _exclude is not None and position.address == _exclude:
        return

    try:
        UDPSock.sendto(
            binascii.unhexlify(get_traffic_report_message(position)),
            (config["gdl90"]["host"], int(config["gdl90"]["out_port"])),
        )
        monitor.inc_gdl90_sent()
        monitor.set_gdl90_connected(True)

        logger.debug(
            "UDP packet sent from %s %s %i %s %f %f %f %f %f %f %i",
            inspect.stack()[1].function,
            position.callsign,
            position.address_type,
            position.address,
            position.lat,
            position.lon,
            position.alt,
            position.hspeed,
            position.vspeed,
            position.track,
            position.l_emitter_category,
        )
    except OSError as exc:
        monitor.set_gdl90_connected(False)
        logger.critical("Unable to send UDP message %s", exc)


if __name__ == "__main__":
    curses.wrapper(main)
