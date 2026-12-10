# Net2GDL90 development

Development can be done on a PC running Linux Debian with manual installation.

Table of content
* [Develop on PC](#develop-on-pc)
    * [Install developemnt environment](#install-development-environment)
    * [Run program](#run-program)
    * [Packaging](#packaging)
* [Resources](#resources)

## Develop on PC

Python scripts can be developped in a Linux PC. Shell scripts use the Termux GUI and cannot be tested on linux PC.

### Install development environment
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

### Run program
Change to src folder, and run python script:
```bash
cd src
python net2gdl90.py
```

### Packaging
Packaging is done using https://github.com/termux/termux-create-package/ inside the build script.

Compile package
```bash
make
```
The package is available inside the `build` folder, under the name **net2gdl90_X.Y.Z_aarch64.deb**

## Resources

* OGN client: https://github.com/glidernet/python-ogn-client
* OGN APRS format: http://wiki.glidernet.org/wiki:ogn-flavoured-aprs
* sender format: https://github.com/svoop/ogn_client-ruby/wiki/SenderBeacon
* GDL90 python library : https://github.com/NathanVaughn/gdl90py (modified version)