# ANDROID NET2GDL90

Stream real-time air traffic from Open Glider Network (OGN) APRS and OpenSky API as 
GDL90 over UDP on Android (compatible with navigation apps like SDVFR Next).

<img src="img/traffic.jpg" width="150" height="230" alt="Traffic in SDVFRNext">
Traffic in SDVFRNext around Toulouse Blagnac Airport

## How it works ?

This Python script runs on an Android mobile device (phone or tablet) with internet access. It connects to the Open Glider Network APRS server and the OpenSky API, publishing real-time traffic over a UDP socket in Garmin Data Link 90 format.

It runs inside [Termux](https://termux.dev/en/) on your Android device.

## Installation

See [INSTALL.md](INSTALL.md), perform package installation.

## Configuration

The configuration file is located at $PREFIX/etc/net2gdl90.conf. You can set the startup position and your OpenSky account.

Configuration uses INI file syntax.

### Set initial position (optional)
Net2gdl90 reads your position from the internal GPS at startup to request nearby aircraft within a set radius (in nautical miles). If your device does not have built-in GPS, you can configure an initial position.

Note: Your position is not refreshed during flight, so choose the radius carefully based on your aircraft's speed.

```ini
[area]
# Initial position, updated at application start with GPS position
lat = 49.01
lon = 2.55

# Radius in Nm around center position
radius = 150
```

### Set your opensky credentials
Air traffic data is provided by the Open Glider Network and OpenSky. Since OpenSky is free, it enforces credit limits. Therefore, it is important to sign up for a standard free account to get free credits and set request_interval according to your flight duration.

Note: If you run out of credits, traffic updates will continue working via the Open Glider Network.

```ini
[opensky]
# With standard user account (4000 API credits a day, interval of 20s allow flying 3 hours. In anonymous, 400 credits for 18 minutes)
request_interval = 20

# Leave client_id and client_secret empty for anonymous access
client_id = 
client_secret = 
```

### Set your transponder codes
Like other systems (SafeSky, for example), your own transponder needs to be excluded to avoid false proximity alerts. You can enter multiple aircraft transponder codes or free-text entries separated by commas (codes must be 6-character hexadecimal values). To find your transponder code, check https://hexdb.io/

```ini
[xpdr]
# List your transponder codes, separted with comma.
# Program only take first six charaters
xpdr=000000 FJ-XXX,123456 FJ-YYY
```

## Run an fly

1. In Termux:Widget, tap net2gdl90
2. Select your aircraft and tap "Run"
3. Launch your navigation app and enable incoming traffic (GDL90 protocol, usually on port 4000).
4. Take off!

## Developp

See [DEVELOP.md](DEVELOP.md)

### Resources

* OGN client: https://github.com/glidernet/python-ogn-client
* OGN APRS format: http://wiki.glidernet.org/wiki:ogn-flavoured-aprs
* sender format: https://github.com/svoop/ogn_client-ruby/wiki/SenderBeacon
* GDL90 python library : https://github.com/NathanVaughn/gdl90py (modified version)
