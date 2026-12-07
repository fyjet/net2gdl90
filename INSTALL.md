# NET2GDL90 Installation (Android)

## Package installation

1. Install Termux on your Android device from the Google Play Store or F-Droid (recommended).
2. Install Termux:API (it grants access to your GPS position to limit Open Glider Network traffic to your vicinity).
3. Install Termux:Widget and Termux:GUI.
4. Download package file net2gdl90_0.3.0_aarch64.deb from latest release https://github.com/fyjet/net2gdl90/releases/latest 
```bash
wget https://github.com/fyjet/net2gdl90/releases/download/0.3.0/net2gdl90_0.3.0_aarch64.deb
```
5. Install
```bash
dpkg -i net2gdl90_0.3.0_aarch64.deb
```
5. On your home screen, add the Termux:Widget and tap the refresh arrow.
6. Tap net2gdl90 and grant permissions if prompted.
7. Launch your navigation app and enable incoming GDL90 traffic (UDP socket on port 4000).

The configuration file is located at $PREFIX/etc/net2gdl90.conf. You can set the startup position and your OpenSky account.

## Manual Installation

1. Install Termux on your Android device from the Google Play Store or F-Droid (recommended).
2. Install Termux:API (it grants access to your GPS position to limit Open Glider Network traffic to your vicinity).
3. Install Termux:Widget and Termux:GUI.
4. Open Termux and install the packages and dependencies (follow this exact order):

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
8. Then launch your navigation application and enable incoming traffic (GDL90 protocol).

### Launcher shortcut

* Create directory ~/.shortcuts
* Create net2gdl90.sh file
```shell
cd net2gdl90
python net2gdl90.py
```
