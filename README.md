<img src="img/logo.png" alt="net2gdl90 logo">

# ANDROID NET2GDL90

![GitHub Release](https://img.shields.io/github/v/release/fyjet/net2gdl90?color=green)
![GitHub License](https://img.shields.io/github/license/fyjet/net2gdl90?color=green)

[Use cases](USECASES.md) | [Installation](INSTALL.md) | [Configuration](CONFIGURATION.md)

Stream real-time air traffic from Open Glider Network (OGN) APRS, OpenSky API and other GDL90 sources as GDL90 over UDP on Android (compatible with navigation apps like SDVFR Next). See how to bridge [ADSB](ADSBBRIDGE.md) or [BLE receiver](BLEBRIDGE.md) to GDL90 as net2gdl90 input.

<img src="img/traffic.jpg" alt="Traffic example in SDVFRNext">

<!--TOC-->

- [Features](#features)
- [How it works?](#how-it-works)
- [Use cases](#use-cases)
- [Quick start](#quick-start)
- [Installation](#installation)
- [Configuration](#configuration)
- [Run and fly](#run-and-fly)
- [Develop](#develop)
- [Disclaimer](#disclaimer)
- [FAQ](#faq)
- [Resources](#resources)

<!--TOC-->

## Features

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
* Run on Android + Termux + Python and Curses
* Tested with [SDVFRNext](https://skydreamsoft.fr/fr_FR/pages/sdvfr-project-mobile), but any navigation application supporting GDL90 can be used

## How it works?

```mermaid
flowchart LR
  SOURCE1[GDL90 source 1] -->|GDL90 localhost/UDP4010| NET2GDL90[Net2GDL90]
  SOURCE2[GDL90 source 2] -->|GDL90 localhost/UDP4010| NET2GDL90[Net2GDL90]
  OGN[Open Glider Network APRS servers] -->|APRS glidernet.org| NET2GDL90
  OPENSLY[OpenSky API server] -->|API https://opensky-network.org/api | NET2GDL90
  NET2GDL90 --> |GDL90 localhost/UDP4000| Output[Out]
```

This Python script runs on an Android mobile device (phone or tablet) with internet access to connect to the **Open Glider Network APRS** server and the **OpenSky API**, and/or up to **two GDL90 sources** (which can be offline, such as an SDR for receiving ADS-B or SoftRF for receiving FLARM/OGN, or other connected sources like SafeSky). It aggregates all traffic and publishes it in real time over a UDP socket in Garmin GDL90 format for navigation applications.

It runs inside [Termux](https://termux.dev/en/) on your Android device.

## Use cases

See [use cases](USECASES.md)

## Quick start

1. Install [F-Droid](https://f-droid.org/fr/) repository  on your phone, see [step by step guide](https://f-droid.app/install-f-droid-on-android/)
2. Run F-Droid app, and install these 3 applications: **Termux**, **Termux:API** and **Termux:Widget**
3. Open Termux on your phone and type commands
```bash
curl https://raw.githubusercontent.com/fyjet/net2gdl90/refs/heads/main/install.sh | bash
```
4. Add widget **Termux:Widget** in your screen, and click refresh button
5. Tap `net2gdl90` in widget
6. Select transponder code "000000" and press "Run now"

It will launch SDVFRNext (if installed) and run `net2gdl90` bridge. You should next configure application with OpenSky account, navigation app. See configuration below.

## Installation

For detailed installation, see [INSTALL.md](INSTALL.md).

## Configuration

Default configuration will work by default, you must cistomize by selecting your use case and entering OpenSky accound if needed. See detailed [configuration instruction](CONFIGURATION.md)

## Run and fly

<img src="img/termux.jpg" alt="Termux panel">

1. In **Termux:Widget**, tap **net2gdl90**
2. Select your aircraft and tap **Run now**
3. Your navigation app will be launched
> [!Important]
> You must enable incoming traffic in your navigation application: GDL90 protocol, usually on port 4000 and set horizontal and vertical limits
4. Take off!

Press `CTRL + C` top stop net2gdl90 and stop each application manually.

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
* [SoftRF Bagde Edition](https://github.com/lyusupov/SoftRF/wiki/Badge-Edition)
* [Avare ADSB](https://hiz.ch/index.php/adsb-receiver-avare-adsb)
