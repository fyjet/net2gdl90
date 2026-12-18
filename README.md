<img src="img/logo.png" alt="net2gdl90 logo">

# ANDROID NET2GDL90

![GitHub Release](https://img.shields.io/github/v/release/fyjet/net2gdl90?color=green)
![GitHub License](https://img.shields.io/github/license/fyjet/net2gdl90?color=green)

[Installation](INSTALL.md) | [Development](DEVELOP.md) | [ADSB to GDL90 bridge](ADSBBRIDGE.md) | [Bluetooth Low Energy(BLE) to GDL90 bridge](BLEBRIDGE.md)

Stream real-time air traffic from Open Glider Network (OGN) APRS, OpenSky API and other GDL90 sources as GDL90 over UDP on Android (compatible with navigation apps like SDVFR Next). See how to bridge [ADSB](ADSBBRIDGE.md) or [BLE receiver](BLEBRIDGE.md) to GDL90 as net2gdl90 input.

<img src="img/traffic.jpg" alt="Traffic example in SDVFRNext">
<img src="img/termux.jpg" alt="Termux panel">

**Features**

* Free and open source, forever
* Get realtime aircrafts positions from various sources
    * [Open Glider Network](https://wiki.glidernet.org/) APRS
    * [OpenSky](https://opensky-network.org/) API
    * Two GDL90 inputs, usable with, for example:
        * [SoftRF](https://github.com/lyusupov/SoftRF) GDL90 BLE device ([T-Echo](https://lilygo.cc/products/t-echo-lilygo) or SoftRF compatible), see [details](BLEBRIDGE.md)
        * [Avare ADSB](https://hiz.ch/index.php/adsb-receiver-avare-adsb) bridge, see [details](ADSBBRIDGE.md)
        * [Safesky](https://www.safesky.app/application) application
* Publish aggregated realtime traffic in GDL90 format (UDP/4000, configurable) on android device
    * Position
    * Altitude
    * Route
    * Vertical speed
    * Horizontal speed
* Exclude specific transponder address
* Continue to work if one localization system is unavailable
* One line control panel
<<<<<<< HEAD
* Tested with [SDVFRNext](https://skydreamsoft.fr/fr_FR/pages/sdvfr-project-mobile), but any navigation application supporting GDL90 can be used

**Example of multi sources detection OGN/Opensky/ADSB/FLARM**
=======
* Run on Android + termux and Curses
* Tested with [SDVFRNext](https://skydreamsoft.fr/fr_FR/pages/sdvfr-project-mobile), but any navigation application supporting GDL90 can be used

## Use cases

**Example of multi sources detection online OGN/Opensky and radio ADSB/FLARM**
>>>>>>> release/v0.5.8
```mermaid
flowchart LR
  FLARM[Aircraft FLARM] -->|FLARM| SOFTRF
  SOFTRF[SoftRF] -->|BLE| COMBRIDGE[Communication Bridge Pro]
  COMBRIDGE -->|GDL90 udp4010| NET2GDL90[Net2GDL90]
  MODES[Aircraft XPDR mode S] --> |ADS-B| SDR
  SDR[Software Defined Radio device] --> |USB| AVAREADSB
  AVAREADSB[Avare ADSB] -->|GDL90 udp4020| NET2GDL90
  OGN[Open Glider Network] -->|APRS| NET2GDL90
  K[OpenSky API] -->|HTTPS| NET2GDL90
  NET2GDL90 --> |GDL90 udp4000| SDVFR[SDVFRNext]
```

**Example of multi sources detection online OGN/Opensky/SafeSky and radio FANET**
```mermaid
flowchart LR
  FANET[Aircraft FANET] -->|FANET| SOFTRF
  SOFTRF[SoftRF] -->|BLE| COMBRIDGE[Communication Bridge Pro]
  COMBRIDGE -->|GDL90 udp4010| NET2GDL90[Net2GDL90]
  SAFESKY[Safesky App] -->|GDL90 udp4020| NET2GDL90
  OGN[Open Glider Network] -->|APRS| NET2GDL90
  K[OpenSky API] -->|HTTPS| NET2GDL90
  NET2GDL90 --> |GDL90 udp4000| SDVFR[SDVFRNext]
```

**Example of multi sources detection radio OGN/ADSB**
```mermaid
flowchart LR
  OGN[Aircraft OGN] -->|OGN| SOFTRF
  SOFTRF[SoftRF] -->|BLE| COMBRIDGE[Communication Bridge Pro]
  COMBRIDGE -->|GDL90 udp4010| NET2GDL90[Net2GDL90]
  MODES[Aircraft XPDR mode S] --> |ADS-B| SDR
  SDR[Software Defined Radio device] --> |USB| AVAREADSB
  AVAREADSB[Avare ADSB] -->|GDL90 udp4020| NET2GDL90
  NET2GDL90 --> |GDL90 udp4000| SDVFR[SDVFRNext]
```

## How it works?

This Python script runs on an Android mobile device (phone or tablet) with internet access to connect to the **Open Glider Network APRS** server and the **OpenSky API**, and/or up to **two GDL90 sources** (can be offline, like SDR for receiving ADSB or SoftRF for receiving FLARM/OGN, or other connected sources like SafeSky). It aggregates all traffic and publishes it in real time over a UDP socket in Garmin GDL90 format for navigation applications.

This Python script runs on an Android mobile device (phone or tablet) with internet access to connect to the **Open Glider Network APRS** server and the **OpenSky API**, and/or up to **two GDL90 sources** (which can be offline, such as an SDR for receiving ADS-B or SoftRF for receiving FLARM/OGN, or other connected sources like SafeSky). It aggregates all traffic and publishes it in real time over a UDP socket in Garmin GDL90 format for navigation applications.

It runs inside [Termux](https://termux.dev/en/) on your Android device.

## Quick start


1. Install [F-Droid](https://f-droid.org/fr/) repository  on your phone, see [step by step guide](https://f-droid.app/install-f-droid-on-android/)
2. Run F-Droid app, and install these 3 applications: **Termux**, **Termux:API** and **Termux:Widget**
3. Open Termux on your phone and type commands
```bash
pkg install -y wget && wget -qO- https://raw.githubusercontent.com/fyjet/net2gdl90/refs/heads/main/install.sh | bash 
```
4. Add widget **Termux:Widget** in your screen, and click refresh button
5. Tap `net2gdl90` in widget
6. Select transponder code "000000" and press "Run now"

It will launch SDVFRNext (if installed) and run `net2gdl90` bridge. You should next configure application with OpenSky account, navigation app. See configuration below.

## Installation

For detailed installation, see [INSTALL.md](INSTALL.md).

## Configuration

The configuration file is located at `$PREFIX/etc/net2gdl90.conf`. You can set the startup position and your OpenSky account.

> [!NOTE]
> Configuration uses INI file syntax.

Configuration fields
* [Global configuration](README.md#global_configuration)
* [Open Glider Network](README.md#open-glider-networkj)
* [OpenSky](README.md#opensky)
* [GDL90](README.md#gdl90)
* [Transponder addresses](README.md#transponder-addresses)
* [Applications startup](README.md#applications-startup)

Open Glider Network does not need configuration.

### Global configuration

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

### Opensky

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

### GDL90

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

### Transponder addresses

Like other systems (SafeSky, for example), your own transponder needs to be excluded to avoid false proximity alerts. You can enter multiple aircraft transponder addresses with free-text description, separated by commas (address is 6-characters hexadecimal value). To find your transponder code, check https://hexdb.io/

| field | unit | mandatory ||
|---|---|---|---|
| xpdr | string | yes | List your aircrafts transponder addresses, separated by comma. The program only take first six characters of each entry |

```ini
[xpdr]
xpdr = 000000 FJ-XXX,123456 FJ-YYY
```

### Applications startup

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

## Run and fly

1. In **Termux:Widget**, tap **net2gdl90**
2. Select your aircraft and tap **Run now**
3. Your navigation app will be launched
> [!Important]
> You must enable incoming traffic: GDL90 protocol, usually on port 4000 and set horizontal and vertical limits
4. Take off!

After flying, stop your application, and press CTRL+C in termux to stop `net2gdl90`.

## Develop

See [DEVELOP.md](DEVELOP.md)

## Disclaimer

Net2GDL90 is distributed in the hope that it will be useful, but WITHOUT ANY WARRANTY; without even the implied warranty of MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE. 

This software is not certified for aviation use and is provided for informational and situational awareness purposes only. Do not rely on it as a primary means of navigation or collision avoidance. 

**Always maintain a visual lookout (see and avoid) and rely on certified avionics.**

## FAQ
<details>
<summary>Will net2gdl90 stay free?</summary>
<p>Yes, net2gdl90 will always stay free and open source. You may need to purchase external software, such as SDVFR Next, SafeSky, Communication Bridge Pro, or Avare ADS-B.</p>
</details>

<details>
<summary>Why not use a native Android application?</summary>
<p>Net2gdl90 is developed in Bash and Python to enable rapid development. Installing Termux on Android for the first time can be a bit tedious, but deploying the application is faster afterward.</p>
</details>

<details>
<summary>How can I edit configuration file in Termux?</summary>
<p>You can use `nano` or `vi`. nano is easier to use: just type `nano $PREFIX/etc/net2gdl90.conf`, edit the file, and press CTRL+O to save it, then CTRL+X to exit.</p>
</details>

## Resources

* OGN client: https://github.com/glidernet/python-ogn-client
* OGN APRS format: http://wiki.glidernet.org/wiki:ogn-flavoured-aprs
* sender format: https://github.com/svoop/ogn_client-ruby/wiki/SenderBeacon
* GDL90 python library : https://github.com/NathanVaughn/gdl90py (modified version)
* [SoftRF Bagde Edition](https://github.com/lyusupov/SoftRF/wiki/Badge-Edition).
* [Avare ADSB](https://hiz.ch/index.php/adsb-receiver-avare-adsb)
