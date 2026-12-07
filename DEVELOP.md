# Net2GDL90 development

Development can be donne on PC running Linux debian with manual installation

## Develop on PC

Python scripts can be developped in a linux PC. Shell scripts use Termux GUI and cannot be modified on linux PC.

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

Package is available inside build folder, with name **net2gdl90_X.Y.Z_aarch64.deb**