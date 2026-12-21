# Configuration

[< Home](README.md)

The configuration file is located at `$PREFIX/etc/net2gdl90.conf`. You can set the startup position and your OpenSky account.

> [!NOTE]
> Configuration uses INI file syntax.

Configuration fields

<!--TOC-->

- [Global configuration](#global-configuration)
- [Opensky](#opensky)
- [GDL90](#gdl90)
- [Transponder addresses](#transponder-addresses)
- [Applications startup](#applications-startup)

<!--TOC-->

Open Glider Network does not need configuration.

## Global configuration

`Net2gdl90` reads your position from the internal GPS at startup to request nearby aircraft within a set radius (in nautical miles). If your device does not have built-in GPS, you can configure an initial position.

You can specify command line arguments, for example to deactiviate a collector, or change log level. See `python $PREFIX/opt/net2gdl90.py --help`for arguments list.

> [!Note]
> Position is not refreshed during flight, so choose the radius carefully based on your aircraft's speed.


| field | unit | mandatory ||
|---|---|---|---|
| area.lat | degrees with decimals | yes ||
| area.lon | degrees with decimals | yes ||
| area.radius | nautical miles | yes | radius around lat,lon |
| cli_arguments | string with double quote | yes | can be empty. Specify options for net2gdl90.py |

Example:
```ini
[conf]
lat = 49.01
lon = 2.55
radius = 150
# Command line, example to stop OGN and OPENSKY collectors
# "--no-ogn --no-opensky"
cli_arguments = ""
```

## Opensky

Air traffic data is provided by the Open Glider Network and OpenSky. Since OpenSky is free, it enforces credit limits. Therefore, it is important to sign up for a standard free account to get free credits and set request_interval according to your flight duration.

With standard user account (4000 API credits a day, interval of 20s allow flying 3 hours. In anonymous, 400 credits for 18 minutes).

> [!NOTE]
> Note: If you run out of credits, traffic updates will continue working via the Open Glider Network.

| field | unit | mandatory ||
|---|---|---|---|
| opensky.request_interval | seconds | yes ||
| opensky.client_id | string | no ||
| opensky.client_secret | string | no ||

Example:
```ini
[opensky]
request_interval = 20
client_id = 
client_secret = 
```

## GDL90

`Net2gdl90` sends aircraft positions over UDP port 4000 and can handle up to two incoming GDL90 streams (listening on different UDP ports).

Example with SoftRF as the first GDL90 input and Avare ADSB as the second GDL90 input:
* T-Echo runs [SoftRF Bagde Edition](https://github.com/lyusupov/SoftRF/wiki/Badge-Edition). It listens to direct radio protocols such as FLARM or OGN (and others; see the SoftRF website). Traffic data is sent as GDL90 over Bluetooth Low Energy to the Android device. A bridge application is used to forward GDL90 from BLE to UDP port 4010.
* [Avare ADSB](https://hiz.ch/index.php/adsb-receiver-avare-adsb) reads ADS-B data from a plugged-in SDR device and sends it to UDP port 4020 as GDL90.

| field | unit | mandatory ||
|---|---|---|---|
| host | string | yes | IP to bind/listen, should be 127.0.0.1 |
| out_port | int | yes | GDL90 OUTPUT UDP port, should be 4000 |
| in1_alias | string | first GDL90 Input alias, example: **SoftRF**. This name is used un dashbord, keep it < 5 characters |
| in1_port | int | first GDL90 Input listening port, example: **4010** (sender must be sponfigured with thes value) |
| in2_alias | string | second GDL90 Input alias, example: **ADSB**. This name is used un dashbord, keep it < 5 characters |
| in2_port | int | second GDL90 Input listening port, example: **4020** (sender must be sponfigured with thes value) |

Example:
```ini
[gdl90]
# GDL 90 UDP port and address binding
host = 127.0.0.1
out_port = 4000
# GDL90 keepalive interval, in seconds
out_keepalive_interval = 10

# GDL90 INPUT 1
in1_alias = SoftRf
in1_port = 4010

# GDL90 INPUT 2
in2_alias = ADSB
in2_port = 4020
```

## Transponder addresses

Like other systems (SafeSky, for example), your own transponder needs to be excluded to avoid false proximity alerts. You can enter multiple aircraft transponder addresses with free-text description, separated by commas (address is 6-characters hexadecimal value). To find your transponder code, check https://hexdb.io/

| field | unit | mandatory ||
|---|---|---|---|
| xpdr | string | yes | List your aircrafts transponder addresses, separated by comma. The program only take first six characters of each entry |

```ini
[xpdr]
xpdr = 000000 FJ-XXX,123456 FJ-YYY
```

## Applications startup

You can use app like **Dev Tools** (available in Play Store) to find PackageName and MainLauncherActivity.
Use app like Dev Tools to find PackageName and MainLauncherActivity.

| field | unit | mandatory ||
|---|---|---|---|
| app_navigation_activity_class | string ||
| app_1_activity_class | string ||
| app_2_activity_class | string ||

Example for SDVFRNext, Communication bridge pro and Avare ADSB:
```ini
[app]
# Application activity class
# app_activity_class = PackageName/MainLauncherActivity
# Example for SDVFRNext, you can use app like Dev Tools to find PackageName and MainLauncherActivity
# app_activity_class = fr.skydreamsoft.sdvfrnext/fr.skydreamsoft.sdvfrnext.activities.LoginActivity
app_navigation_activity_class = fr.skydreamsoft.sdvfrnext/fr.skydreamsoft.sdvfrnext.activities.LoginActivity
# Communication bridge pro
app_1_activity_class = masar.bluetoothbridge.pro/masar.bluetoothbridge.pro.main
# Avare ADSB receiver
app_2_activity_class = bs.Avare.ADSB/bs.Avare.ADSB.MainActivity
```
