# NET2GDL90 Installation on Android

[< Home](README.md)

<!--TOC-->

- [Detailed package installation](#detailed-package-installation)
- [Manual Installation](#manual-installation)

<!--TOC-->

## Detailed package installation

1. Install Termux on your Android device from F-Droid (the Play Store version is not maintained due to Google policy).
2. Install Termux:API (it grants access to your GPS position to limit Open Glider Network traffic to your vicinity).
3. Install Termux:Widget
4. Download then package file net2gdl90_X.X.X_aarch64.deb from the latest release at https://github.com/fyjet/net2gdl90/releases/latest 
```bash
wget https://github.com/fyjet/net2gdl90/releases/download/X.X.X/net2gdl90_X.X.X_aarch64.deb
```
5. Install
```bash
dpkg -i net2gdl90_X.X.X_aarch64.deb
```
5. On your home screen, add the Termux:Widget and tap the refresh arrow.
6. Tap `net2gdl90` and grant permissions if prompted.
7. Your navigation app will be launched, enable incoming GDL90 traffic (UDP socket on port 4000).

The configuration file is located at `$PREFIX/etc/net2gdl90.conf`. You can set the startup position and your OpenSky account.

## Manual Installation

1. Install Termux on your Android device from F-Droid.
2. Install Termux:API (it grants access to your GPS position to limit Open Glider Network traffic to your vicinity).
3. Install Termux:Widget
4. Open Termux and install the packages and dependencies (follow this exact order):

```shell
pkg install termux-api
apt install rust
LDFLAGS="-L/data/data/com.termux/files/usr/lib -lpython3.14" pip install --no-cache-dir --no-binary tibs tibs
patchelf --add-needed libpython3.14.so /data/data/com.termux/files/usr/lib/python3.14/site-packages/tibs/tibs.abi3.so
pip install ogn-client bitstring
```
5. Clone net2gdl90 github repository

```shell
git clone https://github.com/fyjet/net2gdl90.git
```

6. Grant authorization
```shell
termux-location -p gps -r "last"
```
Run the command, grant access when prompted, and wait 10 seconds—you will see your position in JSON format.

7. Copy scripts
```bash
cd net2gdl90
cd src
mkdir -p $PREFIX/opt/net2gdl90/
cp -r gdl90py $PREFIX/opt/net2gdl90/
cp -r conman $PREFIX/opt/net2gdl90/
cp -r monitor $PREFIX/opt/net2gdl90/
cp net2gdl90.py $PREFIX/opt/net2gdl90/
cp net2gdl90.shortcut $HOME/.shortcuts/net3gdl90 && chmod +x $HOME/.shortcuts/net3gdl90
cp net2gdl90.sh $PREFIX/bin/net2gdl90 && chmod +x $PREFIX/bin/net2gdl90
```
