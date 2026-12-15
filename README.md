<center><img src="img/logo.png" alt="net2gdl90 logo"></center>

# ANDROID NET2GDL90

<center>

![GitHub Release](https://img.shields.io/github/v/release/fyjet/net2gdl90?color=green)
![GitHub License](https://img.shields.io/github/license/fyjet/net2gdl90?color=green)
</center>

[Installation](INSTALL.md) | [Development](DEVELOP.md)

Stream real-time air traffic from Open Glider Network (OGN) APRS and OpenSky API as 
GDL90 over UDP on Android (compatible with navigation apps like SDVFR Next).

<center><img src="img/traffic.jpg" alt="Traffic example in SDVFRNext"></center>

**Features**

* Free and open source, forever
* Get realtime aircrafts positions from various sources
    * Open Glider Network APRS
    * OpenSky API
    * SoftRF GDL90 BLE devide (T-Echo)
* Publish aggregated realtime traffic in GDL90 format (UDP/4000, configurable) on android device
    * Position
    * Altitude
    * Route
    * Vertical speed
    * Horizontal speed
* Exclude specific transponder address
* Continue to work if one localization system is unavailable
* One line control panel
* Tested with SDVFRNext

## How it works?

This Python script runs on an Android mobile device (phone or tablet) with internet access. It connects to the Open Glider Network APRS server and the OpenSky API, publishing real-time traffic over a UDP socket in Garmin Data Link 90 format.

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
* [Initial position](README.md#initial-position)
* [OpenSky](README.md#opensky)
* [T-echo GDL90 over BLE](README.md#t-echo-gdl90-over-ble)
* [Transponder addresses](README.md#transponder-addresses)
* [Applications startup](README.md#applications-startup)

Open Glider Network does not need configuration.

### Initial position

`Net2gdl90` reads your position from the internal GPS at startup to request nearby aircraft within a set radius (in nautical miles). If your device does not have built-in GPS, you can configure an initial position.

> [!Note]
> Position is not refreshed during flight, so choose the radius carefully based on your aircraft's speed.


| field | unit | mandatory ||
|---|---|---|---|
| area.lat | degrees with decimals | yes ||
| area.lon | degrees with decimals | yes ||
| area.radius | nautical miles | yes | radius around lat,lon |

Example:
```ini
[area]
lat = 49.01
lon = 2.55
radius = 150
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

### T-Echo GDL90 over BLE

T-Echo run [SoftRF Bagde Edition](https://github.com/lyusupov/SoftRF/wiki/Badge-Edition). It listen to direct radio protocols FLARM ou OGN (and some others, se softrf wensite). Trafic flow is sent in GDL90 over Bluetooth Low Energy to Android device. A bridge application is used to resend GDL90 from BLE to UPD socket, to be red by navigation app.

With Net2GDL90, we can aggregate SotRF traffic to othr sources and send in GDL90 format.

| field | unit | mandatory ||
|---|---|---|---|
| softrf.listen_port | number | yes | Set 4010 |

Example:
```ini
[softrf]
listen_port = 4010
```

### Transponder addresses

Like other systems (SafeSky, for example), your own transponder needs to be excluded to avoid false proximity alerts. You can enter multiple aircraft transponder addresses with free-text description, separated by commas (address is 6-characters hexadecimal value). To find your transponder code, check https://hexdb.io/

| field | unit | mandatory ||
|---|---|---|---|
| xpdr.xpdr | string | yes | List your aircrafts transponder addresses, separated by comma. The program only take first six characters of each entry |

```ini
[xpdr]
xpdr = 000000 FJ-XXX,123456 FJ-YYY
```

### Applications startup

You can use app like **Dev Tools** (available in Play Store) to find PackageName and MainLauncherActivity.


| field | unit | mandatory ||
|---|---|---|---|
| app.app_activity_class | string ||
| bridge_activity_class | string ||

Example for SDVFRNext and Communication bridge pro:
```ini
[app]
app_activity_class = fr.skydreamsoft.sdvfrnext/fr.skydreamsoft.sdvfrnext.activities.LoginActivity
bridge_activity_class = masar.bluetoothbridge.pro/masar.bluetoothbridge.pro.main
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

### Resources

* OGN client: https://github.com/glidernet/python-ogn-client
* OGN APRS format: http://wiki.glidernet.org/wiki:ogn-flavoured-aprs
* sender format: https://github.com/svoop/ogn_client-ruby/wiki/SenderBeacon
* GDL90 python library : https://github.com/NathanVaughn/gdl90py (modified version)
