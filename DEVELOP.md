# Net2GDL90 development

[< Home](README.md)

Development can be done on a PC (linux/windows) with a webbrowser to reach code-server running on android device, or a PC running Linux Debian with manual installation (execution will be limited).

<!--TOC-->

- [Develop on PC](#develop-on-pc)
  - [Code-server running on Android device](#code-server-running-on-android-device)
    - [Install](#install)
  - [VSCode running on local development environment](#vscode-running-on-local-development-environment)
    - [Install](#install-1)
- [Run net2gdl90 program](#run-net2gdl90-program)
- [Create package](#create-package)
  - [Compile package](#compile-package)
  - [Manually install](#manually-install)
- [Resources](#resources)

<!--TOC-->

## Develop on PC

### Code-server running on Android device

#### Install

1. If not already done, install Termux nd Termux:Widgets from F-Droid (do not use Play Store version, it is not maintained)
2. Add Termux:Widget on your home screen
3. On your Android device, install development package and clone git repository
```bash
pkg install code-server openssl-tool python python-pip git gitflow-avh
pip install pylint black
git clone https://github.com/fyjet/net2gdl90.git
cd net2gdl90
git flow init # Accept all default values
```
4. Create file `$HOME/.shortcuts/code-server`
```bash
ifconfig
PASSWORD="mypass" code-server --bind-addr 0.0.0.0:8443 --cert
```
5. Refresh Termux:Widgets widget and tap on `code-server`
6. Open browser `https://<androidDeviceIP>:8443` and type password when prompted (you must accepts self signed certificate in your browser)
7. Go to extensions left side menu, and install Python (ms-python) extension
8. Open a terminal in code-server and add ruler. 
    * edit`~/.local/share/code-server/User/settings.json`
    * add `"editor.rulers": [100]`
9. Restart code-server

### VSCode running on local development environment
#### Install
1. Install pyenv from https://github.com/pyenv/pyenv
2. Prepare system
```bash
sudo apt update
sudo apt install rust

pip install ogn-client bitstring

git clone https://github.com/fyjet/net2gdl90.git
```
3. Install python 3.10.4 with pyenv
```bash
cd net2gdl90
pyenv install 3.10.4
```
4. Copy configuration file and change it
```bash
cp parameters_template.conf /etc/net2gdl90.conf
vi /etc/net2gdl90.conf
```
5. Initialize gitflow, accpet default values, main branch is "main"
    * gitflow.branch.master main
    * gitflow.branch.develop develop
    * gitflow.prefix.feature feature/
    * gitflow.prefix.bugfix bugfix/
    * gitflow.prefix.release release/
    * gitflow.prefix.hotfix hotfix/
    * gitflow.prefix.support support/
    * gitflow.prefix.versiontag )
```bash
git flow init
```


## Run net2gdl90 program
Change to src folder, and run python script:
```bash
cd src
python net2gdl90.py
```

## Create package
Packaging is done using https://github.com/termux/termux-create-package/ inside the build script.

### Compile package
```bash
make
```
The package is available inside the `build` folder, under the name **net2gdl90_X.Y.Z_aarch64.deb**

### Manually install
If promped, keep your existing `$PREFIX/etc/net2gdl90.conf file`
```bash
cd build
dpkg -i net2gdl90_X.Y.Z_aarch64.deb
```

## Resources

* OGN client: https://github.com/glidernet/python-ogn-client
* OGN APRS format: http://wiki.glidernet.org/wiki:ogn-flavoured-aprs
* sender format: https://github.com/svoop/ogn_client-ruby/wiki/SenderBeacon
* GDL90 python library : https://github.com/NathanVaughn/gdl90py (modified version)