# NET2GDL90

Stream real-time air traffic from Open Glider Network (OGN) APRS and OpenSky API as GDL90 over UDP on Android (compatible with navigation apps like SDVFR Next).

## How it works ?

This Python script runs on an Android mobile device (phone or tablet) with internet access. It connects to the Open Glider Network APRS server and the OpenSky API, and publishes the traffic over a UDP socket in Garmin Data Link 90 format.

The Python script runs under [Termux](https://termux.dev/en/) on an Android device.

## Scripted installation and update

From your HOME directory, execute one of these commandd:
```shell
pkg update
pkg install -y wget
wget -qO- https://raw.githubusercontent.com/fyjet/net2gdl90/refs/heads/main/install.sh | bash
```

On your home screen, add the Termux:Widget and tap the refresh arrow.

Then tap "net2gdl90.sh" and grant permissions if prompted.

Launch your navigation app and enable incomming GDL90 traffic (UDP socket on port 4000).

Configuration file is located at $HOME/.config/net2gdl90/parameters.conf. You can set startup position, and OpenSky account.

## Manual Installation

1. Install Termux on your Android device from Google Play Store or F-Droid (recommended).
2. Install Termux:API (it grants access to GPS position in order to limit Open Glider Network traffic to your vicinity).
3. Install Termux:Widget
4. Open Termux and install packages and dependencies (respect the order):

```shell
pkg install termux-api
apt install rust
LDFLAGS="-L/data/data/com.termux/files/usr/lib -lpython3.14" pip install --no-cache-dir --no-binary tibs tibs
patchelf --add-needed libpython3.14.so /data/data/com.termux/files/usr/lib/python3.14/site-packages/tibs/tibs.abi3.so
pip install ogn-client bitstring
```

5. Install ogn2gdl90 from Git repository

```shell
git clone https://github.com/fyjet/net2gdl90.git
```

6. Grant autorization
```shell
termux-location -p gps -r "last"
```
Run the command, grant access when prompted, and wait 10 seconds—you will see your position in JSON format.

7. Use it!

Run script first:
```shell
cd net2gdl90
python3 netgdl90.py
```
8. Then launch your navigation system and enable incoming traffic (GDL90 protocol).

### Launcher shortcut

* Create directory ~/.shortcuts
* Create net2gdl90.sh file
```shell
cd net2gdl90
python net2gdl90.py
```

## Resources

* OGN client: https://github.com/glidernet/python-ogn-client
* OGN APRS format: http://wiki.glidernet.org/wiki:ogn-flavoured-aprs
* sender format: https://github.com/svoop/ogn_client-ruby/wiki/SenderBeacon
* GDL90 python library : https://github.com/NathanVaughn/gdl90py (modified version)
